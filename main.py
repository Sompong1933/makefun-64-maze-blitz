#!/usr/bin/env python3
"""64-Maze Blitz: fastest Python maze solver.

Reads a batch of 2D grid mazes and prints the minimum 4-directional
step count from 'S' to 'E' per maze, or -1 when unreachable.

Two input modes (the grader uses file mode; the public sample uses stdin):
  * File mode: if /input exists and holds *.in files, every /input/<id>.in
    is solved and the answers are written to /output/<id>.out
    (one answer per line, in maze order).
  * Stdin mode: otherwise the batch is read from stdin and the answers
    are printed to stdout, one per line.

Method: whole-grid bit-parallel BFS.  The grid is a single Python int;
each layer expands the frontier with four big-int shifts (left, right,
up, down), masked by the open cells and the not-yet-visited cells.  One
layer costs a handful of C-level bigint ops however wide the grid is,
so open mazes are solved in a few microseconds per layer.  When the
frontier stays tiny for several layers in a row (a long narrow corridor,
where layer-by-layer bitset BFS would need one layer per cell), the
solver hands over to a flat padded-grid deque BFS seeded with the
current frontier, which walks corridors in O(cells).  Single process,
no threads: total CPU time is what is ranked.
"""

import os
import sys

WALL = 35   # ord('#')
START = 83  # ord('S')
EXIT = 69   # ord('E')

# bytes.translate table: '#' -> 1 (blocked), everything else -> 0 (open).
_BLOCK_TAB = bytes(1 if i == WALL else 0 for i in range(256))


def _deque_finish(R, C, rows, visited, front, dist, e_bit):
    """Continue a bitset BFS from ``front`` (cells at distance ``dist``)
    with a flat padded-grid deque BFS.  Returns the distance to E or -1."""
    W = C + 2
    grid = bytearray(b'\x01' * ((R + 2) * W))
    for r in range(R):
        base = (r + 1) * W + 1
        grid[base:base + C] = rows[r].translate(_BLOCK_TAB)
    # Mark every already-visited cell as blocked, so the deque BFS never
    # re-enters it (the frontier cells themselves are the queue seeds).
    row_mask = (1 << C) - 1
    v = visited
    r = 0
    while v:
        row_bits = v & row_mask
        while row_bits:
            b = row_bits & -row_bits
            c = b.bit_length() - 1
            grid[(r + 1) * W + 1 + c] = 1
            row_bits ^= b
        v >>= C
        r += 1
    target = (e_bit // C + 1) * W + (e_bit % C) + 1
    grid[target] = 0  # E is open and unvisited by construction; be explicit
    q = []
    f = front
    while f:
        b = f & -f
        p = b.bit_length() - 1
        q.append((p // C + 1) * W + (p % C) + 1)
        f ^= b
    head = 0
    d = dist
    while head < len(q):
        end = len(q)
        d += 1
        while head < end:
            p = q[head]
            head += 1
            for nb in (p - 1, p + 1, p - W, p + W):
                if not grid[nb]:
                    if nb == target:
                        return d
                    grid[nb] = 1
                    q.append(nb)
    return -1


def _solve_one(R, C, rows):
    """rows: list of R bytes objects, each C chars.  Returns min steps or -1."""
    # --- build the whole-grid open mask + locate S and E ------------------
    open_mask = 0
    s_bit = -1
    e_bit = -1
    full_row = (1 << C) - 1
    for r in range(R):
        row = rows[r]
        m = full_row
        i = row.find(WALL)
        while i >= 0:
            m &= ~(1 << i)
            i = row.find(WALL, i + 1)
        si = row.find(START)
        if si >= 0:
            s_bit = r * C + si
        ei = row.find(EXIT)
        if ei >= 0:
            e_bit = r * C + ei
        open_mask |= m << (r * C)
    if s_bit < 0 or e_bit < 0:
        return -1
    if s_bit == e_bit:
        return 0

    n = R * C
    full = (1 << n) - 1
    # Column masks: bit p is set when its column is 0 / C-1.
    col0 = full // full_row  # bits at c == 0, every row (n is a multiple of C)
    not_first = full ^ col0            # c != 0
    not_last = full ^ (col0 << (C - 1))  # c != C-1

    ebit = 1 << e_bit
    front = 1 << s_bit
    visited = front
    dist = 0
    sparse = 0  # consecutive layers with a tiny frontier
    while True:
        if front & ebit:
            return dist
        avail = open_mask & ~visited
        nxt = (((front << 1) & not_first) | ((front >> 1) & not_last)
               | (front << C) | (front >> C)) & avail
        if not nxt:
            return -1
        dist += 1
        visited |= nxt
        front = nxt
        if front & ebit:
            return dist
        # Corridor watch: a frontier of <= 4 cells that stays tiny means
        # the search is crawling one cell at a time; hand over to the
        # flat deque BFS, which walks corridors in O(cells).
        if front.bit_count() <= 4:
            sparse += 1
            if sparse >= 8:
                return _deque_finish(R, C, rows, visited, front, dist, e_bit)
        else:
            sparse = 0


def solve_batch(data):
    """Parse one batch (T mazes) from bytes; return a list of answer strings."""
    toks = data.split()
    if not toks:
        return []
    t = int(toks[0])
    pos = 1
    out = []
    for _ in range(t):
        R = int(toks[pos])
        C = int(toks[pos + 1])
        pos += 2
        out.append(str(_solve_one(R, C, toks[pos:pos + R])))
        pos += R
    return out


def main():
    in_dir = '/input'
    if os.path.isdir(in_dir):
        names = sorted(fn for fn in os.listdir(in_dir) if fn.endswith('.in'))
        if names:
            out_dir = '/output'
            os.makedirs(out_dir, exist_ok=True)
            for fn in names:
                with open(os.path.join(in_dir, fn), 'rb') as fh:
                    data = fh.read()
                answers = solve_batch(data)
                with open(os.path.join(out_dir, fn[:-3] + '.out'), 'w') as fh:
                    fh.write('\n'.join(answers))
                    if answers:
                        fh.write('\n')
            return
    data = sys.stdin.buffer.read()
    answers = solve_batch(data)
    sys.stdout.write('\n'.join(answers))
    if answers:
        sys.stdout.write('\n')


if __name__ == '__main__':
    main()
