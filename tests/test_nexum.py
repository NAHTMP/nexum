import random
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PYTHON_DIR = ROOT / "python"
sys.path.insert(0, str(PYTHON_DIR))

from nexum import (  # noqa: E402
    MIN_PRIMARY_NODES,
    MAX_DISPLAY_NODES,
    Nexum,
    StructuralError,
    parse_primary_count,
)


class NexumInvariantTests(unittest.TestCase):
    def make_nexum(self, count):
        return Nexum.of_size(count, random.Random(2026))

    def test_initial_sizes(self):
        for count in (3, 4, 5, 9, 14):
            with self.subTest(count=count):
                structure = self.make_nexum(count)
                self.assertEqual(structure.count, count)
                self.assertTrue(structure.validate())

    def test_invalid_primary_counts(self):
        for count in (-1, 0, 1, 2):
            with self.subTest(count=count):
                with self.assertRaises(StructuralError):
                    Nexum.of_size(count)
        for count in (True, 3.0, "3", None):
            with self.subTest(count=count):
                with self.assertRaises(StructuralError):
                    Nexum.of_size(count)

    def test_invalid_menu_values(self):
        for text in ("-1", "0", "1", "2", "15", "3.0", "", None, True):
            with self.subTest(text=text):
                with self.assertRaises(StructuralError):
                    parse_primary_count(text)

    def test_duplicate_primary_values_keep_identity(self):
        structure = Nexum([3, 3, 4, 5])
        first, second, third, fourth = structure.primaries
        self.assertIsNot(first, second)
        structure.remove_node(first)
        self.assertEqual(structure.count, 3)
        self.assertIn(second, structure.primaries)
        self.assertIn(third, structure.primaries)

    def test_remove_head_tail_and_minimum_boundary(self):
        structure = Nexum.of_size(5, random.Random(1))
        head = structure.head
        structure.remove_head()
        self.assertIs(structure.current, structure.head)
        self.assertIsNot(structure.head, head)

        tail = structure.tail
        structure.remove_tail() if hasattr(structure, "remove_tail") else structure.remove_last()
        self.assertIsNot(structure.current, tail)

        while structure.count > MIN_PRIMARY_NODES:
            structure.remove_node(structure.tail)
        with self.assertRaises(StructuralError):
            structure.remove_head()
        self.assertTrue(structure.validate())

    def test_cursor_valid_after_removal(self):
        structure = Nexum.of_size(4, random.Random(7))
        removed = structure.head
        structure.current = removed
        structure.remove_node(removed)
        self.assertIn(structure.current, structure.primaries)
        tail_structure = Nexum.of_size(5, random.Random(7))
        tail_structure.current = tail_structure.tail
        tail = tail_structure.current
        tail_structure.remove_node(tail)
        self.assertIn(tail_structure.current, tail_structure.primaries)

    def test_traversal_terminates_in_primary_cycle(self):
        structure = self.make_nexum(14)
        node = structure.head
        visited = []
        for _ in range(structure.count):
            visited.append(node)
            auxiliary = node.auxiliary
            self.assertIs(auxiliary.target, structure.primaries[(structure.primaries.index(node) + 1) % structure.count])
            node = auxiliary.target
        self.assertIs(node, structure.head)
        self.assertEqual(len(visited), 14)
        bounded = structure.traverse_bounded()
        self.assertEqual(len(bounded), structure.vertex_count())

    def test_seeded_generation_is_reproducible(self):
        first = Nexum.of_size(9, random.Random(123))
        second = Nexum.of_size(9, random.Random(123))
        self.assertEqual([node.value for node in first.primaries],
                         [node.value for node in second.primaries])

    def test_bst_leaves_target_external_nodes_and_bst_is_ordered(self):
        structure = self.make_nexum(3)
        for primary in structure.primaries:
            primary.generate_tree(random.Random(primary.value))
            stack = [primary]
            seen = set()
            while stack:
                node = stack.pop()
                self.assertNotIn(id(node), seen)
                seen.add(id(node))
                if node.left is None and node.right is None:
                    self.assertIs(node.leaf_target, primary.external)
                if node.left:
                    self.assertLess(node.left.value, node.value)
                    stack.append(node.left)
                if node.right:
                    self.assertGreater(node.right.value, node.value)
                    stack.append(node.right)
        self.assertTrue(structure.validate())


if __name__ == "__main__":
    unittest.main()
