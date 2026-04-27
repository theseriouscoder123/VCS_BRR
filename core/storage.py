from pathlib import Path
from utils.serializer import serialize, deserialize

class ObjectStore:
    """
    Hash Table Object Store
    Key = hash, Value = Python Object (Blob, Tree, Commit)
    Persistent disk storage with in-memory caching for performance.
    """
    def __init__(self, repo_path: str = ".repo"):
        self.repo_path = Path(repo_path)
        self.objects_dir = self.repo_path / "objects"
        self._cache = {}
        
    def save(self, obj):
        """Saves an object to disk and caches it in memory."""
        if obj.hash in self._cache:
            return  # Fast path: already saved
            
        data = serialize(obj)
        object_path = self.objects_dir / obj.hash
        
        # Ensure objects dir exists in case called before full repo initialization
        self.objects_dir.mkdir(parents=True, exist_ok=True)
            
        # Write to disk if it doesn't already exist (deduplication)
        if not object_path.exists():
            object_path.write_bytes(data)
            
        self._cache[obj.hash] = obj
        
    def load(self, hash_val: str):
        """Loads an object from cache or disk by its hash."""
        if hash_val in self._cache:
            return self._cache[hash_val]
            
        object_path = self.objects_dir / hash_val
        if not object_path.exists():
            raise FileNotFoundError(f"Object {hash_val} not found in store")
            
        data = object_path.read_bytes()
        obj = deserialize(data)
        
        # Safety check: ensure hash deterministic matching
        if obj.hash != hash_val:
            raise ValueError(f"Corrupted object: expected hash {hash_val}, got {obj.hash}")
            
        self._cache[hash_val] = obj
        return obj
