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
#
# Dynamic Programming Design (Frontier / Broken-Profile Bitmask DP):
#   - Scan all E = 2*n*(n + 1) toothpicks in top-to-bottom, left-to-right reading
#     order: e_0, e_1, ..., e_{E - 1}.
#   - Each square s starts at its first boundary toothpick start[s] (top-left) and
#     has its deadline at its last boundary toothpick end[s] (bottom-right).
#   - Active frontier at step i: A_i = { s : start[s] < i <= end[s] }.
#   - DP State: dp[mask] = minimum toothpicks removed among e_0 .. e_{i - 1} such
#     that all closed squares (end[s] < i) are broken and bitmask 'mask' has bit 1
#     for each square in A_i that is still unbroken (0 = already broken).
#   - Base case (i = 0): dp = {0: 0} (empty active frontier, 0 toothpicks removed).
#   - Recurrence at step i (deciding toothpick e_i):
#       * Keep e_i (+0)  : valid iff (mask & end_mask) == 0;
#                          next_mask = mask | start_mask.
#       * Remove e_i (+1): always valid;
#                          next_mask = mask & keep_bits_mask (clears all hit bits).
#     Whenever multiple paths reach the same next_mask, keep only the minimum cost.
#   - Reconstruction: parent[i][next_mask] stores (prev_mask, removed_flag) for
#     every cost improvement; backtracking from (E, 0) to (0, 0) recovers an exact
#     minimum-size list of removed (row, col) toothpicks.

import heapq
import time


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


def getDominoLowerBound(n: int) -> int:
    """
    Return the analytical domino lower bound on the minimum removed toothpicks.

    Each toothpick belongs to at most 2 unit squares, so n^2 unit squares need at
    least ceil(n^2 / 2) toothpicks. For even n >= 2, achieving exactly n^2 / 2
    forces every removed toothpick to be an interior domino, leaving the outer
    n x n square unbroken — so at least n^2 / 2 + 1 toothpicks are required.
    """
    validateBoardSize(n)
    if n == 1:
        return 1
    if n % 2 == 0:
        return (n * n) // 2 + 1
    return (n * n + 1) // 2


def _buildFrontierSchedule(n: int) -> tuple:
    """
    Precompute per-toothpick bitmasks for the Frontier Bitmask DP.

    Each active square keeps one fixed bit position (slot) from its start toothpick
    until its deadline toothpick. Freeing finished slots before allocating new ones
    keeps the bitmask width compact and lets every DP transition run in O(1)
    bitwise operations with no per-state bit repacking.

    Returns:
        toothpicks         : list of (row, col) in reading order (length E)
        step_masks         : list of (end_mask, start_mask, keep_bits_mask) per step
        max_frontier_width : peak number of simultaneously active squares W(n)
        num_slots          : total distinct bit positions used
        total_squares      : total number of squares S(n)
    """
    toothpicks = getAllToothpicks(n)
    num_edges = len(toothpicks)
    edge_index = {coord: idx for idx, coord in enumerate(toothpicks)}

    squares = enumerateAllSquares(n)
    starts_at = [[] for _ in range(num_edges)]
    ends_at = [[] for _ in range(num_edges)]
    touched_at = [[] for _ in range(num_edges)]

    for sq_id, (_, _, _, boundary) in enumerate(squares):
        indices = [edge_index[coord] for coord in boundary]
        starts_at[min(indices)].append(sq_id)
        ends_at[max(indices)].append(sq_id)
        for idx in indices:
            touched_at[idx].append(sq_id)

    active_slots = {}   # sq_id -> bit position while square is on the frontier
    free_slots = []     # min-heap of recycled bit positions
    num_slots = 0
    max_frontier_width = 0
    raw_steps = []

    for step in range(num_edges):
        # 1. Squares whose deadline is this toothpick (must be broken now).
        end_mask = 0
        for sq_id in ends_at[step]:
            end_mask |= 1 << active_slots[sq_id]

        # 2. Currently active squares touched by this toothpick (includes ends_at).
        hit_mask = 0
        for sq_id in touched_at[step]:
            if sq_id in active_slots:
                hit_mask |= 1 << active_slots[sq_id]

        # 3. Retire squares reaching their deadline and recycle their bit slots.
        for sq_id in ends_at[step]:
            heapq.heappush(free_slots, active_slots.pop(sq_id))

        # 4. Open brand-new squares starting at this toothpick.
        start_mask = 0
        for sq_id in starts_at[step]:
            if free_slots:
                slot = heapq.heappop(free_slots)
            else:
                slot = num_slots
                num_slots += 1
            active_slots[sq_id] = slot
            start_mask |= 1 << slot

        if len(active_slots) > max_frontier_width:
            max_frontier_width = len(active_slots)

        raw_steps.append((end_mask, start_mask, hit_mask))

    # Precompute positive AND masks so "clear hit bits" is simply mask & keep_bits_mask.
    all_slots_mask = (1 << num_slots) - 1
    step_masks = [
        (end_mask, start_mask, all_slots_mask ^ hit_mask)
        for end_mask, start_mask, hit_mask in raw_steps
    ]

    return toothpicks, step_masks, max_frontier_width, num_slots, len(squares)


def solveWithDPStats(n: int) -> tuple:
    """
    Solve Task 6 using exact Frontier Bitmask Dynamic Programming and return
    both the optimal removed toothpick list and runtime/frontier statistics.

    Returns:
        (removed_toothpicks, stats_dict)
    """
    validateBoardSize(n)
    start_time = time.perf_counter()

    toothpicks, step_masks, max_frontier_width, num_slots, total_squares = (
        _buildFrontierSchedule(n)
    )
    num_edges = len(toothpicks)

    # Base case (step 0): active frontier is empty (mask = 0), 0 toothpicks removed.
    dp = {0: 0}
    parents = []  # parents[i][next_mask] = (prev_mask, removed_toothpick_i)

    peak_states = 1
    total_states_visited = 1
    infinity = num_edges + 1

    # Forward DP sweep across all E toothpicks in reading order.
    for end_mask, start_mask, keep_bits_mask in step_masks:
        next_dp = {}
        step_parent = {}

        for mask, cost in dp.items():
            # Choice 0: KEEP toothpick e_i (+0 cost).
            # Legal only if every square whose deadline is e_i is already broken.
            if (mask & end_mask) == 0:
                next_mask = mask | start_mask
                if cost < next_dp.get(next_mask, infinity):
                    next_dp[next_mask] = cost
                    step_parent[next_mask] = (mask, False)

            # Choice 1: REMOVE toothpick e_i (+1 cost).
            # Always legal: breaks all closing, active-touched, and opening squares here.
            next_mask = mask & keep_bits_mask
            new_cost = cost + 1
            if new_cost < next_dp.get(next_mask, infinity):
                next_dp[next_mask] = new_cost
                step_parent[next_mask] = (mask, True)

        dp = next_dp
        parents.append(step_parent)

        state_count = len(dp)
        total_states_visited += state_count
        if state_count > peak_states:
            peak_states = state_count

    # After the last toothpick, every square has retired -> unique finish state is 0.
    if 0 not in dp:
        raise RuntimeError("No valid solution found (unexpected DP failure)")

    # Choice reconstruction: walk parent receipts backward from (E, 0) to (0, 0).
    removed_toothpicks = []
    current_mask = 0
    for step in range(num_edges - 1, -1, -1):
        prev_mask, was_removed = parents[step][current_mask]
        if was_removed:
            removed_toothpicks.append(toothpicks[step])
        current_mask = prev_mask

    removed_toothpicks.reverse()
    elapsed_seconds = time.perf_counter() - start_time

    stats = {
        "n": n,
        "total_toothpicks": num_edges,
        "total_squares": total_squares,
        "removed_count": len(removed_toothpicks),
        "dp_min_cost": dp[0],
        "domino_lower_bound": getDominoLowerBound(n),
        "max_frontier_width": max_frontier_width,
        "bit_slots_used": num_slots,
        "peak_dp_states": peak_states,
        "total_states_visited": total_states_visited,
        "elapsed_seconds": elapsed_seconds,
    }
    return removed_toothpicks, stats


def breakAllSquares(n: int) -> list:
    """
    Required EED461 entry point:
        breakAllSquares(n: int) -> removedToothpicks: (row, col)[]

    Uses Frontier Bitmask Dynamic Programming to find a minimum-size set of
    toothpicks on an n x n board whose removal breaks every square of every
    size (1 x 1 through n x n).
    """
    removed_toothpicks, _ = solveWithDPStats(n)
    return removed_toothpicks
