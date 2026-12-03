# -- Task 3: Security Switches
# Required technique: Decrease and Conquer
#
# Switches are numbered 1..n from left to right (switch n is the rightmost).
#   - Switch n can be toggled at any time.
#   - Switch i < n can be toggled only when switch i+1 is ON and
#     every switch to the right of i+1 is OFF.
#
# Idea (work on the last k switches, all ON):
#   1. Turn OFF the last k-2 switches      -> smaller problem (size k-2)
#   2. Toggle the first switch of the block -> now legal: row is 1 1 0 ... 0
#   3. Turn ON the last k-2 switches        -> smaller problem (size k-2)
#   4. Turn OFF the last k-1 switches       -> smaller problem (size k-1)
#
# Moves: M(k) = M(k-1) + 2*M(k-2) + 1, M(0) = 0, M(1) = 1  ->  M(n) = floor(2^(n+1) / 3)


def _turnOffLast(k, n, toggles):
    """
    Decrease and Conquer step: turn the last k switches from all ON to all OFF.

    k       : size of the block (the block is switches n-k+1 .. n)
    n       : total number of switches
    toggles : list that collects the switch numbers, in order (filled here)
    """
    # Base case 1: empty block, nothing to do
    if k == 0:
        return

    # Base case 2: only the rightmost switch, which is always free
    if k == 1:
        toggles.append(n)
        return

    first = n - k + 1                  # leftmost switch of this block

    _turnOffLast(k - 2, n, toggles)    # 1) block becomes 1 1 0 ... 0
    toggles.append(first)              # 2) toggle the first switch OFF
    _turnOnLast(k - 2, n, toggles)     # 3) block becomes 0 1 1 ... 1
    _turnOffLast(k - 1, n, toggles)    # 4) solve the remaining k-1 switches


def _turnOnLast(k, n, toggles):
    """
    Decrease and Conquer step: turn the last k switches from all OFF to all ON.
    It is the same moves as _turnOffLast played backwards.
    """
    if k == 0:
        return

    if k == 1:
        toggles.append(n)
        return

    first = n - k + 1

    _turnOnLast(k - 1, n, toggles)     # block becomes 0 1 1 ... 1
    _turnOffLast(k - 2, n, toggles)    # block becomes 0 1 0 ... 0
    toggles.append(first)              # toggle the first switch ON
    _turnOnLast(k - 2, n, toggles)     # block becomes 1 1 1 ... 1


def turnOffSwitches(n):
    """
    Turn off n switches (all ON at the start) with the minimum number of moves.

    Returns (minMoves, toggles) where toggles[j] is the switch number
    (1..n, left to right) toggled at move j+1.
    """
    if isinstance(n, bool) or not isinstance(n, int):
        raise TypeError("n must be an integer")
    if n < 0:
        raise ValueError("n must be 0 or more")

    toggles = []
    _turnOffLast(n, n, toggles)
    return len(toggles), toggles


def isLegalToggle(state, switch):
    """
    Check the rules for one move.

    state  : list of 0/1 values, state[0] is switch 1 (1 = ON, 0 = OFF)
    switch : switch number to toggle (1..n)
    """
    n = len(state)
    i = switch - 1                     # list index of this switch

    if i < 0 or i >= n:                # no such switch
        return False
    if i == n - 1:                     # rightmost switch is always free
        return True

    rightNeighborOn = state[i + 1] == 1
    restOff = not any(state[i + 2:])
    return rightNeighborOn and restOff


def simulateToggles(n, toggles):
    """
    Replay a toggle sequence starting from all switches ON.

    Returns the final state. Raises ValueError at the first illegal move.
    """
    state = [1] * n
    for move, switch in enumerate(toggles, start=1):
        if not isLegalToggle(state, switch):
            raise ValueError(f"Move {move}: switch {switch} cannot be toggled in state {state}")
        state[switch - 1] ^= 1         # flip 1 -> 0 or 0 -> 1
    return state