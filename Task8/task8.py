def tileTromino(n: int, missingRow: int, missingCol: int):

    if n < 1:
        raise ValueError("n must be at least 1.")

    N = 2**n

    if not (0 <= missingRow < N and 0 <= missingCol < N):
        raise ValueError("Invalid missing cell position.")

    board = [[-1 for _ in range(N)] for _ in range(N)]
    tiles = []

    # Mark the original missing cell
    board[missingRow][missingCol] = -2

    # ==========================================
    # 1. Place a Tromino
    # ==========================================

    def place_tromino(cells):

        tile_id = len(tiles)

        tiles.append({"id": tile_id, "cells": cells, "color": None})

        for r, c in cells:
            board[r][c] = tile_id

    # ==========================================
    # 2. Divide and Conquer
    # ==========================================

    def solve(row, col, size, mr, mc):

        # Base Case: 2x2 board
        if size == 2:
            cells = []

            for r in range(row, row + 2):
                for c in range(col, col + 2):
                    if (r, c) != (mr, mc):
                        cells.append((r, c))

            place_tromino(cells)
            return

        half = size // 2

        mid_row = row + half
        mid_col = col + half

        # Four central cells
        centers = [
            (mid_row - 1, mid_col - 1),  # Q1
            (mid_row - 1, mid_col),  # Q2
            (mid_row, mid_col - 1),  # Q3
            (mid_row, mid_col),  # Q4
        ]

        # Determine the quadrant containing the hole
        if mr < mid_row:
            if mc < mid_col:
                missing_quadrant = 0
            else:
                missing_quadrant = 1

        else:
            if mc < mid_col:
                missing_quadrant = 2
            else:
                missing_quadrant = 3

        # Place the central tromino
        central_cells = [centers[i] for i in range(4) if i != missing_quadrant]

        place_tromino(central_cells)

        # Starting position of each quadrant
        quadrants = [(row, col), (row, mid_col), (mid_row, col), (mid_row, mid_col)]

        # Recursively solve the four quadrants
        for i in range(4):
            qr, qc = quadrants[i]

            if i == missing_quadrant:
                # Original missing cell
                hole_row, hole_col = mr, mc

            else:
                # Artificial missing cell
                hole_row, hole_col = centers[i]

            solve(qr, qc, half, hole_row, hole_col)

    solve(0, 0, N, missingRow, missingCol)

    # ==========================================
    # 3. Build the Adjacency Graph
    # ==========================================

    K = len(tiles)

    graph = [set() for _ in range(K)]

    directions = [(-1, 0), (1, 0), (0, -1), (0, 1)]

    for r in range(N):
        for c in range(N):
            current = board[r][c]

            if current < 0:
                continue

            for dr, dc in directions:
                nr = r + dr
                nc = c + dc

                if 0 <= nr < N and 0 <= nc < N:
                    neighbor = board[nr][nc]

                    if neighbor >= 0 and neighbor != current:
                        graph[current].add(neighbor)
                        graph[neighbor].add(current)

    # ==========================================
    # 4. Three-Coloring Using Backtracking
    # ==========================================

    colors = ["Red", "Green", "Blue"]

    assigned = [-1] * K

    def is_safe(tile_id, color):

        for neighbor in graph[tile_id]:
            if assigned[neighbor] == color:
                return False

        return True

    def color_graph(tile_id):

        # Base Case: all trominoes are colored
        if tile_id == K:
            return True

        for color in range(3):
            if is_safe(tile_id, color):
                assigned[tile_id] = color

                if color_graph(tile_id + 1):
                    return True

                # Backtracking
                assigned[tile_id] = -1

        return False

    if not color_graph(0):
        raise ValueError(
            "The generated tiling could not be colored using three colors."
        )

    # Save the assigned colors
    for i in range(K):
        tiles[i]["color"] = colors[assigned[i]]

    return tiles


# ==========================================
# 5. Display the Result
# ==========================================


def display_result(n, tiles):

    N = 2**n

    board = [["X" for _ in range(N)] for _ in range(N)]

    color_symbols = {"Red": "R", "Green": "G", "Blue": "B"}

    for tile in tiles:
        for r, c in tile["cells"]:
            board[r][c] = color_symbols[tile["color"]]

    print("\nFinal Colored Board:\n")

    for row in board:
        print(" ".join(row))

    print("\nTromino Positions and Colors:\n")

    for tile in tiles:
        print(f"Tromino {tile['id'] + 1}: {tile['cells']} Color: {tile['color']}")

    print("\nTotal Trominoes:", len(tiles))


# ==========================================
# 6. Command-line / Interactive Entry Point
# ==========================================

if __name__ == "__main__":
    import sys

    try:
        if len(sys.argv) == 4:
            n = int(sys.argv[1])
            missingRow = int(sys.argv[2])
            missingCol = int(sys.argv[3])
        elif len(sys.argv) == 1:
            n = int(input("Enter n: "))
            missingRow = int(input("Enter missing row: "))
            missingCol = int(input("Enter missing column: "))
        else:
            raise ValueError(
                "Usage: python <script.py> [n missingRow missingCol]"
            )

        print(f"Board size: {2**n} x {2**n}")

        tiles = tileTromino(n, missingRow, missingCol)
        display_result(n, tiles)

    except (EOFError, ValueError, RecursionError) as error:
        print("Error:", error)
