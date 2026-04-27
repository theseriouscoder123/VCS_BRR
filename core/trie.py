class TrieNode:
    def __init__(self):
        self.children = {}
        self.blob_hash = None # Populated if it represents an exact file

class Trie:
    """
    Trie structure for efficient directory layout caching and path traversal.
    Specifically used by the Staging Index to manage files requested via `add()`.
    """
    def __init__(self):
        self.root = TrieNode()

    def insert(self, path_parts: list[str], blob_hash: str):
        node = self.root
        for part in path_parts:
            if part not in node.children:
                node.children[part] = TrieNode()
            node = node.children[part]
        node.blob_hash = blob_hash

    def get(self, path_parts: list[str]) -> str | None:
        node = self.root
        for part in path_parts:
            if part not in node.children:
                return None
            node = node.children[part]
        return node.blob_hash

    def get_all_files(self, node=None, prefix=None) -> dict[str, str]:
        """
        Recursively retrieves all registered filesystem paths and their associated Blob hashes.
        Returns format: { "src/main.py": "abc123hash..." }
        """
        if node is None:
            node = self.root
        if prefix is None:
            prefix = []
            
        result = {}
        if node.blob_hash is not None:
            # Reconstruct posix path string
            result["/".join(prefix)] = node.blob_hash
            
        for name, child in node.children.items():
            result.update(self.get_all_files(child, prefix + [name]))
            
        return result
