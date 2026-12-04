def seatKnights(n: int, friends: list[list[bool]]) -> list[int]:
    """
    Finds a valid circular seating arrangement for n knights (0-indexed: 0 to n-1)
    such that every pair of adjacent knights are friends.

    Args:
        n: Number of knights (n > 2).
        friends: n x n symmetric boolean matrix where friends[u][v] is True
                 if knights u and v are friends.

    Returns:
        A list of n knight indices in circular seating order, or an empty list
        if no valid arrangement exists.
    """
    if n <= 2:
        return []

    num_masks = 1 << n
    # dp[mask][u] is True if there is a valid path starting at knight 0,
    # visiting the exact subset of knights in `mask`, and ending at knight `u`.
    dp = [[False] * n for _ in range(num_masks)]
    # parent[mask][u] stores the knight seated right before `u` in that path.
    parent = [[-1] * n for _ in range(num_masks)]

    # Fix knight 0 at the first seat to break circular symmetry.
    dp[1][0] = True

    for mask in range(1, num_masks, 2):  # Only consider masks where knight 0 is included
        for u in range(n):
            if not dp[mask][u]:
                continue

            for v in range(1, n):
                # If knight v is not yet seated and is friends with knight u
                if not (mask & (1 << v)) and friends[u][v]:
                    next_mask = mask | (1 << v)
                    if not dp[next_mask][v]:
                        dp[next_mask][v] = True
                        parent[next_mask][v] = u

    # Find a complete seating path whose last knight is also friends with knight 0
    full_mask = num_masks - 1
    last_knight = -1
    for u in range(1, n):
        if dp[full_mask][u] and friends[u][0]:
            last_knight = u
            break

    if last_knight == -1:
        return []

    # Reconstruct the circular seating order by backtracking through `parent`
    seating = []
    curr_mask = full_mask
    curr_knight = last_knight

    while curr_knight != -1:
        seating.append(curr_knight)
        prev_knight = parent[curr_mask][curr_knight]
        curr_mask ^= (1 << curr_knight)
        curr_knight = prev_knight

    seating.reverse()
    return seating


# Example usage
if __name__ == "__main__":
    n = 4
    # Each knight is friends with at least n/2 = 2 knights
    friends_matrix = [
        [False, True,  False, True],
        [True,  False, True,  False],
        [False, True,  False, True],
        [True,  False, True,  False],
    ]
    print(seatKnights(n, friends_matrix))  # Output: [0, 1, 2, 3]
