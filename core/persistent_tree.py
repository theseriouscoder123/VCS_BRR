import os
from core.tree import Tree
from core.blob import Blob

def _debug(msg: str):
    if os.environ.get('VCS_DEBUG') == '1':
        print(f"\033[90m[DEBUG] {msg}\033[0m")

def update_tree_path(current_tree: Tree | None, path_parts: list[str], new_blob: Blob) -> Tree:
    if not path_parts:
        raise ValueError("path_parts cannot be empty")
        
    part = path_parts[0]
    
    # Base case: we have reached the target filename
    if len(path_parts) == 1:
        new_children = current_tree.children.copy() if current_tree else {}
        
        # Log reused nodes
        if current_tree:
            for child_name, child in new_children.items():
                if child_name != part:
                    child_hash = getattr(child, 'hash', None) or (child.get('hash') if isinstance(child, dict) else '?')
                    _debug(f"Reused node: '{child_name}' ({str(child_hash)[:8]})")
                    
        new_children[part] = new_blob
        name = current_tree.name if current_tree else ""
        new_tree = Tree(name=name, children=new_children)
        _debug(f"New tree node created: '{name or '<root>'}' ({new_tree.hash[:8]})")
        return new_tree

    new_children = current_tree.children.copy() if current_tree else {}
    
    # Log reused nodes
    if current_tree:
        for child_name, child in new_children.items():
            if child_name != part:
                child_hash = getattr(child, 'hash', None) or (child.get('hash') if isinstance(child, dict) else '?')
                _debug(f"Reused node: '{child_name}' ({str(child_hash)[:8]})")
                
    child_node = new_children.get(part)
    
    if child_node and not isinstance(child_node, Tree):
        if hasattr(child_node, 'type') and child_node.type == 'blob':
            raise ValueError(f"Cannot traverse through '{part}' as it is a file, not a directory.")
        if isinstance(child_node, dict) and child_node.get('type') == 'blob':
            raise ValueError(f"Cannot traverse through lazy blob '{part}'.")
            
    new_child_tree = update_tree_path(child_node, path_parts[1:], new_blob)
    new_child_tree.name = part
    
    new_children[part] = new_child_tree
    
    name = current_tree.name if current_tree else ""
    new_tree = Tree(name=name, children=new_children)
    _debug(f"New tree node created: '{name or '<root>'}' ({new_tree.hash[:8]})")
    return new_tree
