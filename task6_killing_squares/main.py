# -- Task 6: Killing Squares — Demo, Test Suite & ASCII Visualizer
# Run from inside task6_killing_squares/:
#     python main.py

from solution import (
    breakAllSquares,
    enumerateAllSquares,
    findSurvivingSquares,
    getAllToothpicks,
    getDominoLowerBound,
    solveWithDPStats,
    verifySolution,
)

DEMO_BOARD_SIZES = (1, 2, 3, 4, 5)


def render_board(n: int, removed_toothpicks) -> str:
    """
    Render an n x n toothpick board as ASCII art with (2n + 1) x (2n + 1)
    parity-grid row and column coordinates along the margins.

    Legend:
      +   : corner intersection (even, even)
      --- : intact horizontal toothpick (even, odd)
      |   : intact vertical toothpick (odd, even)
      x   : removed toothpick
    """
    removed_set = set(removed_toothpicks)
    grid_size = 2 * n + 1

    lines = []
    col_header = "      " + "".join(f"{col:^3}" for col in range(grid_size))
    lines.append(col_header)

    for row in range(grid_size):
        cells = []
        for col in range(grid_size):
            if row % 2 == 0 and col % 2 == 0:
                cells.append(" + ")
            elif row % 2 == 0 and col % 2 == 1:
                cells.append(" x " if (row, col) in removed_set else "---")
            elif row % 2 == 1 and col % 2 == 0:
                cells.append(" x " if (row, col) in removed_set else " | ")
            else:
                cells.append("   ")
        lines.append(f"r={row:>2}  " + "".join(cells))

    return "\n".join(lines)


def show_header_and_legend() -> None:
    print("=" * 85)
    print("EED461 - TASK 6: KILLING SQUARES (FRONTIER BITMASK DYNAMIC PROGRAMMING)")
    print("=" * 85)
    print("\nCoordinate Convention - (2n + 1) x (2n + 1) Parity Grid:")
    print("  * Horizontal toothpicks : (even, odd)  -> shown as '---' (or 'x' if removed)")
    print("  * Vertical toothpicks   : (odd, even)  -> shown as '|'   (or 'x' if removed)")
    print("  * Corners (+)           : (even, even) -> not a toothpick")
    print("  * Unit-square centers   : (odd, odd)   -> not a toothpick")


def show_test_case(case_number: int, n: int) -> dict:
    removed, stats = solveWithDPStats(n)

    # Confirm the public required signature returns the exact same answer.
    public_result = breakAllSquares(n)
    assert public_result == removed, "breakAllSquares(n) mismatch with solveWithDPStats(n)"

    is_valid, verify_msg = verifySolution(n, removed)
    assert is_valid, f"Verification failed for n={n}: {verify_msg}"

    sq_word = "square" if stats["total_squares"] == 1 else "squares"
    tp_word = "toothpick" if len(removed) == 1 else "toothpicks"

    print(f"\nTEST CASE {case_number}: n = {n} ({n}x{n} board)")
    print("-" * 85)
    print(f"Input  : n = {n}")
    print(
        f"Board  : {stats['total_toothpicks']} toothpicks, "
        f"{stats['total_squares']} total {sq_word} (sizes 1x1 to {n}x{n})"
    )
    print(f"Output : {len(removed)} removed {tp_word} (minimum)")
    print(f"Coords : {removed}")
    print(f"Verify : PASS - {verify_msg}")
    print(
        f"DP Info: max frontier W(n) = {stats['max_frontier_width']} "
        f"(vs {stats['total_squares']} total {sq_word}), "
        f"peak DP states = {stats['peak_dp_states']:,}, "
        f"runtime = {stats['elapsed_seconds'] * 1000:.2f} ms"
    )
    print("\nBoard after removing toothpicks ('x' = removed):")
    print(render_board(n, removed))

    return stats


def _brute_force_minimum(n: int) -> int:
    """Exhaustively test all 2^E toothpick subsets (used only for small n <= 2)."""
    edges = getAllToothpicks(n)
    best = len(edges) + 1
    for subset_mask in range(1 << len(edges)):
        if subset_mask.bit_count() >= best:
            continue
        chosen = [edges[i] for i in range(len(edges)) if (subset_mask >> i) & 1]
        if not findSurvivingSquares(n, chosen):
            best = len(chosen)
    return best


def _can_break_within_budget(n: int, max_removals: int) -> bool:
    """
    Independent branch-and-bound hitting-set check: return True iff there exists
    any set of at most max_removals toothpicks breaking every square on n x n.
    """
    squares = [boundary for _, _, _, boundary in enumerateAllSquares(n)]

    def search(remaining_squares: list, budget: int) -> bool:
        if not remaining_squares:
            return True
        if budget == 0:
            return False

        # Branch on the smallest unbroken square (fewest edges to try).
        target = min(remaining_squares, key=len)
        for edge in target:
            next_remaining = [sq for sq in remaining_squares if edge not in sq]
            if search(next_remaining, budget - 1):
                return True
        return False

    return search(squares, max_removals)


def run_optimality_checks(all_stats: list) -> None:
    print("\n" + "=" * 85)
    print("INDEPENDENT OPTIMALITY CROSS-CHECKS")
    print("=" * 85)

    stats_by_n = {entry["n"]: entry for entry in all_stats}

    # 1. Exhaustive brute force for n = 1 (2^4 = 16) and n = 2 (2^12 = 4,096).
    for n in (1, 2):
        bf_min = _brute_force_minimum(n)
        dp_min = stats_by_n[n]["removed_count"]
        assert bf_min == dp_min
        print(
            f"[PASS] n = {n}: Exhaustive brute force over 2^{stats_by_n[n]['total_toothpicks']} "
            f"subsets gives min = {bf_min} (matches DP = {dp_min})"
        )

    # 2. Independent branch-and-bound proof for n = 3 (no 5-toothpick solution exists).
    dp_min_3 = stats_by_n[3]["removed_count"]
    impossible_5 = not _can_break_within_budget(3, dp_min_3 - 1)
    assert impossible_5
    print(
        f"[PASS] n = 3: Independent hitting-set search proves {dp_min_3 - 1} toothpicks "
        f"cannot break all 14 squares (proves DP = {dp_min_3} is exact minimum)"
    )

    # 3. Analytical domino lower bound proof for even boards n = 2 and n = 4.
    for n in (2, 4):
        lower = getDominoLowerBound(n)
        dp_min = stats_by_n[n]["removed_count"]
        assert dp_min == lower
        print(
            f"[PASS] n = {n}: Matches mathematical domino lower bound "
            f"n^2/2 + 1 = {lower} (proves DP = {dp_min} is unbeatable)"
        )


def run_validation_checks() -> None:
    print("\n" + "=" * 85)
    print("INPUT VALIDATION & VERIFIER NEGATIVE TESTS")
    print("=" * 85)

    invalid_inputs = [
        (0, ValueError),
        (-2, ValueError),
        (2.5, TypeError),
        (True, TypeError),
        ("3", TypeError),
    ]
    for bad_value, expected_exc in invalid_inputs:
        try:
            breakAllSquares(bad_value)
            raise AssertionError(f"Expected {expected_exc.__name__} for input {bad_value!r}")
        except expected_exc as exc:
            print(f"[PASS] breakAllSquares({bad_value!r}) raised {expected_exc.__name__}: {exc}")

    # Negative checks on verifySolution: incomplete, duplicate, and invalid corner.
    negative_cases = [
        ("Incomplete (2 interior edges on 2x2 leaves outer 2x2)", 2, [(2, 1), (2, 3)]),
        ("Duplicate coordinate", 1, [(0, 1), (0, 1)]),
        ("Invalid corner coordinate (0, 0)", 2, [(0, 0), (2, 1), (2, 3)]),
    ]
    for label, n, candidate in negative_cases:
        ok, msg = verifySolution(n, candidate)
        assert not ok, f"Verifier should have rejected: {label}"
        print(f"[PASS] Verifier rejected [{label}] -> {msg}")


def show_complexity_summary(all_stats: list) -> None:
    print("\n" + "=" * 85)
    print("FRONTIER DP SUMMARY TABLE (COMPLEXITY & RUNTIME)")
    print("=" * 85)
    header = (
        f"{'n':>3} | {'Toothpicks E':>12} | {'Squares S(n)':>12} | "
        f"{'Frontier W(n)':>13} | {'Peak States':>11} | {'Min Cut':>7} | {'Time (ms)':>9}"
    )
    print(header)
    print("-" * len(header))
    for s in all_stats:
        print(
            f"{s['n']:>3} | {s['total_toothpicks']:>12} | {s['total_squares']:>12} | "
            f"{s['max_frontier_width']:>13} | {s['peak_dp_states']:>11,} | "
            f"{s['removed_count']:>7} | {s['elapsed_seconds'] * 1000:>9.2f}"
        )


def main() -> None:
    show_header_and_legend()

    all_stats = []
    for case_number, n in enumerate(DEMO_BOARD_SIZES, start=1):
        all_stats.append(show_test_case(case_number, n))

    run_optimality_checks(all_stats)
    run_validation_checks()
    show_complexity_summary(all_stats)


if __name__ == "__main__":
    main()
