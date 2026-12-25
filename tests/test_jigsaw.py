import random

from jigsaw_solver import generate_puzzle, solve
from jigsaw_solver.jigsaw import _edges_match, _rotate


class TestGeneratePuzzle:
    def test_produces_the_right_number_of_pieces(self):
        rng = random.Random(1)
        pieces = generate_puzzle(2, 2, rng)
        assert len(pieces) == 4


class TestSolve:
    def test_solves_a_2x2_puzzle_using_every_piece_exactly_once(self):
        rng = random.Random(1)
        pieces = generate_puzzle(2, 2, rng)
        solution = solve(pieces, 2, 2)
        assert solution is not None
        used = sorted(solution[r][c][0] for r in range(2) for c in range(2))
        assert used == [0, 1, 2, 3]

    def test_the_solution_has_flat_border_edges_on_the_outside(self):
        rng = random.Random(1)
        pieces = generate_puzzle(2, 2, rng)
        solution = solve(pieces, 2, 2)
        for r in range(2):
            for c in range(2):
                idx, rot = solution[r][c]
                top, right, bottom, left = _rotate(pieces[idx], rot)
                if r == 0:
                    assert top == 0
                if r == 1:
                    assert bottom == 0
                if c == 0:
                    assert left == 0
                if c == 1:
                    assert right == 0

    def test_every_internal_adjacent_edge_pair_matches(self):
        """The strongest available correctness check: independently
        re-derives every piece's rotated edges from the solution
        and confirms each horizontal and vertical neighbor pair is
        a genuine complementary seam match, not just trusting the
        solver's own internal bookkeeping."""
        rng = random.Random(1)
        pieces = generate_puzzle(2, 2, rng)
        solution = solve(pieces, 2, 2)
        for r in range(2):
            for c in range(2):
                idx, rot = solution[r][c]
                top, right, bottom, left = _rotate(pieces[idx], rot)
                if c + 1 < 2:
                    idx2, rot2 = solution[r][c + 1]
                    _, _, _, left2 = _rotate(pieces[idx2], rot2)
                    assert _edges_match(right, left2)
                if r + 1 < 2:
                    idx3, rot3 = solution[r + 1][c]
                    top3, _, _, _ = _rotate(pieces[idx3], rot3)
                    assert _edges_match(bottom, top3)

    def test_a_3x3_puzzle_is_solvable(self):
        rng = random.Random(5)
        pieces = generate_puzzle(3, 3, rng)
        assert solve(pieces, 3, 3) is not None

    def test_pieces_with_no_flat_edges_are_correctly_unsolvable(self):
        bad_pieces = [(5, 5, 5, 5)] * 4
        assert solve(bad_pieces, 2, 2) is None
