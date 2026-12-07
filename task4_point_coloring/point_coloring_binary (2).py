"""Balance black and white points by solving a binary feasibility model.

Run this file without arguments to enter your own points at the terminal.
Use --demo to see the built-in test cases.
File mode accepts n followed by n lines containing integer x y pairs.
"""

from __future__ import annotations

import argparse
from collections import Counter
from collections.abc import Hashable, Sequence
from pathlib import Path

Point = tuple[Hashable, Hashable]


def colorPoints(n: int, points: Sequence[Point]) -> list[str]:
    """Return one 'B' or 'W' per point, in input order."""
    if n < 0 or n != len(points):
        raise ValueError("n must equal the number of points.")
    if len(set(points)) != n:
        raise ValueError("Points must be distinct.")

    line_ids: dict[tuple[str, Hashable], int] = {}
    memberships = []
    for x, y in points:
        row = line_ids.setdefault(("y", y), len(line_ids))
        column = line_ids.setdefault(("x", x), len(line_ids))
        memberships.append((row, column))

    sizes = [0] * len(line_ids)
    for row, column in memberships:
        sizes[row] += 1
        sizes[column] += 1

    lower = [size // 2 for size in sizes]
    upper = [(size + 1) // 2 for size in sizes]
    black = [0] * len(sizes)
    remaining = sizes.copy()

    chosen = [0] * n
    next_choice = [0] * n
    depth = 0
    while 0 <= depth < n:
        row, column = memberships[depth]

        if next_choice[depth] == 2:
            # Both values failed. Undo the choice at the parent depth.
            next_choice[depth] = 0
            depth -= 1
            if depth >= 0:
                for line in memberships[depth]:
                    black[line] -= chosen[depth]
                    remaining[line] += 1
            continue

        value = next_choice[depth]
        next_choice[depth] += 1

        # On each affected line, the new black count cannot exceed its
        # maximum. Making all its still-unassigned points black must
        # also suffice to reach its minimum.
        if any(
            black[line] + value > upper[line]
            or black[line] + value + remaining[line] - 1 < lower[line]
            for line in (row, column)
        ):
            continue

        chosen[depth] = value
        for line in (row, column):
            black[line] += value
            remaining[line] -= 1
        depth += 1

    if depth < 0:
        raise RuntimeError("No balanced coloring was found.")
    return ["B" if value else "W" for value in chosen]


DEMOS = {
    1: ("Three-point L", [(0, 0), (1, 0), (0, 1)]),
    2: ("Even 2 x 2 square", [(0, 0), (1, 0), (0, 1), (1, 1)]),
    3: ("Grid from the assignment", [
        (0, 0), (1, 0), (4, 0), (6, 0),
        (0, 1), (2, 1), (3, 1), (5, 1),
        (1, 2), (3, 2), (5, 2), (6, 2),
        (1, 3), (2, 3), (4, 3), (6, 3),
    ]),
}


def print_result(label: str, points: list[Point]) -> None:
    colors = colorPoints(len(points), points)
    print(label)
    print(f"n = {len(points)}")
    print("Points in input order")
    for index in range(0, len(points), 4):
        print("  " + "  ".join(map(str, points[index:index + 4])))
    print("Colors in input order")
    print("  " + " ".join(colors))

    # Audit the final coloring independently of the search.
    rows: dict[Hashable, Counter[str]] = {}
    cols: dict[Hashable, Counter[str]] = {}
    for (x, y), color in zip(points, colors):
        rows.setdefault(y, Counter())[color] += 1
        cols.setdefault(x, Counter())[color] += 1

    print("Line counts (B/W)")
    balanced = True
    for axis, groups in (("y", rows), ("x", cols)):
        entries = []
        for coordinate, counts in groups.items():
            black, white = counts["B"], counts["W"]
            balanced = balanced and abs(black - white) <= 1
            entries.append(f"{axis}={coordinate} {black}/{white}")
        for index in range(0, len(entries), 5):
            print("  " + "   ".join(entries[index:index + 5]))
    print("Balance check: " + ("PASS" if balanced else "FAIL"))


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    choice = parser.add_mutually_exclusive_group()
    choice.add_argument("--demo", nargs="?", const=0, type=int, choices=range(4))
    choice.add_argument("--interactive", action="store_true",
                        help="prompt for n and the coordinates of each point")
    choice.add_argument("input_file", nargs="?", type=Path)
    args = parser.parse_args()

    if args.demo is None and args.input_file is None:
        try:
            n = int(input("Number of points (n): "))
            if n < 0:
                raise ValueError("n cannot be negative.")
            points = []
            for index in range(n):
                values = input(f"Point {index + 1} (x y): ").split()
                if len(values) != 2:
                    raise ValueError("Enter two integers separated by a space.")
                x, y = map(int, values)
                points.append((x, y))
            print_result("Your points", points)
        except EOFError:
            parser.error("Input ended before all coordinates were entered.")
        except ValueError as error:
            parser.error(str(error))
        return

    if args.demo is not None:
        selected = DEMOS if args.demo == 0 else {args.demo: DEMOS[args.demo]}
        for index, (label, points) in selected.items():
            print_result(f"Case {index} - {label}", points)
            print()
        return

    try:
        lines = [line.split() for line in args.input_file.read_text().splitlines()
                 if line.strip()]
        if not lines or len(lines[0]) != 1:
            raise ValueError("The first line must contain only n.")
        n = int(lines[0][0])
        if n < 0 or len(lines) != n + 1 or any(len(line) != 2 for line in lines[1:]):
            raise ValueError("Expected exactly n lines of integer x y pairs.")
        points = [(int(x), int(y)) for x, y in lines[1:]]
        print_result(args.input_file.name, points)
    except (OSError, ValueError) as error:
        parser.error(str(error))


if __name__ == "__main__":
    main()
