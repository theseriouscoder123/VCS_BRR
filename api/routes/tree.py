from fastapi import APIRouter, Depends, HTTPException
from typing import List, Dict, Any

from api.schemas import TreeNode, TrieNode
from api.dependencies import get_repository
from repo.repository import Repository

router = APIRouter(prefix="/tree", tags=["Tree Data Structures"])

def _build_tree_node(repo: Repository, name: str, obj_hash: str) -> TreeNode:
    """Recursively fetch tree and blob data to build full Merkle Tree graph."""
    obj = repo.store.load(obj_hash)
    if not obj:
        return TreeNode(name=name, type="unknown", hash=obj_hash)
        
    obj_type = getattr(obj, "type", "unknown")
    if obj_type == "tree":
        children = []
        # obj.children might contain actual Tree/Blob objects or lazy dicts
        for child_name, child_data in obj.children.items():
            child_hash = child_data["hash"] if isinstance(child_data, dict) else getattr(child_data, "hash")
            children.append(_build_tree_node(repo, child_name, child_hash))
        return TreeNode(name=name, type="tree", hash=obj_hash, children=children)
    else:
        return TreeNode(name=name, type="blob", hash=obj_hash)

def _build_api_trie_node(name: str, core_node) -> TrieNode:
    children = []
    for child_name, child_node in core_node.children.items():
        children.append(_build_api_trie_node(child_name, child_node))
    return TrieNode(
        name=name,
        hash=core_node.blob_hash,
        children=children if children else None
    )

@router.get("/trie", response_model=TrieNode)
def get_staging_trie(repo: Repository = Depends(get_repository)):
    """Fetch the Trie structure tracking all staged files."""
    try:
        trie = repo._load_index()
        return _build_api_trie_node("root", trie.root)
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

@router.get("/{commit_hash}", response_model=TreeNode)
def get_commit_tree(commit_hash: str, repo: Repository = Depends(get_repository)):
    """Fetch the fully expanded Merkle tree of a specific commit."""
    try:
        commit = repo.store.load(commit_hash)
        if not commit or getattr(commit, "type", None) != "commit":
            raise HTTPException(status_code=404, detail="Commit not found")
            
        return _build_tree_node(repo, "root", commit.tree_hash)
    except Exception as e:
        raise HTTPException(status_code=404, detail=f"Error loading tree: {str(e)}")
