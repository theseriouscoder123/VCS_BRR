from core.hashing import hash_content

class Blob:
    """
    Represents the content of a file (leaf node in our Merkle Tree).
    Contains no metadata about the file's name or path.
    """
    type = "blob"

    def __init__(self, content: bytes):
        if not isinstance(content, bytes):
            raise TypeError("Blob content must be bytes")
        self.content = content
        self.hash = hash_content(content)
        
    def serialize(self) -> bytes:
        return self.content
        
    @classmethod
    def deserialize(cls, data: bytes) -> 'Blob':
        return cls(data)

    def __repr__(self) -> str:
        return f"<Blob {self.hash[:8]}>"
