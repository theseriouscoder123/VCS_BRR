import hashlib

def hash_content(data: bytes) -> str:
    """
    Generate a SHA-256 hash for raw byte content (typically used for Blobs).
    """
    return hashlib.sha256(data).hexdigest()

def hash_tree(children: list[tuple[str, str, str]]) -> str:
    """
    Generate a SHA-256 hash for a Merkle tree node.
    Requires a list of children: (type: 'blob'|'tree', name: str, hash_val: str)
    Sorts by name to ensure determinism.
    """
    # Sort by name (index 1) to guarantee identical hash for identical contents
    # regardless of memory/insertion order
    sorted_children = sorted(children, key=lambda x: x[1])
    
    # We construct a predictable byte stream
    hasher = hashlib.sha256()
    for child_type, name, hash_val in sorted_children:
        # Example format: "blob my_file.txt abc123def456\n"
        child_str = f"{child_type} {name} {hash_val}\n"
        hasher.update(child_str.encode("utf-8"))
        
    return hasher.hexdigest()

def hash_commit(tree_hash: str, parent_hash: str | None, message: str, timestamp: str) -> str:
    """
    Generate a SHA-256 hash for a commit object.
    parent_hash can be empty string or None for initial commits.
    """
    hasher = hashlib.sha256()
    hasher.update(f"tree {tree_hash}\n".encode("utf-8"))
    
    if parent_hash:
        hasher.update(f"parent {parent_hash}\n".encode("utf-8"))
        
    hasher.update(f"timestamp {timestamp}\n".encode("utf-8"))
    hasher.update(b"\n")
    hasher.update(message.encode("utf-8"))
    
    return hasher.hexdigest()
