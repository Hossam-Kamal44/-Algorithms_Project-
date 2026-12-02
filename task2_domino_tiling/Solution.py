def tileDominoes(
    n: int,
    missing1: tuple[int, int],
    missing2: tuple[int, int],
) -> tuple[bool, list[tuple[tuple[int, int], tuple[int, int]]]]:
    if not (2 <= n <= 8):
        return False, []

    r1, c1 = missing1
    r2, c2 = missing2
    if not (0 <= r1 < n and 0 <= c1 < n and 0 <= r2 < n and 0 <= c2 < n):
        return False, []
    if (r1, c1) == (r2, c2):
        return False, []

    total_cells = n * n
    occupied = [False] * total_cells
    occupied[r1 * n + c1] = True
    occupied[r2 * n + c2] = True
    dominoes: list[tuple[tuple[int, int], tuple[int, int]]] = []

    def backtrack(pos: int) -> bool:
        while pos < total_cells and occupied[pos]:
            pos += 1
        if pos == total_cells:
            return True

        r, c = pos // n, pos % n

        # Option 1: Place horizontal domino covering (r, c) and (r, c + 1)
        if c + 1 < n and not occupied[pos + 1]:
            occupied[pos] = True
            occupied[pos + 1] = True
            dominoes.append(((r, c), (r, c + 1)))
            if backtrack(pos + 2):
                return True
            dominoes.pop()
            occupied[pos] = False
            occupied[pos + 1] = False

        # Option 2: Place vertical domino covering (r, c) and (r + 1, c)
        if r + 1 < n and not occupied[pos + n]:
            occupied[pos] = True
            occupied[pos + n] = True
            dominoes.append(((r, c), (r + 1, c)))
            if backtrack(pos + 1):
                return True
            dominoes.pop()
            occupied[pos] = False
            occupied[pos + n] = False

        return False

    possible = backtrack(0)
    return possible, dominoes if possible else []


def format_board(
    n: int,
    missing1: tuple[int, int],
    missing2: tuple[int, int],
    dominoes: list[tuple[tuple[int, int], tuple[int, int]]],
) -> str:
    grid = [["." for _ in range(n)] for _ in range(n)]
    grid[missing1[0]][missing1[1]] = "X"
    grid[missing2[0]][missing2[1]] = "X"
    for (r1, c1), (r2, c2) in dominoes:
        if r1 == r2:
            grid[r1][c1], grid[r2][c2] = "<", ">"
        else:
            grid[r1][c1], grid[r2][c2] = "^", "v"
    return "\n".join(" ".join(row) for row in grid)


if __name__ == "__main__":
    test_cases = [
        (2, (0, 0), (0, 1)),  # True, 1 domino (minimum board)
        (4, (0, 0), (3, 2)),  # True, 7 dominoes (even board, opposite-color missing squares)
        (5, (1, 2), (3, 3)),  # False, 0 dominoes (odd n -> 23 squares left)
        (8, (0, 0), (7, 6)),  # True, 31 dominoes (maximum board)
        (4, (0, 0), (0, 2)),  # False, 0 dominoes (same-color missing squares)
    ]

    for n, m1, m2 in test_cases:
        possible, result = tileDominoes(n, m1, m2)
        print(f"n={n}, missing1={m1}, missing2={m2} -> possible={possible}, count={len(result)}")
        if possible:
            print(format_board(n, m1, m2, result))
        print("-" * 32)