# Task 6: Killing Squares

An $n \times n$ board is formed from toothpicks outlining the unit squares ($2n(n + 1)$ toothpicks in total and $\frac{n(n+1)(2n+1)}{6}$ axis-aligned squares of all sizes $1 \times 1$ through $n \times n$). The goal is to remove as few toothpicks as possible so that the perimeter of **every square of every size** is broken.

- **Required function:** `breakAllSquares(n: int) -> removedToothpicks: (row, col)[]`
- **Required technique:** **Dynamic Programming** (Frontier / Broken-Profile Bitmask DP with parent-pointer reconstruction)

---

## Assumptions

1. **Input bounds:** The board dimension `n` is a positive integer (`n >= 1`). Non-integer values (including `bool`, `float`, `str`) raise `TypeError`; values `< 1` raise `ValueError`.
2. **`(row, col)` toothpick coordinate convention — $(2n + 1) \times (2n + 1)$ parity grid:**
   Because the required return format is a list of `(row, col)` pairs without an explicit orientation flag, we index the board on a $(2n + 1) \times (2n + 1)$ grid where `0 <= row <= 2*n` and `0 <= col <= 2*n`:
   - `(even, odd)` — **horizontal toothpick** (`---`)
   - `(odd, even)` — **vertical toothpick** (`|`)
   - `(even, even)` — corner junction (`+`, not a toothpick)
   - `(odd, odd)` — unit-square interior center (not a toothpick)

   Example for $n = 2$ (grid indices `0..4`):
   ```text
         0   1   2   3   4
   r=0   + (0,1) + (0,3) +
   r=1 (1,0)   (1,2)   (1,4)
   r=2   + (2,1) + (2,3) +
   r=3 (3,0)   (3,2)   (3,4)
   r=4   + (4,1) + (4,3) +
   ```
   A `(row, col)` pair is a valid toothpick if and only if `0 <= row <= 2*n`, `0 <= col <= 2*n`, and `(row + col) % 2 == 1`.

---

## Algorithm Explanation (Frontier Bitmask Dynamic Programming)

### Why Greedy & Naive Search Fail
- **Domino lower bound:** Each interior toothpick touches 2 unit squares while each outer toothpick touches 1, so breaking all $n^2$ unit squares requires at least $\lceil n^2 / 2 \rceil$ toothpicks. For even $n \ge 2$, using only $n^2 / 2$ toothpicks forces all of them to be interior dominoes, leaving the outer $n \times n$ square intact — so at least $n^2 / 2 + 1$ toothpicks are required (e.g., `3` for $n = 2$, `9` for $n = 4$).
- **Why naive methods blow up:** For $n = 4$, exhaustive brute force examines $2^{40} \approx 1.1 \times 10^{12}$ subsets, and naive subset DP tracking all $S(4) = 30$ squares at once requires $2^{30} \approx 1.07 \times 10^9$ states.

### Frontier (Broken-Profile) Bitmask DP
1. **Reading-order sweep:** Order all $E = 2n(n + 1)$ toothpicks top-to-bottom, left-to-right: $e_0, e_1, \dots, e_{E-1}$.
2. **Active frontier:** Each square $s$ has a **first** perimeter toothpick `start[s]` (its top-left horizontal edge) and a **deadline** toothpick `end[s]` (its bottom-right horizontal edge). Before `start[s]` we do not track $s$; once $s$ passes `end[s]` broken, we retire $s$ and recycle its bit slot. Thus at step $i$, only the **active frontier** $A_i = \{s : \text{start}[s] < i \le \text{end}[s]\}$ is tracked.
3. **DP state:** `DP[i][mask]` = minimum number of toothpicks removed among $\{e_0, \dots, e_{i-1}\}$ such that every closed square ($\text{end}[s] < i$) is broken and bitmask `mask` has bit `1` for each square in $A_i$ that is still **unbroken** (`0` = already broken).
4. **Base case:** At $i = 0$, the active frontier is empty (`mask = 0`) and no toothpicks have been removed:
   $$\text{DP}[0][0] = 0$$
5. **Transitions at toothpick $e_i$** (from reachable state `(mask, cost)`):
   - **Keep $e_i$ (`+0` cost):** Legal **only if** no closing square ($\text{end}[s] = i$) is still unbroken (`(mask & end_mask) == 0`); otherwise the transition is pruned. Newly opening squares ($\text{start}[s] = i$) enter unbroken (`next_mask = mask | start_mask`).
   - **Remove $e_i$ (`+1` cost):** Always legal (since $e_i$ breaks every closing square and every newly opening square at step $i$). All active squares touched by $e_i$ flip to broken (`next_mask = mask & keep_bits_mask`).
   - Whenever multiple paths reach the same `next_mask`, DP merges them by retaining only the **minimum** cost.
6. **Final answer & choice reconstruction:** After step $E - 1$, every square has retired, leaving `mask = 0` as the unique final state with exact minimum cost `DP[E][0]`. Whenever a state improves, we store `parents[i][next_mask] = (prev_mask, removed_flag)`. Walking backward from `(E, 0)` to `(0, 0)` collects the exact minimum-size list of `(row, col)` toothpicks.

### Independent Verification
`verifySolution(n, removed_toothpicks)` validates coordinate bounds, parity, and uniqueness, then calls `findSurvivingSquares(n, removed_toothpicks)` which builds 1D prefix sums along every horizontal and vertical grid line so each square's four sides are checked in $O(1)$ ($O(n^3)$ total time).

---

## Files

| File | Contents |
| --- | --- |
| `solution.py` | Coordinate helpers (`validateBoardSize`, `isValidToothpick`, `getAllToothpicks`, `getSquareBoundary`, `enumerateAllSquares`), independent $O(n^3)$ verifier (`findSurvivingSquares`, `verifySolution`), lower bound (`getDominoLowerBound`), and Frontier Bitmask DP solver (`solveWithDPStats`, `breakAllSquares`). |
| `main.py` | Runnable demo and test suite: ASCII board visualizer (`render_board`), five verified test cases ($n = 1 \dots 5$), independent optimality cross-checks (brute force, hitting-set proof, domino lower bound), negative/validation checks, and complexity summary table. |
| `.gitignore` | Excludes `__pycache__/` and `*.pyc`. |

---

## How to Run

Requires Python 3.10+ with **no external packages**:

```bash
cd task6_killing_squares
python main.py
```

---

## Test Cases & Recorded Outputs

Running `python main.py` executes five test cases ($n = 1, 2, 3, 4, 5$), all verified with zero surviving squares:

### Test Case 1 — `n = 1` ($1 \times 1$ board, 1 square)
- **Output (`1` toothpick):** `[(2, 1)]`
- **Verification:** PASS — matches exhaustive brute force ($2^4$ subsets)
```text
       0  1  2
r= 0   + --- +
r= 1   |     |
r= 2   +  x  +
```

### Test Case 2 — `n = 2` ($2 \times 2$ board, 5 squares)
- **Output (`3` toothpicks):** `[(2, 1), (2, 3), (4, 3)]`
- **Verification:** PASS — matches exhaustive brute force ($2^{12}$ subsets) and domino lower bound $2^2/2 + 1 = 3$
```text
       0  1  2  3  4
r= 0   + --- + --- +
r= 1   |     |     |
r= 2   +  x  +  x  +
r= 3   |     |     |
r= 4   + --- +  x  +
```

### Test Case 3 — `n = 3` ($3 \times 3$ board, 14 squares)
- **Output (`6` toothpicks):** `[(2, 1), (2, 3), (2, 5), (4, 3), (6, 1), (6, 5)]`
- **Verification:** PASS — independent hitting-set search proves 5 toothpicks cannot break all 14 squares
```text
       0  1  2  3  4  5  6
r= 0   + --- + --- + --- +
r= 1   |     |     |     |
r= 2   +  x  +  x  +  x  +
r= 3   |     |     |     |
r= 4   + --- +  x  + --- +
r= 5   |     |     |     |
r= 6   +  x  + --- +  x  +
```

### Test Case 4 — `n = 4` ($4 \times 4$ board, 30 squares)
- **Output (`9` toothpicks):** `[(1, 4), (2, 1), (2, 7), (4, 3), (4, 5), (6, 1), (6, 5), (6, 7), (8, 3)]`
- **Verification:** PASS — matches mathematical domino lower bound $4^2/2 + 1 = 9$
```text
       0  1  2  3  4  5  6  7  8
r= 0   + --- + --- + --- + --- +
r= 1   |     |     x     |     |
r= 2   +  x  + --- + --- +  x  +
r= 3   |     |     |     |     |
r= 4   + --- +  x  +  x  + --- +
r= 5   |     |     |     |     |
r= 6   +  x  + --- +  x  +  x  +
r= 7   |     |     |     |     |
r= 8   + --- +  x  + --- + --- +
```

### Test Case 5 — `n = 5` ($5 \times 5$ board, 55 squares)
- **Output (`14` toothpicks):** `[(1, 2), (1, 6), (2, 9), (3, 4), (4, 1), (4, 7), (6, 3), (6, 5), (6, 9), (7, 0), (8, 5), (8, 7), (9, 2), (10, 9)]`
- **Verification:** PASS — all 55 squares broken using 14 valid unique toothpicks

---

## Time and Space Complexity Analysis

Let:
- $E = 2n(n + 1) = \Theta(n^2)$ be the total number of toothpicks.
- $S(n) = \frac{n(n + 1)(2n + 1)}{6} = \Theta(n^3)$ (asymptotically $\sim n^3 / 3$) be the total number of squares.
- $W(n) = \max_{0 \le i \le E} |A_i|$ be the peak active frontier width (squares crossing the middle scan cut; asymptotically $\sim n^3 / 8$).

| Metric | Complexity | Explanation |
| --- | --- | --- |
| **Time (Frontier DP)** | $O(E \cdot 2^{W(n)})$ | Preprocessing the frontier schedule takes $O(n^4)$ (visiting each square's perimeter). The DP runs for $E$ steps; at each step, at most $2^{W(n)}$ reachable states each perform two $O(1)$ bitwise transitions (Keep / Remove). Reconstruction takes $O(E)$. |
| **Space (Frontier DP)** | $O(E \cdot 2^{W(n)})$ | Storing parent receipts across all $E$ steps for exact `(row, col)` reconstruction uses at most $O(E \cdot 2^{W(n)})$ entries (if only the minimum count were needed without reconstruction, rolling tables would reduce space to $O(2^{W(n)})$). |
| **Independent Verifier** | Time $O(n^3)$, Space $O(n^2)$ | Builds $(n + 1) \times (n + 1)$ horizontal and vertical prefix-sum tables in $O(n^2)$, then checks all $S(n) = \Theta(n^3)$ squares in $O(1)$ each. |

### Empirical Frontier Reduction (Recorded Run)

Because only valid reachable frontier bitmasks are stored in the sparse DP dictionary, actual peak state counts are drastically smaller than both naive subset DP ($2^{S(n)}$) and the theoretical frontier upper bound ($2^{W(n)}$):

| $n$ | Toothpicks $E$ | Total Squares $S(n)$ | Naive Subset States $2^{S(n)}$ | Max Frontier $W(n)$ | Actual Peak DP States | Min Removed | Runtime |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | 4 | 1 | $2$ | 1 | **2** | 1 | 0.03 ms |
| 2 | 12 | 5 | $32$ | 3 | **8** | 3 | 0.04 ms |
| 3 | 24 | 14 | $16{,}384$ | 8 | **64** | 6 | 0.22 ms |
| 4 | 40 | 30 | $1.07 \times 10^9$ | 16 | **1,002** | 9 | 5.15 ms |
| 5 | 60 | 55 | $3.60 \times 10^{16}$ | 28 | **23,540** | 14 | 149.48 ms |
