# Task 2: Domino Tiling

The program determines whether an `n × n` board with two missing cells can be
covered by dominoes. Each domino covers exactly two adjacent cells in the same
row or column. When a tiling exists, the solver returns one arrangement and the
demo prints it as a board.

The solver uses backtracking. It visits cells in row-major order, finds the
first uncovered cell, and tries to pair it with the cell to its right. If that
does not lead to a complete tiling, it tries the cell below. A choice that
leaves the board impossible to complete is undone, and the search tries the
next option.

## Files

| File          | Contents                                                                                                                                                                    |
| ------------- | --------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `Solution.py` | Contains `tileDominoes()`, which searches for a tiling, `format_board()`, which renders a found tiling, and five example cases that run when the file is executed directly. |

## Requirements

Python 3.9 or newer. No external packages are required.

The solver accepts board sizes from 2 through 8, inclusive. Cell coordinates
are zero-based `(row, column)` pairs, so the top-left cell is `(0, 0)`.

## How to run

Run this command from the folder containing `Solution.py`:

```text
python Solution.py
```

The examples cover the smallest supported board, successful even-sized
boards, an odd-sized board with an odd number of remaining cells, the maximum
supported board, and a case that cannot be tiled because the missing cells
have the same checkerboard color.

## Function

```python
tileDominoes(n, missing1, missing2)
```

The function returns `(possible, dominoes)`:

- `possible` is `True` if all non-missing cells can be covered, and `False`
  otherwise.
- `dominoes` is a list of dominoes. Each domino is represented by two
  `(row, column)` coordinates, for example
  `((0, 0), (0, 1))`.
- If the board cannot be tiled or the values fail the solver's checks, the
  function returns `(False, [])`.

The solver returns `(False, [])` when `n` is outside the supported range, a
missing-cell coordinate is outside the board, or both missing coordinates
refer to the same cell.

## What the output shows

Each case prints the board size, both missing-cell coordinates, whether a
tiling was found, and the number of dominoes in the result. A successful case
also prints the arrangement:

- `X` marks a missing cell.
- `<` and `>` mark the left and right halves of a horizontal domino.
- `^` and `v` mark the top and bottom halves of a vertical domino.

For example, the first case removes the two cells in the top row of a 2 × 2
board. The remaining bottom row is covered by one horizontal domino:

```text
n=2, missing1=(0, 0), missing2=(0, 1) -> possible=True, count=1
X X
< >
--------------------------------
```

The search returns the first complete tiling it finds; it does not enumerate
all possible tilings. A failed search returns no partial arrangement.

## Complexity

Let `k = ⌊(n² - 2) / 2⌋` be the maximum number of dominoes placed along a search path:

- **Time Complexity:** `O(n² · 2ᵏ)` (or `O(n² · 2^(n²/2))` in terms of board area). Each placement branches into at most two choices (horizontal or vertical) up to depth `k`, and each recursive call can scan up to `n²` cells to locate the next uncovered square. The supported maximum board size of `8 × 8` (`k = 31`) bounds the search.
- **Space Complexity:** `O(n²)`. The `occupied` array, the `dominoes` placement list, and the recursion call stack each use at most `O(n²)` auxiliary space.
