from pydantic import BaseModel
from typing import List, Optional, Dict, Any

class MessageResponse(BaseModel):
    message: str

class InitRequest(BaseModel):
    pass

class AddRequest(BaseModel):
    files: List[str]

class AddResponse(BaseModel):
    added_files: List[str]

class CommitRequest(BaseModel):
    message: str

class CommitResponse(BaseModel):
    commit_hash: str
    message: str

class CheckoutRequest(BaseModel):
    commit_hash: str

# Visualization Endpoints Schemas
class TreeNode(BaseModel):
    name: str
    type: str # 'tree' or 'blob'
    hash: str
    children: Optional[List['TreeNode']] = None

class CommitGraphNode(BaseModel):
    id: str
    message: str
    parent: Optional[str]
    timestamp: int

class CommitGraphResponse(BaseModel):
    nodes: List[CommitGraphNode]

class TrieNode(BaseModel):
    name: str
    hash: Optional[str] = None
    children: Optional[List['TrieNode']] = None

class TreeDiffResponse(BaseModel):
    changed_nodes: List[str]
    unchanged_nodes: List[str]
