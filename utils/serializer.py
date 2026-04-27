def serialize(obj) -> bytes:
    """
    Serializes an object (Blob, Tree, Commit) into bytes.
    Format:
    [type]\n
    [content_bytes]
    """
    type_bytes = obj.type.encode('utf-8')
    content_bytes = obj.serialize()
    return type_bytes + b'\n' + content_bytes

def deserialize(data: bytes):
    """
    Reads the type prefix, extracts content, and delegates
    deserialization to the correct domain class.
    """
    from core.blob import Blob
    from core.tree import Tree
    from core.commit import Commit
    
    parts = data.split(b'\n', 1)
    if len(parts) != 2:
        raise ValueError("Corrupted object data: Missing type header")
        
    obj_type = parts[0].decode('utf-8')
    content = parts[1]
    
    if obj_type == "blob":
        return Blob.deserialize(content)
    elif obj_type == "tree":
        return Tree.deserialize(content)
    elif obj_type == "commit":
        return Commit.deserialize(content)
    else:
        raise ValueError(f"Unknown object type: {obj_type}")
