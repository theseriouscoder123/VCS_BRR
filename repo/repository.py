import os
import json
import difflib
from pathlib import Path

from core.trie import Trie
from core.storage import ObjectStore
from core.blob import Blob
from core.tree import Tree
from core.commit import Commit
from core.persistent_tree import update_tree_path
from core.hashing import hash_content

class Repository:
    """
    Orchestration layer. 
    Strictly forbids CLI leak. Acts as facade for VCS core internals.
    """
    def __init__(self, path: str = "."):
        start_path = Path(path).resolve()
        self.repo_path = self._find_repo_root(start_path)
        self.vcs_dir = self.repo_path / ".repo"
        self.objects_dir = self.vcs_dir / "objects"
        self.refs_dir = self.vcs_dir / "refs"
        self.index_file = self.vcs_dir / "index"
        
        self.is_initialized = self.vcs_dir.exists()

    @property
    def store(self):
        if not hasattr(self, '_store'):
            if self.vcs_dir.exists():
                self.is_initialized = True
                self._store = ObjectStore(str(self.vcs_dir))
            else:
                self._store = None
        return self._store

    def _find_repo_root(self, current_path: Path) -> Path:
        """Crawls upward to find the repository root containing .repo"""
        for p in [current_path] + list(current_path.parents):
            if (p / ".repo").is_dir():
                return p
        return current_path # Default to current dir if not found (e.g. for init)

    def init(self):
        if self.is_initialized:
            raise FileExistsError("Repository already initialized.")
            
        self.objects_dir.mkdir(parents=True, exist_ok=True)
        self.refs_dir.mkdir(parents=True, exist_ok=True)
        
        (self.refs_dir / "HEAD").write_text("")
        self.index_file.write_text("{}")
        
        self.is_initialized = True
        self._store = ObjectStore(str(self.vcs_dir))
        return "Initialized empty repository"

    def _load_index(self) -> Trie:
        trie = Trie()
        if not self.index_file.exists():
            return trie
        try:
            data = json.loads(self.index_file.read_text())
            for path, h in data.items():
                trie.insert(path.split("/"), h)
        except json.JSONDecodeError:
            pass
        return trie

    def _save_index(self, trie: Trie):
        self.index_file.write_text(json.dumps(trie.get_all_files(), indent=2))

    def get_head_commit(self) -> Commit | None:
        head_ref = self.refs_dir / "HEAD"
        if not head_ref.exists():
            return None
        hash_val = head_ref.read_text().strip()
        return self.store.load(hash_val) if hash_val else None
        
    def _get_head_tree(self) -> Tree | None:
        commit = self.get_head_commit()
        return self.store.load(commit.tree_hash) if commit else None

    def add(self, file_path: str):
        if not self.is_initialized:
            raise RuntimeError("Repository not initialized")
            
        target = Path(file_path).resolve()
        if not target.exists() or not target.is_file():
            raise FileNotFoundError(f"File '{file_path}' not found")
            
        rel_path = target.relative_to(self.repo_path).as_posix()
        if ".repo" in rel_path or ".venv" in rel_path:
            return # Ignore VCS internal files
            
        # 1. Save data structurally
        content = target.read_bytes()
        blob = Blob(content)
        self.store.save(blob)
        
        # 2. Update Index Trie
        trie = self._load_index()
        trie.insert(rel_path.split("/"), blob.hash)
        self._save_index(trie)
        return rel_path

    def _save_tree_recursively(self, tree: Tree):
        for child in tree.children.values():
            if isinstance(child, Tree):
                self._save_tree_recursively(child)
        self.store.save(tree)

    def commit(self, message: str) -> str:
        if not self.is_initialized:
            raise RuntimeError("Repository not initialized")
            
        trie = self._load_index()
        staged_files = trie.get_all_files()
        
        if not staged_files:
            raise ValueError("Nothing to commit (index empty)")
            
        # Blend staged files onto HEAD structurally
        root_tree = self._get_head_tree()
        for path, hash_val in staged_files.items():
            blob = self.store.load(hash_val)
            root_tree = update_tree_path(root_tree, path.split("/"), blob)
            
        self._save_tree_recursively(root_tree)
        
        parent_commit = self.get_head_commit()
        parent_hash = parent_commit.hash if parent_commit else None
        
        if parent_commit and parent_commit.tree_hash == root_tree.hash:
            raise ValueError("Nothing to commit, working tree clean")
            
        commit = Commit(tree_hash=root_tree.hash, parent_hash=parent_hash, message=message)
        self.store.save(commit)
        
        # Update references and cleanse index
        (self.refs_dir / "HEAD").write_text(commit.hash)
        self.index_file.write_text("{}")
        
        return commit.hash

    def status(self) -> dict:
        if not self.is_initialized:
            raise RuntimeError("Repository not initialized")
            
        trie = self._load_index()
        staged_files = list(trie.get_all_files().keys())
        
        return {
            "staged": staged_files
        }

    def log(self) -> list[Commit]:
        commit = self.get_head_commit()
        history = []
        while commit:
            history.append(commit)
            commit = self.store.load(commit.parent_hash) if commit.parent_hash else None
        return history

    def _extract_tree_hash(self, tree: Tree, path_parts: list[str]) -> str | None:
        """Helper to find the blob hash for a file at a specific path inside a Tree."""
        if not tree or not path_parts:
            return None
        
        part = path_parts[0]
        child = tree.children.get(part)
        
        if not child:
            return None
            
        if len(path_parts) == 1:
            if hasattr(child, 'type') and child.type == 'blob': return child.hash
            if isinstance(child, dict) and child.get('type') == 'blob': return child.get('hash')
            return None
            
        # Recurse
        if isinstance(child, dict):
            # lazy load 
            child = self.store.load(child['hash'])
            
        if getattr(child, 'type') == 'tree':
            return self._extract_tree_hash(child, path_parts[1:])
        return None

    def diff(self, file_path: str) -> list[str]:
        target = Path(file_path).resolve()
        if not target.exists():
            raise FileNotFoundError("File does not exist in working directory")
            
        rel_path = target.relative_to(self.repo_path).as_posix()
        head_tree = self._get_head_tree()
        
        blob_hash = self._extract_tree_hash(head_tree, rel_path.split('/'))
        head_lines = []
        
        if blob_hash:
            old_blob = self.store.load(blob_hash)
            head_lines = old_blob.content.decode('utf-8', errors='replace').splitlines(keepends=True)
            
        new_lines = target.read_bytes().decode('utf-8', errors='replace').splitlines(keepends=True)
        
        diff = list(difflib.unified_diff(
            head_lines, 
            new_lines, 
            fromfile=f"a/{rel_path}", 
            tofile=f"b/{rel_path}"
        ))
        return diff

    def _write_tree_to_workspace(self, tree: Tree, base_path: Path):
        base_path.mkdir(parents=True, exist_ok=True)
        for name, child in tree.children.items():
            child_path = base_path / name
            
            if isinstance(child, dict):
                child = self.store.load(child['hash'])
                
            if getattr(child, 'type', None) == 'blob':
                child_path.write_bytes(child.content)
            elif getattr(child, 'type', None) == 'tree':
                self._write_tree_to_workspace(child, child_path)

    def checkout(self, commit_hash: str):
        if not self.is_initialized:
            raise RuntimeError("Repository not initialized")
            
        try:
            commit = self.store.load(commit_hash)
            if commit.type != 'commit':
                raise ValueError()
        except Exception:
            raise ValueError(f"Valid commit {commit_hash} not found")
            
        tree = self.store.load(commit.tree_hash)
        self._write_tree_to_workspace(tree, self.repo_path)
        
        (self.refs_dir / "HEAD").write_text(commit.hash)
        self.index_file.write_text("{}")
