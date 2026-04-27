import time
from core.hashing import hash_commit

class Commit:
    """
    Represents an immutable snapshot of the project history.
    Links a Merkle Tree snapshot to its parent commit(s) and metadata.
    """
    type = "commit"

    def __init__(self, tree_hash: str, parent_hash: str | None, message: str, timestamp: str = None):
        self.tree_hash = tree_hash
        self.parent_hash = parent_hash
        self.message = message
        self.timestamp = timestamp or str(int(time.time()))
        
        self.hash = hash_commit(
            tree_hash=self.tree_hash,
            parent_hash=self.parent_hash,
            message=self.message,
            timestamp=self.timestamp
        )

    def serialize(self) -> bytes:
        """
        Dumps the Commit into a predictable plaintext byte structure mimicking Git.
        """
        lines = [f"tree {self.tree_hash}"]
        if self.parent_hash:
            lines.append(f"parent {self.parent_hash}")
        lines.append(f"timestamp {self.timestamp}")
        lines.append("") # Empty line to isolate the message body
        lines.append(self.message)
        
        return "\n".join(lines).encode('utf-8')

    @classmethod
    def deserialize(cls, data: bytes) -> 'Commit':
        """
        Reconstructs the Commit from binary disk format.
        """
        text = data.decode('utf-8')
        
        # Split on the first double-newline to isolate headers from the message body
        parts = text.split('\n\n', 1)
        if len(parts) != 2:
            raise ValueError("Corrupted commit object: missing message body separation")
            
        header_text, message = parts
        
        tree_hash = None
        parent_hash = None
        timestamp = None
        
        for line in header_text.split('\n'):
            if line.startswith("tree "):
                tree_hash = line.split(" ", 1)[1].strip()
            elif line.startswith("parent "):
                parent_hash = line.split(" ", 1)[1].strip()
            elif line.startswith("timestamp "):
                timestamp = line.split(" ", 1)[1].strip()
                
        if not tree_hash or not timestamp:
            raise ValueError("Corrupted commit object: missing mandatory header fields")
            
        return cls(
            tree_hash=tree_hash,
            parent_hash=parent_hash or None,
            message=message,
            timestamp=timestamp
        )

    def __repr__(self) -> str:
        return f"<Commit {self.hash[:8]} tree={self.tree_hash[:8]}>"
