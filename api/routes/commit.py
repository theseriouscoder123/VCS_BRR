from fastapi import APIRouter, Depends, HTTPException
from typing import List, Dict, Any

from api.schemas import CommitRequest, CommitResponse, CheckoutRequest, MessageResponse, CommitGraphNode, CommitGraphResponse
from api.dependencies import get_repository
from repo.repository import Repository

router = APIRouter(prefix="/commit", tags=["Commit"])

@router.post("/", response_model=CommitResponse)
def commit_changes(request: CommitRequest, repo: Repository = Depends(get_repository)):
    try:
        commit_hash = repo.commit(request.message)
        return CommitResponse(commit_hash=commit_hash, message=request.message)
    except (RuntimeError, ValueError) as e:
        raise HTTPException(status_code=400, detail=str(e))

@router.get("/log")
def log_history(repo: Repository = Depends(get_repository)):
    try:
        history = repo.log()
        # Convert internal commit objects to simple dicts for JSON
        return {
            "history": [
                {
                    "hash": c.hash,
                    "parent_hash": c.parent_hash,
                    "message": c.message,
                    "timestamp": c.timestamp
                } for c in history
            ]
        }
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

@router.post("/checkout", response_model=MessageResponse)
def checkout_commit(request: CheckoutRequest, repo: Repository = Depends(get_repository)):
    try:
        repo.checkout(request.commit_hash)
        return MessageResponse(message=f"Checked out commit {request.commit_hash[:8]}")
    except (RuntimeError, ValueError) as e:
        raise HTTPException(status_code=404, detail=str(e))

@router.get("/commit-graph", response_model=CommitGraphResponse)
def commit_graph(repo: Repository = Depends(get_repository)):
    try:
        history = repo.log()
        nodes = [
            CommitGraphNode(
                id=c.hash,
                message=c.message,
                parent=c.parent_hash,
                timestamp=int(c.timestamp)
            ) for c in history
        ]
        return CommitGraphResponse(nodes=nodes)
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

