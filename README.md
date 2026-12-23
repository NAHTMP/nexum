# Nexum - Composite Directed Data Structure

Nexum is an academic Python/C++/Java data-structure demonstration that combines
a directed circular list, auxiliary navigation nodes, external nodes, and binary
search trees into one programmatically rendered composite.

## Original Academic Objective

The project demonstrates how distinct fundamental structures can form a single
composite graph while preserving directed edges, independent node identity,
bounded mutation, and deterministic traversal behavior.

## Constituent Structures

- Directed primary circular cycle
- One auxiliary node per neighboring primary pair
- Independent directed external cycle, with one external node per primary
- One binary search tree owned by each primary
- Leaf-to-external edges; ordinary BST child edges remain tree edges

## Directed-edge Constraint

For every edge `(u, v)` in `E`, `(v, u)` must not belong to `E`; self-loops are
also forbidden:

```text
for all (u, v) in E: (v, u) not in E and u != v
```

## Three-node Minimum

The primary structure requires at least three nodes. With one node, a cycle
would require a self-loop. With two nodes, direct reciprocal wrapping would
create `(u, v)` and `(v, u)`. Three nodes permit a directed primary cycle and
one auxiliary two-edge forward path per neighboring pair.

## Programmatic Visualization

The visualization uses Pygame primitives only. It contains no external image
assets and uses Pygame's default font, not external font assets.

## Controls

- Number input: choose from 3 to 14 primary nodes
- Start: open the visualization
- Click a primary: expand that primary's BST
- Up Arrow: append a primary
- Down Arrow: remove the tail primary
- Return to menu
- Minimize
- Close

## Installation

```bash
pip install -r requirements.txt
```

## Python Execution

```bash
python -B python/visualization.py
```

## C++ Compilation and Execution

C++ was inspected but not compiled in the development environment because no
`g++` toolchain was available.

Example commands when a C++ toolchain is available:

```bash
g++ -std=c++17 cpp/directed_circular_list.cpp -o directed_circular_list
./directed_circular_list
g++ -std=c++17 cpp/binary_search_tree.cpp -o binary_search_tree
./binary_search_tree
```

## Java Compilation and Execution

Java was inspected but not compiled in the development environment because no
`javac` toolchain was available.

Example commands when a JDK is available:

```bash
javac java/DirectedCircularList.java java/BinarySearchTree.java
java DirectedCircularList
java BinarySearchTree
```

## Testing

```bash
python -B -m unittest discover -s tests -v
```

## Complexity Summary

- Append: O(1)
- Forward navigation: O(1)
- Backward navigation: O(1)
- Linear traversal: O(n)
- Value find: O(n)
- BST average: O(log t)
- BST worst: O(t)
- Composite traversal: O(n + T)
- Validation: O(|V| + |E|)

## Known Limitations

- C++ and Java standalone examples were inspected, not compiled in this
  development environment.
- Visual verification is headless/dummy-SDL based; no interactive display was
  used for the final verification.

## Design Notes

Primary node radius and BST geometry are calculated relative to available
screen dimensions.

## License

MIT License. See [LICENSE](LICENSE).
