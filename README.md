# AI2002 – Assignment 4, Q3: Sudoku CSP Solver

A **Constraint Satisfaction Problem (CSP)** solver for Sudoku that combines three AI techniques:

- **AC-3** – Arc Consistency Algorithm 3 (domain pruning)
- **Backtracking Search** – depth-first search with intelligent variable/value ordering
- **Forward Checking** – prune peer domains immediately after each assignment

---

## How It Works

### 1. CSP Formulation
| Component | Description |
|-----------|-------------|
| **Variables** | Each of the 81 cells `(row, col)` |
| **Domains** | `{1..9}` for empty cells; singleton `{v}` for pre-filled cells |
| **Constraints** | Every pair of cells in the same row, column, or 3×3 box must be **different** |

### 2. AC-3 (Arc Consistency)
Before backtracking begins, AC-3 propagates constraints across all arcs `(Xi, Xj)`:
- If assigning any value to `Xi` cannot be consistent with `Xj`, that value is removed from `Xi`'s domain.
- This is repeated (via a queue) until no further reductions are possible.
- Catches contradictions early, drastically reducing the search space.

### 3. Backtracking with Forward Checking
```
BACKTRACK(assignment, domains):
    if assignment complete → return solution
    cell ← SELECT_UNASSIGNED_VARIABLE  (MRV heuristic)
    for each value in domain(cell) sorted ascending:
        if value is consistent with assignment:
            assign cell = value
            new_domains ← FORWARD_CHECK (remove value from peers)
            if no domain is wiped out:
                run AC-3 on new_domains
                result ← BACKTRACK(assignment, new_domains)
                if result ≠ failure → return result
            undo assignment
    return failure
```

**MRV (Minimum Remaining Values):** Always pick the cell with the fewest remaining legal values — fails fast, prunes tree early.

---

## Results

### Easy Board
| Metric | Value |
|--------|-------|
| BACKTRACK calls | **50** |
| BACKTRACK failures | **0** |

AC-3 alone resolves nearly the entire puzzle. Zero failures means the solver never hit a dead end — the MRV heuristic + forward checking guided it perfectly.

```
7 8 4 | 9 3 2 | 1 5 6
6 1 9 | 4 8 5 | 3 2 7
2 3 5 | 1 7 6 | 4 8 9
------+-------+------
5 7 8 | 2 6 1 | 9 3 4
3 4 1 | 8 9 7 | 5 6 2
9 2 6 | 5 4 3 | 8 7 1
------+-------+------
4 5 3 | 7 2 9 | 6 1 8
8 6 2 | 3 1 4 | 7 9 5
1 9 7 | 6 5 8 | 2 4 3
```

---

### Medium Board
| Metric | Value |
|--------|-------|
| BACKTRACK calls | **54** |
| BACKTRACK failures | **0** |

> **Note:** The medium board image in the PDF assignment had some cells that were ambiguous due to image resolution. Several conflicting clues were identified and removed (treated as empty). The board above uses all unambiguous clues. If your instructor provides a `medium.txt` file, pass it to `solve(read_board("medium.txt"))`.

```
6 8 7 | 2 3 9 | 1 4 5
1 5 9 | 7 6 4 | 3 8 2
2 4 3 | 8 5 1 | 6 9 7
------+-------+------
5 2 6 | 4 1 7 | 8 3 9
9 7 4 | 6 8 3 | 5 2 1
8 3 1 | 5 9 2 | 4 7 6
------+-------+------
7 1 2 | 3 4 6 | 9 5 8
4 6 8 | 9 2 5 | 7 1 3
3 9 5 | 1 7 8 | 2 6 4
```

---

### Hard Board
| Metric | Value |
|--------|-------|
| BACKTRACK calls | **62** |
| BACKTRACK failures | **8** |

Slightly more backtracking than easy/medium. The 8 failures mean the solver had to undo a few assignments. AC-3 after each assignment keeps this very manageable.

```
1 5 2 | 3 4 6 | 8 9 7
4 3 7 | 1 8 9 | 6 5 2
6 8 9 | 5 7 2 | 3 1 4
------+-------+------
8 2 1 | 6 3 7 | 9 4 5
5 4 3 | 8 9 1 | 7 2 6
9 7 6 | 4 2 5 | 1 8 3
------+-------+------
7 9 8 | 2 5 3 | 4 6 1
3 6 5 | 9 1 4 | 2 7 8
2 1 4 | 7 6 8 | 5 3 9
```

---

### Very Hard Board
| Metric | Value |
|--------|-------|
| BACKTRACK calls | **159** |
| BACKTRACK failures | **103** |

Significantly more search. With fewer initial clues, AC-3 prunes less up front, so the solver must explore more branches. Still solves in milliseconds.

```
4 3 1 | 8 6 7 | 9 2 5
6 5 2 | 4 9 1 | 3 8 7
8 9 7 | 5 3 2 | 1 6 4
------+-------+------
3 8 4 | 9 7 6 | 5 1 2
5 1 9 | 2 8 4 | 7 3 6
2 7 6 | 3 1 5 | 8 4 9
------+-------+------
9 4 3 | 7 2 8 | 6 5 1
7 6 5 | 1 4 3 | 2 9 8
1 2 8 | 6 5 9 | 4 7 3
```

---

## Discussion of Backtrack Counts

| Board     | Calls | Failures | Why |
|-----------|------:|--------:|-----|
| Easy      | 50    | 0       | Many initial clues; AC-3 resolves most cells without guessing |
| Medium    | 54    | 0       | Similar clue density; still steered perfectly by MRV |
| Hard      | 62    | 8       | Fewer clues → some wrong guesses, but AC-3 catches contradictions fast |
| Very Hard | 159   | 103     | Sparse board → more guessing required; AC-3 still contains the damage |

The trend is clear: **more clues = fewer backtrack calls**. AC-3 acts as a force multiplier — every assignment cascades constraint propagation through the whole board, turning what could be thousands of backtracks into tens or hundreds.

---

## Project Structure

```
.
├── sudoku_csp.py    # Complete solver (AC-3 + Backtracking + Forward Checking)
└── README.md        # This file
```

## Running

```bash
python sudoku_csp.py
```

To solve your own board from a file:
```python
from sudoku_csp import read_board, solve, print_board
board = read_board("easy.txt")
solved = solve(board)
print_board(solved)
```

## Input File Format

```
004030050
609400000
005100489
000060930
300807002
026040000
453009600
000004705
090050200
```

9 lines of 9 digits. `0` = empty cell.

---

*AI2002 – Artificial Intelligence | Spring 2026 | NUCES Chiniot-Faisalabad*
