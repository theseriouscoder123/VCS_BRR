from core.hashing import hash_tree

class Tree:
    """
    Represents a directory in our Merkle Tree structure.
    Contains references to child Blobs or Trees.
    """
    type = "tree"

    def __init__(self, name: str, children: dict = None):
        """
        name: The local name of the directory.
        children: dict mapping child names to actual Nodes (Blob/Tree) 
                  or to simple dict references (when lazy-loaded from disk).
        """
        self.name = name
        self.children = children if children is not None else {}
        self.hash = self._compute_hash()

    def _compute_hash(self) -> str:
        child_entries = []
        for child_name, child in self.children.items():
            if hasattr(child, 'type') and hasattr(child, 'hash'):
                # Fully loaded Python object
                child_entries.append((child.type, child_name, child.hash))
            elif isinstance(child, dict) and 'type' in child and 'hash' in child:
                # Lazy-loaded stub from ObjectStore
                child_entries.append((child['type'], child_name, child['hash']))
            else:
                raise ValueError(f"Invalid child element in Tree '{self.name}'")
                
        return hash_tree(child_entries)

    def add_child(self, name: str, child_node):
        """Adds or overwrites a child, automatically recomputing the hash."""
        self.children[name] = child_node
        self.hash = self._compute_hash()
        
    def get_child(self, name: str):
        return self.children.get(name)

    def serialize(self) -> bytes:
        """
        Serializes the Tree into a deterministic plaintext manifest of its children.
        Format per line: "child_type child_name child_hash"
        """
        lines = []
        for child_name, child in self.children.items():
            if hasattr(child, 'type') and hasattr(child, 'hash'):
                lines.append(f"{child.type} {child_name} {child.hash}")
            else:
                lines.append(f"{child['type']} {child_name} {child['hash']}")
        
        # Must sort properly to guarantee byte-for-byte similarity for deduplication
        lines.sort()
        return ("\n".join(lines)).encode('utf-8')

    @classmethod
    def deserialize(cls, data: bytes) -> 'Tree':
        """
        Reconstructs the Tree.
        Note: The Tree does not persist its own name on disk to allow for deduplication 
        (two folders with different names but identical contents yield the same Tree object).
        """
        tree = cls(name="<lazy_name_resolved_by_parent>")
        
        if not data.strip():
            tree.hash = tree._compute_hash()
            return tree
            
        text = data.decode('utf-8')
        children = {}
        for line in text.split('\n'):
            if not line.strip():
                continue
            parts = line.split(' ', 2)
            if len(parts) == 3:
                c_type, c_name, c_hash = parts
                children[c_name] = {'type': c_type, 'hash': c_hash}
                
        tree.children = children
        # Compute hash to verify it matches what ObjectStore expects naturally
        tree.hash = tree._compute_hash()
        return tree

    def __repr__(self) -> str:
        name_part = f"'{self.name}' " if self.name and not self.name.startswith("<lazy") else ""
        return f"<Tree {name_part}{self.hash[:8]} children={len(self.children)}>"
