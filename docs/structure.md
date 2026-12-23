# Nexum Formal Structure

## Graph Definition

Nexum is the directed graph `G = (V, E)` composed of:

- `n >= 3` primary nodes `P = {p0, ..., p(n-1)}`
- `n` auxiliary nodes `A = {a0, ..., a(n-1)}`
- `n` external nodes `X = {x0, ..., x(n-1)}`
- one BST `T_i` owned by each primary `p_i`

Therefore:

```text
V = P union A union X union union(T_i)
```

Primary directed edges use:

```text
p_i -> a_i -> p_(i+1) mod n
p_(i+1) mod n -> p_i
```

External edges use:

```text
x_i -> x_(i-1) mod n
```

BST child edges are ordinary directed parent-to-child edges. Every BST leaf
`l` has exactly the leaf-to-external edge `l -> x_i`, where `x_i` belongs to
the primary owning that BST.

## Directed-edge Constraint

For all `(u, v)` in `E`:

```text
(v, u) not in E
u != v
```

Thus no reciprocal pair and no self-loop are permitted.

## Three-node Minimum Proof

A cycle containing one node would require `p -> p`, a self-loop. A two-node
cycle with direct wrapping would contain both `(p0, p1)` and `(p1, p0)`, a
reciprocal pair. With at least three nodes, direct predecessor edges and
auxiliary forward paths can coexist without reciprocity.

## Recommended Topology

```text
Primary cycle:
  p0 -> a0 -> p1 -> a1 -> p2 -> a2 -> p0
  p1 -> p0
  p2 -> p1
  p0 -> p2

External cycle:
  x0 -> x2 -> x1 -> x0

BST attachment:
  p_i -> owns(T_i)
  every leaf of T_i -> x_i
```

## Vertex and Edge Formulas

Let `t_i` be the number of nodes in BST `T_i`, and let `L` be the total number
of BST leaves.

```text
|V| = 3n + sum(t_i - 1)
|E| = 4n + sum(t_i - 1) + L
```

The primary cycle contributes one direct edge and two auxiliary edges for every
neighbor; the external cycle contributes `n` edges. Including the primary,
external, and auxiliary representation gives `4n` baseline edges before BST
children and leaves.

## Invariant Table

| ID | Required property |
|---|---|
| I-01 | At least three primary nodes |
| I-02 | Exactly one directed primary cycle |
| I-03 | Exactly one auxiliary node per neighboring pair |
| I-04 | Each auxiliary provides a two-edge opposite navigation path |
| I-05 | No reciprocal edges anywhere |
| I-06 | No self-loops |
| I-07 | Every reference targets a live node in the correct structure |
| I-08 | Primary identity is independent of displayed value |
| I-09 | Exactly one external node per primary |
| I-10 | Exactly one directed external cycle |
| I-11 | BST ordering and child constraints hold |
| I-12 | Every BST leaf targets the owner's external node |
| I-13 | Traversals terminate in expected steps |
| I-14 | Mutations preserve all invariants |
| I-15 | Rendering cannot mutate structural relationships |

## Complexity

| Operation | Time | Space |
|---|---|---|
| Append primary | O(1) | O(1) |
| Forward primary move | O(1) | O(1) |
| Backward primary move | O(1) | O(1) |
| Circular traversal | O(n) | O(1) |
| Find primary | O(n) | O(1) |
| BST insertion/search, average | O(log t) | O(log t) call stack |
| BST insertion/search, worst | O(t) | O(t) call stack |
| Composite traversal | O(n + T) | O(n + T) visited set |
| Validation | O(\|V\| + \|E\|) | O(\|V\|) |
