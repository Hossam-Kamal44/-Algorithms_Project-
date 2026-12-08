"""Task 1 - Coin Removal (Greedy).

A row can be cleared exactly when it has an odd number of heads.
Greedy rule: always remove the leftmost heads-up coin.
The program tries these moves first; if coins remain, the answer is False.
Indices are 0-based.
"""



def greedyMoves(coins):
    """Remove the leftmost head again and again until no head is left.

    Return the removed indices. All coins were cleared if there are len(coins).
    """
    moves = []
    start = 0         # leftmost coin still on the table
    flipped = False   # was coin i flipped by removing coin i-1?

    for i in range(len(coins)):
        is_head = (coins[i] == "H") != flipped
        if is_head:
            # Coin i is the leftmost head. Removing it turns i-1 into the
            # leftmost head, then i-2, and so on down to start.
                    moves.extend(range(i, start - 1, -1))
                    start = i + 1
        flipped = is_head  # removing coin i also flips coin i+1

    return moves


def removeCoins(n, coins):
    """Return (possible, flips), where flips is the order of removed indices."""
    if n != len(coins) or any(c not in ("H", "T") for c in coins):
        raise ValueError("coins must contain exactly n characters, each 'H' or 'T'")

    moves = greedyMoves(coins)   # try first, then decide
    if len(moves) < n:           # coins remain and none of them is heads
        return False, []
    return True, moves


def show(row):
    possible, flips = removeCoins(len(row), list(row))
    print(f"Input : n = {len(row)}, coins = {row}")

    table = list(row)
    for i in greedyMoves(row):
        table[i] = "."
        for j in (i - 1, i + 1):
            if 0 <= j < len(table) and table[j] != ".":
                table[j] = "T" if table[j] == "H" else "H"
        print(f"  remove {i} -> {''.join(table)}")
    if not possible:
        print(f"  stuck: no heads left, {len(table) - table.count('.')} coin(s) remain")

    print(f"Output: possible = {possible}, flips = {flips}\n")


if __name__ == "__main__":
    
    rows =  ["H", "THT", "HHH", "THHTHH", "TTTTH", "HTHTH", "TTTT"]
    for r in rows:
        show(r.upper())
