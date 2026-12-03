# Task 3: Security Switches

A row of `n` security switches starts with every switch ON. The rightmost switch can be toggled
at any time. Any other switch can be toggled only when its right neighbour is ON and every switch
farther to the right is OFF. One switch is toggled per move. The program turns every switch OFF
with the minimum number of moves and returns the sequence of switches toggled.

- **Required function:** `turnOffSwitches(n: int) -> (minMoves: int, toggles: int[])`
- **Required technique:** **Decrease and Conquer** (decrease by one and by two)

## Assumptions

1. Switches are numbered `1 .. n` from left to right, so switch `n` is the rightmost (always free).
   `toggles[j]` is the switch number toggled at move `j + 1`.
2. `n` is an integer with `n >= 0`. `n = 0` returns `(0, [])`. Non-integers (including `bool`,
   `float` and `str`) raise `TypeError`; negative values raise `ValueError`.
3. The answer has about `2^(n+1) / 3` moves, so in practice `n` is limited by memory for the
   output list (`n = 20` already gives 699,050 moves), not by the algorithm.

## Files

| File | Contents |
| --- | --- |
| `solution.py` | The algorithm: `turnOffSwitches()` with the recursive helpers `_turnOffLast()` and `_turnOnLast()`, plus the move validator `isLegalToggle()` and `simulateToggles()`. |
| `main.py` | The demo program: runs every value in `test_inputs.txt`, checks each answer with the validator and the formula, and prints a move-by-move table for `n <= 5`. |
| `test_inputs.txt` | The test inputs: one `n` per line (`0, 1, 3, 4, 5, 10`). |

## How to run

Python 3.6 or newer, no external packages. From the repository root or from this folder:

```
python task3_security_switches/main.py        # all values in test_inputs.txt
python task3_security_switches/main.py 6 7    # custom values of n
```

## Algorithm (Decrease and Conquer)

A switch's rule only looks at the switches to its right, so the last `k` switches always behave
like a smaller copy of the same puzzle. `turnOffLast(k)` turns the last `k` switches from all ON
to all OFF in four phases:

1. **Clear the tail:** `turnOffLast(k - 2)`. The block becomes `1 1 0 ... 0`.
2. **Flip the first switch** of the block. It is now legal because its neighbour is ON and the
   rest are OFF.
3. **Restore the tail:** `turnOnLast(k - 2)`. The block becomes `0 1 1 ... 1`.
4. **Solve the rest:** `turnOffLast(k - 1)`.

`turnOnLast(k)` is the same moves played backwards (every move can be undone).
Base cases: `k = 0` does nothing, and `k = 1` toggles the rightmost switch.

Counting the moves of the four phases gives the recurrence

```
M(k) = M(k-1) + 2 M(k-2) + 1,   M(0) = 0,   M(1) = 1
```

with the closed form `M(n) = floor(2^(n+1) / 3)`: 1, 2, 5, 10, 21, 42, 85, 170, ...

### Why the answer is the minimum

1. In any state there are at most two legal moves: the rightmost switch, and the switch just left
   of the rightmost ON switch.
2. One of those two moves always undoes the previous move. So the `2^n` states form a single line,
   and there is exactly one path from "all ON" to "all OFF" that never goes back.
3. The algorithm never toggles the same switch twice in a row, so it follows that path without
   going back. That path is the shortest one.

During development, the move counts were also checked against an exhaustive breadth-first search
over all `2^n` states for `n = 1 .. 10`; they matched every time.

## What the output shows

For each test input, `main.py` prints `minMoves`, the formula value with a match check, the
toggle sequence (the first 20 moves for long answers), the validator result, and for `n <= 5` a
table of every move and the row after it. From a recorded run:

```
Test case 3: n = 3
  minMoves            : 5
  formula 2^(n+1)//3  : 5  -> match
  toggles             : [3, 1, 3, 2, 3]
  validator           : every move legal, final state [0, 0, 0]
   Move | Toggle | State (S1 .. S3)
  ------+--------+-------------
  start |        | ON  ON  ON
      1 |     S3 | ON  ON  OFF
      2 |     S1 | OFF ON  OFF
      3 |     S3 | OFF ON  ON
      4 |     S2 | OFF OFF ON
      5 |     S3 | OFF OFF OFF
```

| n | minMoves | First toggles |
| --- | --- | --- |
| 0 | 0 | `[]` |
| 1 | 1 | `[1]` |
| 3 | 5 | `[3, 1, 3, 2, 3]` |
| 4 | 10 | `[3, 4, 1, 4, 3, 4, 2, 4, 3, 4]` |
| 5 | 21 | `[5, 3, 5, 4, 5, 1, ...]` |
| 10 | 682 | `[9, 10, 7, 10, 9, 10, ...]` |

## Complexity

| | Bound | Reason |
| --- | --- | --- |
| Time | Θ(2^n) | Each recursive call does O(1) work besides its sub-calls and adds at most one move, and the number of calls is proportional to the number of moves, `floor(2^(n+1) / 3)`. No algorithm can do better, because just writing the answer takes that many steps. |
| Space | Θ(2^n) | The `toggles` list holds `floor(2^(n+1) / 3)` moves. The recursion itself only needs O(n) extra space, since the depth is at most `n`. |

The validator in `main.py` checks each move in O(n), so validating a full answer costs
O(n · 2^n). It is only used to check results, not to produce them.
