"""Pygame-free structural model for Nexum.

Primary nodes form a directed cycle using direct backward edges and auxiliary
forward two-edge paths. External nodes form an independent directed cycle.
BST leaves point to the external node owned by their primary.
"""

import random
import re

MIN_PRIMARY_NODES = 3
MAX_DISPLAY_NODES = 14
MIN_TREE_SIZE = 3
MAX_TREE_SIZE = 9
TREE_VALUE_MIN = 0
TREE_VALUE_MAX = 23
PRIMARY_VALUE_MIN = 3
PRIMARY_VALUE_MAX = 9

_INTEGER_TEXT = re.compile(r"[+-]?\d+")


class StructuralError(ValueError):
    """A requested operation would break a structural invariant."""


class AuxiliaryNode:
    def __init__(self, target):
        self.target = target


class ExternalNode:
    def __init__(self, value, primary):
        self.value = value
        self.primary = primary
        self.direct = None


class TreeNode:
    def __init__(self, value):
        self.value = value
        self.left = None
        self.right = None
        self.leaf_target = None


class PrimaryNode:
    """Primary cycle member. When a tree is generated, this node is its root."""

    def __init__(self, value):
        self.value = value
        self.direct = None
        self.auxiliary = None
        self.attachment = None
        self.external = None
        self.left = None
        self.right = None
        self.leaf_target = None
        self.tree_expanded = False

    def generate_tree(self, rng=None):
        """Generate a BST of ``value`` nodes rooted at this primary.

        Values are drawn without replacement from 0 through 23. The root
        value is this primary's value and counts toward the size. Generation
        stops early only when the domain is exhausted.
        """
        if self.tree_expanded:
            return
        if isinstance(self.value, bool) or not isinstance(self.value, int):
            raise StructuralError("tree generation requires an integer primary value")
        if not MIN_TREE_SIZE <= self.value <= MAX_TREE_SIZE:
            raise StructuralError(
                f"tree size must be between {MIN_TREE_SIZE} and {MAX_TREE_SIZE}"
            )
        if self.external is None:
            raise StructuralError("a composite primary requires an external node")
        generator = rng if rng is not None else random.Random()
        used = set()
        if TREE_VALUE_MIN <= self.value <= TREE_VALUE_MAX:
            used.add(self.value)
        allowed = [
            value
            for value in range(TREE_VALUE_MIN, TREE_VALUE_MAX + 1)
            if value not in used
        ]
        for chosen in generator.sample(allowed, min(self.value - 1, len(allowed))):
            insert_bst(self, chosen)
            used.add(chosen)
        connect_leaves(self, self.external)
        self.tree_expanded = True

    def expand_with(self, values):
        """Insert ``values`` in order and connect leaves to the external node."""
        if self.tree_expanded:
            raise StructuralError("tree is already expanded")
        if self.external is None:
            raise StructuralError("a composite primary requires an external node")
        values = tuple(values)
        if len(values) != self.value:
            raise StructuralError("BST size must equal the primary tree size")
        if len(set(values)) != len(values):
            raise StructuralError("BST values must be distinct")
        if self.value not in values:
            raise StructuralError("BST values must contain the primary value")
        for value in values:
            if value != self.value:
                insert_bst(self, value)
        connect_leaves(self, self.external)
        self.tree_expanded = True


def insert_bst(root, value):
    """Insert a distinct value. Left children are smaller; right children are greater."""
    if isinstance(value, bool) or not isinstance(value, int):
        raise StructuralError("BST values must be integers")
    if not TREE_VALUE_MIN <= value <= TREE_VALUE_MAX:
        raise StructuralError(
            f"BST values must be between {TREE_VALUE_MIN} and {TREE_VALUE_MAX}"
        )
    current = root
    while True:
        if value == current.value:
            raise StructuralError("BST values must be distinct")
        if value < current.value:
            if current.left is None:
                current.left = TreeNode(value)
                return
            current = current.left
        else:
            if current.right is None:
                current.right = TreeNode(value)
                return
            current = current.right


def connect_leaves(root, external):
    """Point every leaf at ``external``. Child links are left unchanged."""
    stack = [root]
    seen = set()
    while stack:
        node = stack.pop()
        identity = id(node)
        if identity in seen:
            raise StructuralError("binary search tree child edges contain a cycle")
        seen.add(identity)
        if node.left is None and node.right is None:
            node.leaf_target = external
        else:
            node.leaf_target = None
            if node.left is not None:
                stack.append(node.left)
            if node.right is not None:
                stack.append(node.right)


def forward_primary(node):
    """Return the next primary along the auxiliary path, or None."""
    auxiliary = node.auxiliary
    if auxiliary is None:
        return None
    return auxiliary.target


def iter_tree_nodes(root):
    stack = [root]
    seen = set()
    while stack:
        node = stack.pop()
        identity = id(node)
        if identity in seen:
            break
        seen.add(identity)
        yield node
        if node.left is not None:
            stack.append(node.left)
        if node.right is not None:
            stack.append(node.right)


def _require_integer_count(count, minimum):
    if isinstance(count, bool) or not isinstance(count, int):
        raise StructuralError("primary node count must be an integer")
    if count < minimum:
        raise StructuralError(
            f"at least {minimum} primary nodes are required"
        )


def parse_primary_count(text, minimum=MIN_PRIMARY_NODES, maximum=MAX_DISPLAY_NODES):
    """Parse the menu entry. Accepts an integer in the closed display range."""
    if isinstance(text, bool) or not isinstance(text, str):
        raise StructuralError("Invalid input. Enter an integer.")
    stripped = text.strip()
    if not _INTEGER_TEXT.fullmatch(stripped):
        raise StructuralError("Invalid input. Enter an integer.")
    value = int(stripped)
    if value < minimum or value > maximum:
        raise StructuralError(
            f"Please enter a number between {minimum} and {maximum}."
        )
    return value


class DirectedCircularList:
    """Directed circular list simulated by auxiliary nodes.

    Forward navigation follows two edges through the auxiliary node.
    Backward navigation follows the single direct edge. Neither direction
    stores the other direction's edge, so the two paths are not reciprocal.
    """

    def __init__(self):
        self.head = None
        self.tail = None
        self.current = None
        self._nodes = []

    def __len__(self):
        return len(self._nodes)

    @property
    def count(self):
        return len(self._nodes)

    @property
    def primaries(self):
        return tuple(self._nodes)

    def add_node(self, value):
        if len(self._nodes) >= MAX_DISPLAY_NODES:
            raise StructuralError(
                f"primary node count cannot exceed {MAX_DISPLAY_NODES}"
            )
        node = PrimaryNode(value)
        self._nodes.append(node)
        if self.current is None:
            self.current = node
        self._relink()
        return node

    def remove_node(self, node):
        try:
            index = self._nodes.index(node)
        except ValueError as exc:
            raise StructuralError("node is not in the structure") from exc
        self._detach(node)
        del self._nodes[index]
        if self.current is node:
            if self._nodes:
                self.current = self._nodes[index % len(self._nodes)]
            else:
                self.current = None
        self._relink()
        return node

    def push(self, value):
        self.add_node(value)

    def pop(self):
        if not self._nodes:
            return None
        return self.remove_node(self.tail).value

    def enqueue(self, value):
        self.add_node(value)

    def dequeue(self):
        if not self._nodes:
            return None
        return self.remove_node(self.head).value

    def move_forward(self):
        if self.current is None:
            return None
        nxt = forward_primary(self.current)
        if nxt is None:
            return None
        self.current = nxt
        return self.current.value

    def move_backward(self):
        if self.current is None or self.current.direct is None:
            return None
        self.current = self.current.direct
        return self.current.value

    def set_pointer(self, node_value, data_structure):
        node = self._find_by_value(node_value)
        if node is None:
            return False
        node.attachment = data_structure
        return True

    def get_pointer(self, node_value):
        node = self._find_by_value(node_value)
        if node is None:
            return None
        return node.attachment

    def remove_pointer(self, node_value):
        node = self._find_by_value(node_value)
        if node is None:
            return False
        node.attachment = None
        return True

    def traverse_forward(self):
        if not self.head:
            print("List is empty")
            return
        current = self.head
        returned = False
        for _ in range(self.count):
            pointer_info = f" -> {current.attachment}" if current.attachment else ""
            print(f"{current.value}{pointer_info}", end=" -> ")
            nxt = forward_primary(current)
            if nxt is None or nxt is self.head:
                returned = nxt is self.head
                break
            current = nxt
        print("(Back to head)" if returned else "(end)")

    def traverse_backward(self):
        if not self.tail:
            print("List is empty")
            return
        current = self.tail
        returned = False
        for _ in range(self.count):
            pointer_info = f" -> {current.attachment}" if current.attachment else ""
            print(f"{current.value}{pointer_info}", end=" -> ")
            nxt = current.direct
            if nxt is None or nxt is self.tail:
                returned = nxt is self.tail
                break
            current = nxt
        print("(Back to tail)" if returned else "(end)")

    def iter_edges(self):
        for node in self._nodes:
            if node.direct is not None:
                yield (node, node.direct, "primary-direct")
            if node.auxiliary is not None:
                yield (node, node.auxiliary, "primary-auxiliary")
                if node.auxiliary.target is not None:
                    yield (node.auxiliary, node.auxiliary.target, "auxiliary-primary")
            if node.external is not None and node.external.direct is not None:
                yield (node.external, node.external.direct, "external-direct")
            if node.tree_expanded:
                yield from _tree_edges(node)

    def _find_by_value(self, node_value):
        for node in self._nodes:
            if node.value == node_value:
                return node
        return None

    def _detach(self, node):
        node.direct = None
        node.auxiliary = None

    def _relink(self):
        nodes = self._nodes
        count = len(nodes)
        for node in nodes:
            node.direct = None
            node.auxiliary = None
        if count == 2:
            nodes[0].auxiliary = AuxiliaryNode(nodes[1])
            nodes[1].direct = nodes[0]
        elif count >= 3:
            for index, node in enumerate(nodes):
                node.direct = nodes[(index - 1) % count]
                node.auxiliary = AuxiliaryNode(nodes[(index + 1) % count])
        self.head = nodes[0] if nodes else None
        self.tail = nodes[-1] if nodes else None


def _tree_edges(root):
    stack = [root]
    seen = set()
    while stack:
        node = stack.pop()
        identity = id(node)
        if identity in seen:
            return
        seen.add(identity)
        if node.left is not None:
            yield (node, node.left, "tree-child")
            stack.append(node.left)
        if node.right is not None:
            yield (node, node.right, "tree-child")
            stack.append(node.right)
        if node.leaf_target is not None:
            yield (node, node.leaf_target, "leaf-external")


class Nexum(DirectedCircularList):
    """Composite structure: primary cycle, auxiliary paths, external cycle, optional BSTs."""

    def __init__(self, values):
        super().__init__()
        if isinstance(values, (str, bytes)) or not isinstance(values, (list, tuple)):
            raise StructuralError(
                "expected a sequence of at least 3 primary values"
            )
        if len(values) < MIN_PRIMARY_NODES:
            raise StructuralError(
                f"at least {MIN_PRIMARY_NODES} primary nodes are required"
            )
        for value in values:
            node = PrimaryNode(value)
            node.external = ExternalNode(value, node)
            self._nodes.append(node)
        self.current = self._nodes[0]
        self._relink()

    @classmethod
    def of_size(cls, count, rng=None):
        _require_integer_count(count, MIN_PRIMARY_NODES)
        if count > MAX_DISPLAY_NODES:
            raise StructuralError(
                f"primary node count cannot exceed {MAX_DISPLAY_NODES}"
            )
        generator = rng if rng is not None else random.Random()
        values = [
            generator.randint(PRIMARY_VALUE_MIN, PRIMARY_VALUE_MAX)
            for _ in range(count)
        ]
        return cls(values)

    def add_node(self, value):
        if len(self._nodes) >= MAX_DISPLAY_NODES:
            raise StructuralError(
                f"primary node count cannot exceed {MAX_DISPLAY_NODES}"
            )
        node = PrimaryNode(value)
        node.external = ExternalNode(value, node)
        self._nodes.append(node)
        if self.current is None:
            self.current = node
        self._relink()
        return node

    def remove_node(self, node):
        if len(self._nodes) <= MIN_PRIMARY_NODES:
            raise StructuralError(
                f"at least {MIN_PRIMARY_NODES} primary nodes are required"
            )
        return super().remove_node(node)

    def remove_last(self):
        if self.tail is None:
            raise StructuralError("structure is empty")
        return self.remove_node(self.tail)

    def remove_head(self):
        if self.head is None:
            raise StructuralError("structure is empty")
        return self.remove_node(self.head)

    append = add_node
    remove = remove_node

    def _detach(self, node):
        super()._detach(node)
        if node.external is not None:
            node.external.direct = None

    def _relink(self):
        super()._relink()
        externals = [node.external for node in self._nodes]
        for external in externals:
            external.direct = None
        count = len(externals)
        if count >= 3:
            for index, external in enumerate(externals):
                external.direct = externals[(index - 1) % count]
        elif count == 2:
            externals[1].direct = externals[0]

    def validate(self):
        """Raise StructuralError if an NX structural invariant is violated."""
        if len(self._nodes) < MIN_PRIMARY_NODES:
            raise StructuralError("at least three primary nodes are required")
        if len(self._nodes) > MAX_DISPLAY_NODES:
            raise StructuralError("primary node count exceeds display range")

        count = len(self._nodes)
        for index, node in enumerate(self._nodes):
            if node is self._nodes[(index - 1) % count]:
                raise StructuralError("a primary node cannot have a self-loop")
            if node.direct is not self._nodes[(index - 1) % count]:
                raise StructuralError("the primary direct cycle is incorrect")
            if node.auxiliary is None or node.auxiliary.target is not self._nodes[(index + 1) % count]:
                raise StructuralError("a primary auxiliary path is incorrect")
            if node.external is None or node.external.primary is not node:
                raise StructuralError("primary external ownership is incorrect")

        externals = [node.external for node in self._nodes]
        for index, external in enumerate(externals):
            if external is externals[index]:
                pass
            if external.direct is not externals[(index - 1) % count]:
                raise StructuralError("the external direct cycle is incorrect")

        edges = list(self.iter_edges())
        for source, target, kind in edges:
            if source is target:
                raise StructuralError("a self-loop is forbidden")
            if any(a is target and b is source for a, b, unused in edges):
                raise StructuralError("a reciprocal edge is forbidden")

        for node in self._nodes:
            if node.tree_expanded:
                size = _tree_size(node)
                if size != node.value:
                    raise StructuralError("BST size differs from primary value")
                if not MIN_TREE_SIZE <= size <= MAX_TREE_SIZE:
                    raise StructuralError("BST size is outside the display range")
                values = [tree_node.value for tree_node in iter_tree_nodes(node)]
                if len(set(values)) != len(values):
                    raise StructuralError("BST values must be distinct")
                if node.value not in values:
                    raise StructuralError("BST root value is missing")
                _validate_bst(node, None, None)
                for leaf in (n for n in iter_tree_nodes(node) if n.left is None and n.right is None):
                    if leaf.leaf_target is not node.external:
                        raise StructuralError("every BST leaf must target its primary external node")

        traversed = self.traverse_bounded()
        if len(traversed) != self.vertex_count():
            raise StructuralError("bounded traversal visited an incorrect number of nodes")
        return True

    def vertex_count(self):
        total = 3 * self.count
        for node in self._nodes:
            if node.tree_expanded:
                total += _tree_size(node) - 1
        return total

    def edge_count_formula(self):
        """Edge count from the assessed size formulas."""
        total = 4 * self.count
        for node in self._nodes:
            if not node.tree_expanded:
                continue
            size = _tree_size(node)
            leaves = _leaf_count(node)
            total += (size - 1) + leaves
        return total

    def traverse_bounded(self):
        """Visit every structural object, stopping at the expected vertex count."""
        if not self._nodes:
            return []
        limit = self.vertex_count()
        visited = []
        seen = set()

        def visit(obj):
            if obj is None or id(obj) in seen:
                return
            if len(visited) >= limit:
                raise StructuralError("traversal exceeded the expected number of nodes")
            seen.add(id(obj))
            visited.append(obj)

        primary = self.head
        for _ in range(self.count):
            visit(primary)
            if primary.auxiliary is not None:
                visit(primary.auxiliary)
            if primary.external is not None:
                visit(primary.external)
            if primary.tree_expanded:
                for tree_node in iter_tree_nodes(primary):
                    if tree_node is not primary:
                        visit(tree_node)
            nxt = forward_primary(primary)
            if nxt is None or nxt is self.head:
                break
            primary = nxt
        if len(visited) != limit:
            raise StructuralError(
                f"traversal visited {len(visited)} nodes, expected {limit}"
            )
        return visited


def _tree_size(root):
    return sum(1 for _ in iter_tree_nodes(root))


def _leaf_count(root):
    return sum(
        1
        for node in iter_tree_nodes(root)
        if node.left is None and node.right is None
    )


def _validate_bst(root, lower, upper):
    if root is None:
        return
    if lower is not None and root.value <= lower:
        raise StructuralError("BST left-subtree ordering is violated")
    if upper is not None and root.value >= upper:
        raise StructuralError("BST right-subtree ordering is violated")
    _validate_bst(root.left, lower, root.value)
    _validate_bst(root.right, root.value, upper)


# Backward-compatible name; new code should use DirectedCircularList.
SimulatedDoublyLinkedList = DirectedCircularList
