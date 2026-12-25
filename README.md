# jigsaw-solver

A jigsaw puzzle solver - built entirely from scratch - reconstructs
the original row/column layout of a scrambled, randomly-rotated set
of puzzle pieces by backtracking search over which piece and
rotation could go in each grid cell, using each piece's 4 edge
codes as the only information available.

## Decisions worth knowing

- **Edges encode which pieces interlock**: a flat border edge is
  coded `0`. Every interior seam gets a unique positive number `n`
  - the piece on one side stores `n`, the other stores `-n`. Two
  edges fit together exactly when they're numeric opposites, a
  direct stand-in for a tab fitting a matching notch.
- **Backtracking, not direct lookup, finds the layout**: once
  pieces are shuffled and independently rotated, there's no way to
  know which piece goes where without trying combinations. `solve`
  fills the grid cell by cell, keeping only choices whose top and
  left edges match their neighbors (or a flat border at the edge of
  the grid), and backtracks the moment a placement fails later.
- **A piece's 4 edges rotate together, never independently**:
  rotating a physical piece just relabels which fixed edge is
  currently "up" - `_rotate` cycles the whole edge tuple, rather
  than letting the solver mix edges from different rotations of a
  piece that wouldn't physically exist.

## Usage

```python
from jigsaw_solver import generate_puzzle, solve

pieces = generate_puzzle(rows=4, cols=4, rng=random.Random(1))
solution = solve(pieces, rows=4, cols=4)
```

## Tests

`pytest` (6 tests, including an independent re-verification of
every seam in the solution) plus an end-to-end demo: a scrambled
4x4 (16-piece) jigsaw solved and timed, with the full solution
independently checked piece by piece.

- `test_every_internal_adjacent_edge_pair_matches` is the strongest
  available correctness check - it independently re-derives every
  piece's rotated edges from the solution and confirms each
  neighbor pair is a genuine complementary seam match, rather than
  trusting the solver's own internal bookkeeping.

## Known limitations

- Plain backtracking without constraint propagation (like edge-
  signature indexing) - fine for puzzles up to a few dozen pieces,
  but would need a smarter search strategy to scale to the
  thousands of pieces a real physical jigsaw might have.
- Assumes every piece's edge codes are known exactly (no noise or
  ambiguity), unlike a solver working from photographed piece
  images where edge matching itself would be uncertain.
