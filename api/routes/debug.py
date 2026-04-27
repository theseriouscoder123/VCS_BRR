from fastapi import APIRouter, Depends, HTTPException
from typing import List, Set, Dict, Any

from api.schemas import TreeDiffResponse
from api.dependencies import get_repository
from repo.repository import Repository

router = APIRouter(prefix="/debug", tags=["Debug functionality"])

def _collect_hashes(repo: Repository, tree_hash: str) -> Set[str]:
    """Recursively collect every object hash present in a given Merkle tree."""
    hashes = {tree_hash}
    obj = repo.store.load(tree_hash)
    if not obj:
        return hashes
        
    if getattr(obj, "type", "unknown") == "tree":
        for child_data in obj.children.values():
            child_hash = child_data["hash"] if isinstance(child_data, dict) else getattr(child_data, "hash")
            if child_hash:
                hashes.update(_collect_hashes(repo, child_hash))
    return hashes

@router.get("/tree-diff", response_model=TreeDiffResponse)
def get_tree_diff(old_commit: str, new_commit: str, repo: Repository = Depends(get_repository)):
    """Compare structural Merkle Tree hash presence between two commits."""
    try:
        old_c = repo.store.load(old_commit)
        new_c = repo.store.load(new_commit)
        
        if not old_c or getattr(old_c, "type", None) != "commit":
            raise HTTPException(status_code=404, detail=f"Commit not found: {old_commit}")
        if not new_c or getattr(new_c, "type", None) != "commit":
            raise HTTPException(status_code=404, detail=f"Commit not found: {new_commit}")
            
        old_hashes = _collect_hashes(repo, old_c.tree_hash)
        new_hashes = _collect_hashes(repo, new_c.tree_hash)
        
        unchanged = list(old_hashes.intersection(new_hashes))
        changed = list(new_hashes.difference(old_hashes))  # Hashes in new that are not in old
        
        return TreeDiffResponse(
            changed_nodes=changed,
            unchanged_nodes=unchanged
        )
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))
