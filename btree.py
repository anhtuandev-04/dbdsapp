"""
B-Tree implementation (order 3) for indexing student records.
Order 3 means:
  - Each node has at most 2 keys and 3 children
  - Each non-root node has at least 1 key
  - Root can have 0 keys (empty tree) or at least 1 key
"""


class BTreeNode:
    def __init__(self, leaf=True):
        self.keys = []      # List of (key_value, record_pointer) tuples
        self.children = []   # List of child BTreeNode
        self.leaf = leaf
        self.highlighted = False  # For visualization

    def __repr__(self):
        return f"BTreeNode(keys={[k[0] for k in self.keys]}, leaf={self.leaf})"


class BTree:
    """B-Tree of order t (minimum degree).
    For order 3 tree: t=2, max_keys=3, max_children=4
    """

    def __init__(self, t=2):
        self.t = t  # Minimum degree
        self.root = BTreeNode(leaf=True)
        self.change_log = []  # Track changes for visualization

    def clear_highlights(self, node=None):
        if node is None:
            node = self.root
        node.highlighted = False
        for child in node.children:
            self.clear_highlights(child)

    def search(self, key, node=None):
        """Search for a key in the B-Tree. Returns (node, index) or None."""
        if node is None:
            node = self.root
        i = 0
        while i < len(node.keys) and key > node.keys[i][0]:
            i += 1
        if i < len(node.keys) and key == node.keys[i][0]:
            node.highlighted = True
            return node, i
        if node.leaf:
            return None
        return self.search(key, node.children[i])

    def search_by_name(self, name, node=None, results=None):
        """Search for records matching a name (partial match). 
        This requires scanning all nodes since name is not the index key structure for ID index."""
        if results is None:
            results = []
        if node is None:
            node = self.root
        for key_val, record in node.keys:
            if name.lower() in record.get('name', '').lower():
                results.append(record)
                node.highlighted = True
        if not node.leaf:
            for child in node.children:
                self.search_by_name(name, child, results)
        return results

    def insert(self, key, record):
        """Insert a key-record pair into the B-Tree."""
        self.change_log.append(('insert', key))
        root = self.root
        if len(root.keys) == 2 * self.t - 1:
            # Root is full, need to split
            new_root = BTreeNode(leaf=False)
            new_root.children.append(self.root)
            self._split_child(new_root, 0)
            self.root = new_root
            self._insert_non_full(new_root, key, record)
        else:
            self._insert_non_full(root, key, record)

    def _insert_non_full(self, node, key, record):
        i = len(node.keys) - 1
        if node.leaf:
            # Insert into leaf
            node.keys.append(None)
            while i >= 0 and key < node.keys[i][0]:
                node.keys[i + 1] = node.keys[i]
                i -= 1
            node.keys[i + 1] = (key, record)
        else:
            # Find child to recurse into
            while i >= 0 and key < node.keys[i][0]:
                i -= 1
            i += 1
            if len(node.children[i].keys) == 2 * self.t - 1:
                self._split_child(node, i)
                if key > node.keys[i][0]:
                    i += 1
            self._insert_non_full(node.children[i], key, record)

    def _split_child(self, parent, i):
        """Split the i-th child of parent."""
        t = self.t
        child = parent.children[i]
        new_node = BTreeNode(leaf=child.leaf)

        # Move the last t-1 keys to new_node
        mid_key = child.keys[t - 1]
        new_node.keys = child.keys[t:]
        child.keys = child.keys[:t - 1]

        if not child.leaf:
            new_node.children = child.children[t:]
            child.children = child.children[:t]

        parent.children.insert(i + 1, new_node)
        parent.keys.insert(i, mid_key)

    def delete(self, key):
        """Delete a key from the B-Tree."""
        self.change_log.append(('delete', key))
        self._delete(self.root, key)
        # If root has no keys but has a child, make child the new root
        if len(self.root.keys) == 0 and not self.root.leaf:
            self.root = self.root.children[0]

    def _delete(self, node, key):
        t = self.t
        i = 0
        while i < len(node.keys) and key > node.keys[i][0]:
            i += 1

        if i < len(node.keys) and key == node.keys[i][0]:
            # Key found in this node
            if node.leaf:
                # Case 1: Key is in a leaf node
                node.keys.pop(i)
            else:
                # Case 2: Key is in an internal node
                if len(node.children[i].keys) >= t:
                    # Case 2a: Predecessor child has enough keys
                    pred = self._get_predecessor(node, i)
                    node.keys[i] = pred
                    self._delete(node.children[i], pred[0])
                elif len(node.children[i + 1].keys) >= t:
                    # Case 2b: Successor child has enough keys
                    succ = self._get_successor(node, i)
                    node.keys[i] = succ
                    self._delete(node.children[i + 1], succ[0])
                else:
                    # Case 2c: Both children have t-1 keys, merge
                    self._merge(node, i)
                    self._delete(node.children[i], key)
        else:
            # Key not in this node
            if node.leaf:
                return  # Key not found

            # Ensure child has enough keys
            if len(node.children[i].keys) < t:
                self._fill(node, i)
                # After fill, the index might change
                if i > len(node.keys):
                    i -= 1
                # Re-check where the key should be
                # The key might have moved due to merge
                j = 0
                while j < len(node.keys) and key > node.keys[j][0]:
                    j += 1
                if j < len(node.keys) and key == node.keys[j][0]:
                    self._delete(node, key)
                    return
                i = j

            self._delete(node.children[i], key)

    def _get_predecessor(self, node, i):
        current = node.children[i]
        while not current.leaf:
            current = current.children[-1]
        return current.keys[-1]

    def _get_successor(self, node, i):
        current = node.children[i + 1]
        while not current.leaf:
            current = current.children[0]
        return current.keys[0]

    def _fill(self, node, i):
        t = self.t
        if i > 0 and len(node.children[i - 1].keys) >= t:
            self._borrow_from_prev(node, i)
        elif i < len(node.children) - 1 and len(node.children[i + 1].keys) >= t:
            self._borrow_from_next(node, i)
        else:
            if i < len(node.children) - 1:
                self._merge(node, i)
            else:
                self._merge(node, i - 1)

    def _borrow_from_prev(self, node, i):
        child = node.children[i]
        sibling = node.children[i - 1]

        child.keys.insert(0, node.keys[i - 1])
        node.keys[i - 1] = sibling.keys.pop()

        if not child.leaf:
            child.children.insert(0, sibling.children.pop())

    def _borrow_from_next(self, node, i):
        child = node.children[i]
        sibling = node.children[i + 1]

        child.keys.append(node.keys[i])
        node.keys[i] = sibling.keys.pop(0)

        if not child.leaf:
            child.children.append(sibling.children.pop(0))

    def _merge(self, node, i):
        child = node.children[i]
        sibling = node.children[i + 1]

        child.keys.append(node.keys.pop(i))
        child.keys.extend(sibling.keys)
        child.children.extend(sibling.children)
        child.leaf = child.leaf and sibling.leaf

        node.children.pop(i + 1)

    def get_all_records(self, node=None, records=None):
        """Traverse the tree in order and collect all records."""
        if records is None:
            records = []
        if node is None:
            node = self.root
        for i, (key, record) in enumerate(node.keys):
            if not node.leaf and i < len(node.children):
                self.get_all_records(node.children[i], records)
            records.append(record)
        if not node.leaf and len(node.children) > len(node.keys):
            self.get_all_records(node.children[-1], records)
        return records

    def is_empty(self):
        return len(self.root.keys) == 0

    def get_tree_structure(self, node=None, level=0):
        """Get tree structure as a list of (level, keys, is_highlighted) for visualization."""
        if node is None:
            node = self.root
        result = []
        result.append((level, [k[0] for k in node.keys], node.highlighted, node))
        if not node.leaf:
            for child in node.children:
                result.extend(self.get_tree_structure(child, level + 1))
        return result
