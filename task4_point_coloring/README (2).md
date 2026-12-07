# Task 8, Question 4 — Balanced Point Coloring

This Python program assigns black (`B`) or white (`W`) to each point so that the two color counts differ by at most one on every horizontal and vertical line. Points with the same `y` share a row, and points with the same `x` share a column. The program returns the first valid coloring it finds and prints the colors in input order.

## Requirements

- Python 3.9 or later
- The script uses only the Python standard library.

## Run the program

Run these commands from the folder containing `point_coloring_binary (2).py`. If your system uses `python` for Python 3, you can substitute it for `python3`.

### Enter your own points

```bash
python "point_coloring_binary (2).py"
```

Enter a nonnegative number of points, then enter each distinct point as two space-separated integers. For example, a square with four points gives the following input and output.

```text
Number of points (n): 4
Point 1 (x y): 0 0
Point 2 (x y): 1 0
Point 3 (x y): 0 1
Point 4 (x y): 1 1
Your points
n = 4
Points in input order
  (0, 0)  (1, 0)  (0, 1)  (1, 1)
Colors in input order
  W B B W
Line counts (B/W)
  y=0 1/1   y=1 1/1
  x=0 1/1   x=1 1/1
Balance check: PASS
```

For example, `y=0 1/1` means the row at `y=0` contains one black point and one white point.

### Run the built-in test demos

```bash
python "point_coloring_binary (2).py" --demo
python "point_coloring_binary (2).py" --demo 2
```

The first command runs all three demos. Pass `1`, `2`, or `3` to run the three-point L, the four-point square, or the 16-point assignment grid individually.

### Read points from a file

Create a file named `points.txt` with the number of points on the first line and one `x y` pair on each following line.

```text
4
0 0
1 0
0 1
1 1
```

```bash
python "point_coloring_binary (2).py" points.txt
```
