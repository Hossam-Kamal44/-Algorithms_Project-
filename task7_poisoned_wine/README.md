# Task 7: Poisoned Wine

One of 1,000 wine barrels is poisoned. The poison kills exactly 30 days after tasting, and the
feast is 35 days away, so there is one round of tasting and the result is known five days before
the feast. The program builds a testing plan with 10 testers, shows why 8 testers are not enough,
and decodes the result back to the poisoned barrel.

The method is divide and conquer: every barrel ID is written as a 10-bit binary number and tester
*K* tastes every barrel whose bit *K-1* is set. After 30 days the pattern of dead and alive
testers is a 10-bit code that points to exactly one barrel.

## Files

| File | Contents |
| --- | --- |
| `solution.py` | The algorithm: `designWineTests()`, `divideBarrels()`, `decodePoisonedBarrel()`, and `simulateTasting()`. It also holds the constants `BARREL_COUNT = 1000`, `DAYS_FOR_POISON_TO_WORK = 30` and `DAYS_UNTIL_FEAST = 35`. |
| `main.py` | The demo program: capacity and time checks, a summary of the testing schedule, and three random test cases. |

## How to run

Python 3.6 or newer, no external packages:

```
python main.py
```

Run it from the folder that contains both files, because `main.py` imports `solution.py`.

## What the output shows

1. **Capacity check** - 10 testers give 2^10 = 1,024 outcomes for 1,000 barrels (sufficient);
   8 testers give only 2^8 = 256 (not sufficient). The decoder has 1,000 entries.
2. **Time check** - tasting on day 0, results on day 30, feast on day 35.
3. **Testing schedule summary** - how many barrels each tester tastes and the first ten IDs.
4. **Three random test cases** - a barrel is picked at random, the tasting is simulated, the
   dead and alive testers are printed, and the decoder recovers the barrel.

## Example run

From one recorded run (the random cases change every time the program runs):

```
10 testers: True (2^10 = 1024 outcomes for 1000 barrels)
8 testers : False (2^8 = 256 outcomes for 1000 barrels)
Decoder entries with 10 testers: 1000
```

Tester 1 tastes 500 barrels, Tester 2 tastes 500, Tester 3 tastes 500, and Testers 4 to 10 taste
between 489 and 497. In total the schedule holds 4,938 barrel assignments.

Random Case 1 used barrel 307: the result bits were `[1, 1, 0, 0, 1, 1, 0, 0, 1, 0]`, testers
1, 2, 5, 6 and 9 died, and the decoder returned 307.

## Complexity

Time O(NK) and space O(NK), where N is the number of barrels and K the number of testers
(10 bits). For N = 1,000 and K = 10 the whole computation is 10,000 barrel-bit checks and a
decoder of 1,000 entries, so it runs instantly.

`simulateTasting()` is a logical simulation only: it returns dead or alive for each tester
according to the plan. It is not a physical model of the poison.
