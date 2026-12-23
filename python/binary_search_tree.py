import random

class TreeNode:
    def __init__(self, value):
        self.value = value
        self.left = None
        self.right = None

class BinaryTree:
    def __init__(self):
        self.root = None
    
    def insert(self, value):
        if not self.root:
            self.root = TreeNode(value)
        else:
            self._insert_recursive(self.root, value)
    
    def _insert_recursive(self, node, value):
        if value < node.value:
            if node.left is None:
                node.left = TreeNode(value)
            else:
                self._insert_recursive(node.left, value)
        else:
            if node.right is None:
                node.right = TreeNode(value)
            else:
                self._insert_recursive(node.right, value)

    def in_order_traversal(self, node):
        if node:
            self.in_order_traversal(node.left)
            print(node.value, end=" ")
            self.in_order_traversal(node.right)

    def generate_random_tree(self, num_nodes, min_val=0, max_val=100):
        if num_nodes < 0:
            raise ValueError("node count cannot be negative")
        domain = list(range(min_val, max_val + 1))
        if num_nodes > len(domain):
            raise ValueError("node count exceeds value domain")
        rng = random.Random()
        for value in rng.sample(domain, num_nodes):
            self.insert(value)

# Example usage
if __name__ == "__main__":
    tree = BinaryTree()
    tree.generate_random_tree(10)
    print("In-order traversal of the generated tree:")
    tree.in_order_traversal(tree.root)