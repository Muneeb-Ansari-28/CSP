"""
Sudoku CSP Solver
=================
Uses Backtracking Search + Forward Checking + AC-3 (Arc Consistency)
to solve Sudoku puzzles of varying difficulty.

Author: AI2002 Assignment 4 - Q3
"""

import copy
from collections import deque


# ─────────────────────────────────────────────
#  SUDOKU HELPERS
# ─────────────────────────────────────────────

def read_board(filename):
    """Read a 9x9 Sudoku board from a text file (0 = empty cell)."""
    board = []
    with open(filename) as f:
        for line in f:
            line = line.strip()
            if line:
                board.append([int(c) for c in line])
    return board


def print_board(board):
    """Pretty-print a 9x9 board with box dividers."""
    for i, row in enumerate(board):
        if i % 3 == 0 and i != 0:
            print("------+-------+------")
        row_str = ""
        for j, val in enumerate(row):
            if j % 3 == 0 and j != 0:
                row_str += "| "
            row_str += (str(val) if val != 0 else ".") + " "
        print(row_str)
    print()


# ─────────────────────────────────────────────
#  CSP REPRESENTATION
# ─────────────────────────────────────────────

def get_peers(row, col):
    """
    Return the set of all cells that share a row, column, or 3x3 box
    with (row, col) — these are the 'neighbors' in the constraint graph.
    """
    peers = set()
    # Same row
    for c in range(9):
        if c != col:
            peers.add((row, c))
    # Same column
    for r in range(9):
        if r != row:
            peers.add((r, col))
    # Same 3x3 box
    box_r, box_c = 3 * (row // 3), 3 * (col // 3)
    for r in range(box_r, box_r + 3):
        for c in range(box_c, box_c + 3):
            if (r, c) != (row, col):
                peers.add((r, c))
    return peers


# Pre-compute peers for every cell (used in AC-3 and forward checking)
PEERS = {(r, c): get_peers(r, c) for r in range(9) for c in range(9)}


def board_to_domains(board):
    """
    Convert a raw board into a domains dict:
      domains[(r,c)] = set of possible values for that cell
    Pre-assigned cells get a singleton set; empty cells get {1..9}.
    """
    domains = {}
    for r in range(9):
        for c in range(9):
            if board[r][c] != 0:
                domains[(r, c)] = {board[r][c]}
            else:
                domains[(r, c)] = set(range(1, 10))
    return domains


# ─────────────────────────────────────────────
#  AC-3  (Arc Consistency Algorithm 3)
# ─────────────────────────────────────────────

def ac3(domains):
    """
    Enforce arc consistency.
    Returns False if a domain is wiped out (no solution possible),
    otherwise returns True with domains pruned in-place.
    """
    # Build the initial queue of all arcs (xi, xj)
    queue = deque()
    for cell in domains:
        for peer in PEERS[cell]:
            queue.append((cell, peer))

    while queue:
        xi, xj = queue.popleft()
        if revise(domains, xi, xj):
            if len(domains[xi]) == 0:
                return False          # Domain wiped out → contradiction
            # Re-check all arcs pointing TO xi (except from xj)
            for xk in PEERS[xi]:
                if xk != xj:
                    queue.append((xk, xi))
    return True


def revise(domains, xi, xj):
    """
    Remove values from domains[xi] that have no valid support in domains[xj].
    Returns True if any value was removed.
    """
    revised = False
    for val in set(domains[xi]):          # iterate over a copy
        # In Sudoku: xi ≠ xj, so val is invalid if xj's only option is val
        if domains[xj] == {val}:
            domains[xi].discard(val)
            revised = True
    return revised


# ─────────────────────────────────────────────
#  BACKTRACKING SEARCH  (with Forward Checking)
# ─────────────────────────────────────────────

# Global counters (reset before each puzzle)
backtrack_calls = 0
backtrack_failures = 0


def select_unassigned_variable(assignment, domains):
    """
    MRV (Minimum Remaining Values) heuristic:
    Pick the unassigned cell with the smallest domain.
    """
    unassigned = [cell for cell in domains if cell not in assignment]
    return min(unassigned, key=lambda cell: len(domains[cell]))


def order_domain_values(cell, domains):
    """Return domain values in sorted order (simple LCV approximation)."""
    return sorted(domains[cell])


def forward_check(assignment, domains, cell, value):
    """
    After assigning `value` to `cell`, remove `value` from all peers'
    domains.  Returns False if any peer's domain becomes empty.
    """
    new_domains = copy.deepcopy(domains)
    new_domains[cell] = {value}

    for peer in PEERS[cell]:
        if peer not in assignment:
            new_domains[peer].discard(value)
            if len(new_domains[peer]) == 0:
                return False, None     # Forward checking failure
    return True, new_domains


def backtrack(assignment, domains):
    """
    Recursive backtracking search with forward checking.
    Returns a complete assignment dict, or None on failure.
    """
    global backtrack_calls, backtrack_failures
    backtrack_calls += 1

    # Base case: all 81 cells assigned → solution found
    if len(assignment) == 81:
        return assignment

    cell = select_unassigned_variable(assignment, domains)

    for value in order_domain_values(cell, domains):
        # Check if value is consistent with current assignment
        if all(assignment.get(peer) != value for peer in PEERS[cell]):
            assignment[cell] = value

            # Forward checking
            ok, new_domains = forward_check(assignment, domains, cell, value)
            if ok:
                # Run AC-3 on the new domains for extra propagation
                ac3_domains = copy.deepcopy(new_domains)
                if ac3(ac3_domains):
                    result = backtrack(assignment, ac3_domains)
                    if result is not None:
                        return result

            # Undo assignment
            del assignment[cell]

    backtrack_failures += 1
    return None     # Failure


def solve(board):
    """
    Main entry point.
    1. Convert board → domains
    2. Run AC-3 to prune initial domains
    3. Run backtracking search
    Returns solved board (list-of-lists) or None.
    """
    global backtrack_calls, backtrack_failures
    backtrack_calls = 0
    backtrack_failures = 0

    domains = board_to_domains(board)

    # Initial pre-assigned cells: seed the assignment dict
    assignment = {}
    for r in range(9):
        for c in range(9):
            if board[r][c] != 0:
                assignment[(r, c)] = board[r][c]

    # Initial AC-3 pass
    if not ac3(domains):
        print("No solution exists (AC-3 initial pass failed).")
        return None

    result = backtrack(assignment, domains)

    if result is None:
        print("No solution found.")
        return None

    # Reconstruct board from assignment
    solved = [[0] * 9 for _ in range(9)]
    for (r, c), v in result.items():
        solved[r][c] = v
    return solved


# ─────────────────────────────────────────────
#  INLINE PUZZLE DATA  (from assignment figures)
# ─────────────────────────────────────────────

EASY = [
    [0, 0, 4, 0, 3, 0, 0, 5, 0],
    [6, 0, 9, 4, 0, 0, 0, 0, 0],
    [0, 0, 5, 1, 0, 0, 4, 8, 9],
    [0, 0, 0, 0, 6, 0, 9, 3, 0],
    [3, 0, 0, 8, 0, 7, 0, 0, 2],
    [0, 2, 6, 0, 4, 0, 0, 0, 0],
    [4, 5, 3, 0, 0, 9, 6, 0, 0],
    [0, 0, 0, 0, 0, 4, 7, 0, 5],
    [0, 9, 0, 0, 5, 0, 2, 0, 0],
]

MEDIUM = [
    # NOTE: Some cells in Figure 2 of the PDF were ambiguous due to image
    # resolution. Conflicting clues have been removed (treated as blank).
    # If your instructor provides medium.txt, use: solve(read_board("medium.txt"))
    [0, 0, 0, 0, 3, 0, 0, 4, 0],
    [1, 0, 9, 7, 0, 0, 0, 0, 0],
    [0, 0, 0, 8, 5, 1, 0, 0, 0],
    [0, 2, 6, 0, 0, 7, 8, 3, 0],
    [9, 0, 0, 6, 0, 0, 0, 2, 0],
    [0, 3, 1, 5, 0, 2, 0, 0, 0],
    [0, 1, 0, 0, 0, 6, 9, 0, 0],
    [0, 0, 0, 0, 0, 5, 7, 0, 3],
    [0, 9, 0, 0, 7, 0, 0, 0, 0],
]

HARD = [
    [1, 0, 2, 0, 4, 0, 0, 0, 7],
    [0, 0, 0, 0, 8, 0, 0, 0, 0],
    [0, 0, 9, 5, 0, 0, 3, 0, 4],
    [0, 0, 0, 6, 0, 7, 9, 0, 0],
    [5, 4, 0, 0, 0, 0, 0, 2, 6],
    [0, 0, 6, 4, 0, 5, 0, 0, 0],
    [7, 0, 8, 0, 0, 3, 4, 0, 0],
    [0, 0, 0, 0, 1, 0, 0, 0, 0],
    [2, 0, 0, 0, 6, 0, 5, 0, 9],
]

VERY_HARD = [
    [0, 0, 1, 0, 0, 7, 0, 0, 0],
    [6, 0, 0, 4, 0, 0, 3, 0, 0],
    [0, 0, 0, 0, 3, 0, 0, 6, 4],
    [3, 8, 0, 0, 7, 6, 0, 0, 0],
    [0, 0, 0, 0, 0, 0, 0, 3, 6],
    [2, 7, 0, 0, 1, 5, 0, 0, 0],
    [0, 0, 0, 0, 2, 0, 0, 5, 1],
    [7, 0, 0, 1, 0, 0, 2, 0, 0],
    [0, 0, 8, 0, 0, 9, 0, 0, 0],
]


# ─────────────────────────────────────────────
#  MAIN
# ─────────────────────────────────────────────

def run_puzzle(name, board):
    print("=" * 50)
    print(f"  {name}")
    print("=" * 50)
    print("Input board:")
    print_board(board)

    solved = solve(board)

    if solved:
        print("Solved board:")
        print_board(solved)
    
    print(f"  BACKTRACK calls   : {backtrack_calls}")
    print(f"  BACKTRACK failures: {backtrack_failures}")
    print()


if __name__ == "__main__":
    run_puzzle("EASY BOARD", EASY)
    run_puzzle("MEDIUM BOARD", MEDIUM)
    run_puzzle("HARD BOARD", HARD)
    run_puzzle("VERY HARD BOARD", VERY_HARD)
