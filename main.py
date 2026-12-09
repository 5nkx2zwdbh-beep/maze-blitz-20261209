#!/usr/bin/env python3
"""64-Maze Blitz solver.

Reads a batch of mazes from /input/<id>.in and writes one answer per
maze to /output/<id>.out: the fewest 4-directional steps from S to E,
or -1 when E is unreachable.

Each maze becomes one big integer bitmask of its open cells, and the
breadth-first frontier expands with a handful of shifts and ANDs per
step, so the C big-integer code does the per-cell work instead of a
Python loop over every cell. Column masks stop the left and right
shifts from wrapping around the grid edges. Standard library only,
deterministic, no network.
"""

import os
import sys

# '#' becomes the bit 0; every open cell ('.', 'S', 'E') becomes 1.
_TO_BITS = bytes.maketrans(b"#.", b"01")


def maze_distance(rows, row_count, col_count):
    """Fewest steps from S to E in one maze, or -1 if unreachable."""
    grid = b"".join(rows)
    total = row_count * col_count
    start = grid.index(83)  # 'S'
    goal = grid.index(69)  # 'E'
    bits = grid.translate(_TO_BITS).replace(b"S", b"1").replace(b"E", b"1")
    open_mask = int(bits, 2) if total else 0
    # Bit i of the mask (counting from the left of the bit string) sits
    # at position total-1-i in the integer, so moving one cell right
    # in the grid is a right shift of one, and one row down is a right
    # shift of col_count. The two column masks clear the cells whose
    # sideways step would wrap to the neighbouring row.
    first_col = 0
    last_col = 0
    for r in range(row_count):
        first_col |= 1 << (total - 1 - r * col_count)
        last_col |= 1 << (total - 1 - (r * col_count + col_count - 1))
    not_first = ~first_col
    not_last = ~last_col
    goal_bit = 1 << (total - 1 - goal)
    frontier = 1 << (total - 1 - start)
    visited = frontier
    steps = 0
    while frontier:
        steps += 1
        frontier = (
            ((frontier & not_last) >> 1)
            | ((frontier & not_first) << 1)
            | (frontier >> col_count)
            | (frontier << col_count)
        ) & open_mask & ~visited
        if frontier & goal_bit:
            return steps
        visited |= frontier
    return -1


def solve(data):
    """Return the answer lines for one batch given as raw bytes."""
    lines = data.split(b"\n")
    if not lines or not lines[0].strip():
        return []
    batch = int(lines[0])
    answers = []
    pos = 1
    for _ in range(batch):
        header = lines[pos].split()
        pos += 1
        row_count, col_count = int(header[0]), int(header[1])
        rows = lines[pos:pos + row_count]
        pos += row_count
        answers.append(maze_distance(rows, row_count, col_count))
    return answers


def main():
    in_dir = os.environ.get("MAKEFUN_INPUT_DIR", "/input")
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    names = []
    if os.path.isdir(in_dir):
        names = sorted(name for name in os.listdir(in_dir) if name.endswith(".in"))
    if not names:
        # Local sample mode only; in grading /input always holds the batch.
        answers = solve(sys.stdin.buffer.read())
        sys.stdout.write("".join(f"{value}\n" for value in answers))
        return
    os.makedirs(out_dir, exist_ok=True)
    for name in names:
        with open(os.path.join(in_dir, name), "rb") as handle:
            answers = solve(handle.read())
        out_path = os.path.join(out_dir, name[:-3] + ".out")
        with open(out_path, "w", encoding="ascii") as handle:
            handle.write("".join(f"{value}\n" for value in answers))


if __name__ == "__main__":
    main()
