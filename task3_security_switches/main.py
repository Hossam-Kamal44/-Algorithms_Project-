import os
import sys

from solution import simulateToggles, turnOffSwitches


INPUT_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "test_inputs.txt")
TRACE_LIMIT = 5          # print the full move-by-move table only for n <= 5
PREVIEW_LENGTH = 20      # for bigger n, print only the first toggles


def loadInputs(path):
    """Read one n per line, skipping blank lines and # comments."""
    values = []
    with open(path) as file:
        for line in file:
            line = line.strip()
            if line and not line.startswith("#"):
                values.append(int(line))
    return values


def formatState(state):
    return " ".join("ON " if bit else "OFF" for bit in state)


def printTrace(n, toggles):
    """Move-by-move table: which switch was toggled and the row after it."""
    state = [1] * n
    print(f"  {'Move':>5} | {'Toggle':>6} | State (S1 .. S{n})")
    print(f"  {'-' * 5}-+-{'-' * 6}-+-{'-' * (4 * n)}")
    print(f"  {'start':>5} | {'':>6} | {formatState(state)}")
    for move, switch in enumerate(toggles, start=1):
        state[switch - 1] ^= 1
        print(f"  {move:>5} | {'S' + str(switch):>6} | {formatState(state)}")


def runCase(caseNumber, n):
    minMoves, toggles = turnOffSwitches(n)
    finalState = simulateToggles(n, toggles)        # raises if any move is illegal
    formula = 2 ** (n + 1) // 3

    print(f"\nTest case {caseNumber}: n = {n}")
    print(f"  minMoves            : {minMoves}")
    print(f"  formula 2^(n+1)//3  : {formula}  -> {'match' if formula == minMoves else 'MISMATCH'}")
    if len(toggles) <= PREVIEW_LENGTH:
        print(f"  toggles             : {toggles}")
    else:
        print(f"  toggles (first {PREVIEW_LENGTH})  : {toggles[:PREVIEW_LENGTH]} ...")
    print(f"  validator           : every move legal, final state {finalState}"
          if n <= 10 else "  validator           : every move legal, all switches OFF")
    if 0 < n <= TRACE_LIMIT:
        printTrace(n, toggles)


def main():
    print("=" * 55)
    print("EED461 - TASK 3: SECURITY SWITCHES (Decrease and Conquer)")
    print("=" * 55)

    if len(sys.argv) > 1:                # custom demo: python main.py 6
        values = [int(arg) for arg in sys.argv[1:]]
    else:
        values = loadInputs(INPUT_FILE)

    for caseNumber, n in enumerate(values, start=1):
        runCase(caseNumber, n)


if __name__ == "__main__":
    main()