from fastapi import APIRouter, Depends, HTTPException
from typing import List, Dict, Any

from api.schemas import InitRequest, MessageResponse, AddRequest, AddResponse
from api.dependencies import get_repository
from repo.repository import Repository

router = APIRouter(prefix="/repo", tags=["Repository"])

import os

@router.get("/info")
def repo_info(repo: Repository = Depends(get_repository)):
    repo_name = os.environ.get("VCS_REPO_NAME", "Nexus VCS")
    repo_path = str(repo.vcs_dir.parent) if repo.vcs_dir else "None"
    return {"name": repo_name, "path": repo_path}

@router.post("/init", response_model=MessageResponse)
def init_repo(request: InitRequest, repo: Repository = Depends(get_repository)):
    try:
        msg = repo.init()
        return MessageResponse(message=msg)
    except FileExistsError as e:
        raise HTTPException(status_code=400, detail=str(e))

@router.post("/add", response_model=AddResponse)
def add_files(request: AddRequest, repo: Repository = Depends(get_repository)):
    try:
        added = []
        for file_path in request.files:
            rel_path = repo.add(file_path)
            if rel_path:
                added.append(rel_path)
        return AddResponse(added_files=added)
    except (RuntimeError, FileNotFoundError) as e:
        raise HTTPException(status_code=400, detail=str(e))

@router.get("/status")
def status(repo: Repository = Depends(get_repository)):
    try:
        return repo.status()
    except RuntimeError as e:
        raise HTTPException(status_code=400, detail=str(e))

@router.get("/diff")
def diff(file_path: str, repo: Repository = Depends(get_repository)):
    try:
        diff_lines = repo.diff(file_path)
        return {"diff": diff_lines}
    except (RuntimeError, FileNotFoundError) as e:
        raise HTTPException(status_code=404, detail=str(e))
