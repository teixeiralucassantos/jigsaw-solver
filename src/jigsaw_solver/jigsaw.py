"""A jigsaw puzzle solver - built from scratch - reconstructs the
original row/column layout of a scrambled, randomly-rotated set of
puzzle pieces by backtracking search over which piece and rotation
could go in each grid cell, using each piece's 4 edge codes as the
only information available.

## How edges encode which pieces interlock

Every piece has 4 edges (top, right, bottom, left). A flat edge on
the outer border of the puzzle is coded `0`. Every interior seam
between two neighboring pieces gets its own unique positive number
`n`: the piece on one side stores `n` on the edge facing that seam,
and the piece on the other side stores `-n` on its matching edge.
Two edges fit together exactly when they're numeric opposites of
each other (`n` and `-n`) - this is what `_edges_match` checks, and
it's a direct stand-in for a real tab on one piece physically
fitting a matching notch on its neighbor.

## Why backtracking, not direct lookup, finds the layout

Once pieces are shuffled and each is independently rotated to one
of 4 orientations, there's no direct way to know which piece goes
where without trying combinations - `solve` fills the grid cell by
cell in reading order, and for each empty cell tries every
unused piece in every rotation, keeping only the choices whose top
edge matches the cell above (or is a flat border on row 0) and
whose left edge matches the cell to its left (or is a flat border
on column 0). The moment a placement fails later on, it backtracks
and tries the next option - standard constraint-satisfaction search.

## Why a piece's edges rotate together, not independently

Rotating a physical puzzle piece 90 degrees doesn't change which
edge touches which neighbor - it just relabels which of its 4 fixed
edges is currently "up." `_rotate` reflects that by cycling the
4-element edge tuple as a whole, rather than letting the solver mix
and match edges from different rotations of the same piece, which
would describe a piece shape that doesn't physically exist.
"""

from __future__ import annotations

__all__ = ["generate_puzzle", "solve"]


def _rotate(edges, times):
    """Rotates a (top, right, bottom, left) edge tuple clockwise
    `times` quarter turns."""
    top, right, bottom, left = edges
    for _ in range(times % 4):
        top, right, bottom, left = left, top, right, bottom
    return (top, right, bottom, left)


def generate_puzzle(rows, cols, rng):
    """Builds a `rows`x`cols` jigsaw with unique seam codes, then
    returns a shuffled, randomly-rotated list of pieces (each a
    `(top, right, bottom, left)` edge tuple) ready to be solved."""
    original = [[None] * cols for _ in range(rows)]
    for r in range(rows):
        for c in range(cols):
            original[r][c] = [0, 0, 0, 0]  # top, right, bottom, left

    seam_id = 1
    for r in range(rows):
        for c in range(cols):
            if c + 1 < cols:
                original[r][c][1] = seam_id
                original[r][c + 1][3] = -seam_id
                seam_id += 1
            if r + 1 < rows:
                original[r][c][2] = seam_id
                original[r + 1][c][0] = -seam_id
                seam_id += 1

    pieces = [tuple(original[r][c]) for r in range(rows) for c in range(cols)]
    scrambled = [_rotate(piece, rng.randrange(4)) for piece in pieces]
    rng.shuffle(scrambled)
    return scrambled


def _edges_match(a, b):
    return a == -b


def solve(pieces, rows, cols):
    """Returns a `rows`x`cols` grid of `(piece_index, rotation)`
    reconstructing the original layout, or `None` if no consistent
    arrangement exists."""
    n = rows * cols
    if len(pieces) != n:
        return None

    grid = [[None] * cols for _ in range(rows)]
    used = [False] * len(pieces)

    def backtrack(cell_index):
        if cell_index == n:
            return True
        row, col = divmod(cell_index, cols)

        for piece_index, piece in enumerate(pieces):
            if used[piece_index]:
                continue
            for rotation in range(4):
                top, right, bottom, left = _rotate(piece, rotation)

                if row == 0 and top != 0:
                    continue
                if row > 0:
                    above_top, above_right, above_bottom, above_left = _rotate(
                        pieces[grid[row - 1][col][0]], grid[row - 1][col][1]
                    )
                    if not _edges_match(top, above_bottom):
                        continue
                if col == 0 and left != 0:
                    continue
                if col > 0:
                    left_top, left_right, left_bottom, left_left = _rotate(
                        pieces[grid[row][col - 1][0]], grid[row][col - 1][1]
                    )
                    if not _edges_match(left, left_right):
                        continue
                if row == rows - 1 and bottom != 0:
                    continue
                if col == cols - 1 and right != 0:
                    continue

                grid[row][col] = (piece_index, rotation)
                used[piece_index] = True
                if backtrack(cell_index + 1):
                    return True
                used[piece_index] = False
                grid[row][col] = None

        return False

    if backtrack(0):
        return grid
    return None
