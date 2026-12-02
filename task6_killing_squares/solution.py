# -- Task 6: Killing Squares
# Required technique: Dynamic Programming
#
# Assumptions:
#   - Board size n is a positive integer (n >= 1).
#   - Toothpicks are indexed on a (2n + 1) x (2n + 1) parity grid using (row, col):
#       * Valid grid indices satisfy 0 <= row <= 2*n and 0 <= col <= 2*n.
#       * Horizontal toothpicks: (even, odd) -> row % 2 == 0 and col % 2 == 1.
#       * Vertical toothpicks  : (odd, even) -> row % 2 == 1 and col % 2 == 0.
#       * Corners (+) sit at (even, even) and unit-square centers at (odd, odd);
#         neither is a toothpick.
#   - Total toothpicks on an n x n board: 2 * n * (n + 1).
#   - Total squares of all sizes 1..n   : n * (n + 1) * (2 * n + 1) // 6.


def validateBoardSize(n: int) -> None:
    """Validate that board size n is a positive integer (rejecting bools/floats)."""
    if type(n) is not int:
        raise TypeError("Board size n must be an integer")
    if n < 1:
        raise ValueError("Board size n must be at least 1")


def isValidToothpick(n: int, row: int, col: int) -> bool:
    """Return True if (row, col) is a valid toothpick coordinate on the n x n board."""
    validateBoardSize(n)
    if type(row) is not int or type(col) is not int:
        return False
    return 0 <= row <= 2 * n and 0 <= col <= 2 * n and (row + col) % 2 == 1


def getAllToothpicks(n: int) -> list:
    """
    Return all 2*n*(n + 1) toothpick coordinates in reading order
    (top-to-bottom across parity-grid rows, left-to-right within each row).
    """
    validateBoardSize(n)
    toothpicks = []
    for row in range(2 * n + 1):
        # Even rows hold horizontal toothpicks at odd columns (1, 3, ..., 2n - 1).
        # Odd rows hold vertical toothpicks at even columns (0, 2, ..., 2n).
        start_col = 1 if row % 2 == 0 else 0
        for col in range(start_col, 2 * n + 1, 2):
            toothpicks.append((row, col))
    return toothpicks


def countTotalSquares(n: int) -> int:
    """Return the total number of axis-aligned squares of all sizes 1..n."""
    validateBoardSize(n)
    return n * (n + 1) * (2 * n + 1) // 6


def getSquareBoundary(top_row: int, left_col: int, size: int) -> frozenset:
    """
    Return the frozenset of all 4 * size perimeter toothpick coordinates
    for the size x size square with top-left unit cell (top_row, left_col).
    """
    r_top = 2 * top_row
    r_bottom = 2 * (top_row + size)
    c_left = 2 * left_col
    c_right = 2 * (left_col + size)

    edges = set()
    for col in range(c_left + 1, c_right, 2):
        edges.add((r_top, col))
        edges.add((r_bottom, col))
    for row in range(r_top + 1, r_bottom, 2):
        edges.add((row, c_left))
        edges.add((row, c_right))
    return frozenset(edges)


def enumerateAllSquares(n: int) -> list:
    """
    Return a list of (size, top_row, left_col, boundary_frozenset)
    for every square of size 1..n on the n x n board.
    """
    validateBoardSize(n)
    squares = []
    for size in range(1, n + 1):
        for top_row in range(n - size + 1):
            for left_col in range(n - size + 1):
                boundary = getSquareBoundary(top_row, left_col, size)
                squares.append((size, top_row, left_col, boundary))
    return squares


def findSurvivingSquares(n: int, removed_toothpicks) -> list:
    """
    Independently find all squares whose perimeter is still completely intact.

    Uses 1D prefix sums along each horizontal and vertical grid line so every
    candidate square's four sides are checked in O(1), giving O(n^3) total time.
    """
    validateBoardSize(n)
    removed_set = set(removed_toothpicks)

    # horiz_prefix[r][c] = count of removed horizontal toothpicks on line r
    # across unit columns 0 .. c - 1.
    horiz_prefix = [[0] * (n + 1) for _ in range(n + 1)]
    for r in range(n + 1):
        running = 0
        for c in range(n):
            if (2 * r, 2 * c + 1) in removed_set:
                running += 1
            horiz_prefix[r][c + 1] = running

    # vert_prefix[c][r] = count of removed vertical toothpicks on line c
    # across unit rows 0 .. r - 1.
    vert_prefix = [[0] * (n + 1) for _ in range(n + 1)]
    for c in range(n + 1):
        running = 0
        for r in range(n):
            if (2 * r + 1, 2 * c) in removed_set:
                running += 1
            vert_prefix[c][r + 1] = running

    surviving = []
    for size in range(1, n + 1):
        for top_row in range(n - size + 1):
            bottom_row = top_row + size
            for left_col in range(n - size + 1):
                right_col = left_col + size

                top_hits = horiz_prefix[top_row][right_col] - horiz_prefix[top_row][left_col]
                bottom_hits = horiz_prefix[bottom_row][right_col] - horiz_prefix[bottom_row][left_col]
                left_hits = vert_prefix[left_col][bottom_row] - vert_prefix[left_col][top_row]
                right_hits = vert_prefix[right_col][bottom_row] - vert_prefix[right_col][top_row]

                if top_hits + bottom_hits + left_hits + right_hits == 0:
                    surviving.append((size, top_row, left_col))

    return surviving


def verifySolution(n: int, removed_toothpicks) -> tuple:
    """
    Verify that removed_toothpicks contains only valid, unique toothpick
    coordinates and breaks every square of every size on the n x n board.

    Returns (is_valid: bool, message: str).
    """
    validateBoardSize(n)
    if not isinstance(removed_toothpicks, (list, tuple, set, frozenset)):
        return False, "removed_toothpicks must be a collection of (row, col) tuples"

    removed_set = set()
    for coord in removed_toothpicks:
        if not isinstance(coord, tuple) or len(coord) != 2:
            return False, f"Coordinate must be a (row, col) 2-tuple, got {coord!r}"
        row, col = coord
        if not isValidToothpick(n, row, col):
            return False, f"Invalid toothpick coordinate {coord} for {n}x{n} board"
        if coord in removed_set:
            return False, f"Duplicate toothpick coordinate: {coord}"
        removed_set.add(coord)

    surviving = findSurvivingSquares(n, removed_set)
    if surviving:
        size, top_row, left_col = surviving[0]
        return (
            False,
            f"Unbroken {size}x{size} square at ({top_row}, {left_col}) "
            f"({len(surviving)} surviving total)",
        )

    total_squares = countTotalSquares(n)
    return (
        True,
        f"All {total_squares} squares broken using {len(removed_set)} valid unique toothpicks",
    )
