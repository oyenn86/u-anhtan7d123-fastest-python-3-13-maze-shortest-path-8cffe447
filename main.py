"""Fastest Python 3.13 maze shortest-path solver (make.fun entry).

Reads one test file holding one or more grid mazes separated by a blank
line and writes, per maze, the number of moves in a shortest 4-directional
path from S to E, or -1 when E is unreachable.

In grading the input is the single file in /input and the answers go to
/output/<id>.out; with no /input present it reads stdin and writes stdout
instead (handy for a quick local check).

Two exact breadth-first searches share the work, picked per maze:

* Bidirectional BFS over a padded byte grid, expanding the smaller
  frontier one level at a time.  The first time a generated cell is
  already visited from the other side, the answer is
  level_a + level_b: before that expansion the two visited sets are
  disjoint, so any S-E path is longer than level_a + level_b - 1, and
  the meeting cell gives a path of exactly level_a + level_b.  No
  distance arrays are needed.  This is the workhorse for corridor,
  perfect-maze and dense mazes, and it ends at once when one side is
  enclosed (its frontier dies).

* Bitset BFS over one big integer (one bit per cell, wall rows padded
  on top and bottom, the newline column acting as a wall so shifts
  never wrap a row).  A whole frontier level is a handful of C-speed
  big-int shifts/ands, which wins on large open, lattice, room and
  sparse-random mazes where the frontier is wide and the path is about
  the Manhattan distance.  It is only started when the maze is large,
  not too dense and the Manhattan distance is moderate, and it bails
  out to the bidirectional search if the frontier stays narrow (a
  corridor in disguise) or the path runs far past the Manhattan bound.
"""

import os
import sys

# bytes.translate table: open cells ('.', 'S', 'E') -> '1', else '0',
# so int(translated, 2) is the open-cell bitmask of a padded grid.
_TAB = bytearray(b"0" * 256)
_TAB[46] = 49  # '.'
_TAB[83] = 49  # 'S'
_TAB[69] = 49  # 'E'
_TAB = bytes(_TAB)


def _bidir(block, w, s, e):
    """Bidirectional level BFS.  s/e are offsets into block."""
    st = w + 1
    g = bytearray(b"#" * w + b"\n" + block + b"\n" + b"#" * w)
    s += st
    e += st
    g[s] = 1
    g[e] = 2
    fa = [s]
    fb = [e]
    la = 0
    lb = 0
    while fa and fb:
        if len(fa) <= len(fb):
            la += 1
            nxt = []
            ap = nxt.append
            for pos in fa:
                nb = pos - 1
                c = g[nb]
                if c == 46:
                    g[nb] = 1
                    ap(nb)
                elif c == 2:
                    return la + lb
                nb = pos + 1
                c = g[nb]
                if c == 46:
                    g[nb] = 1
                    ap(nb)
                elif c == 2:
                    return la + lb
                nb = pos - st
                c = g[nb]
                if c == 46:
                    g[nb] = 1
                    ap(nb)
                elif c == 2:
                    return la + lb
                nb = pos + st
                c = g[nb]
                if c == 46:
                    g[nb] = 1
                    ap(nb)
                elif c == 2:
                    return la + lb
            fa = nxt
        else:
            lb += 1
            nxt = []
            ap = nxt.append
            for pos in fb:
                nb = pos - 1
                c = g[nb]
                if c == 46:
                    g[nb] = 2
                    ap(nb)
                elif c == 1:
                    return la + lb
                nb = pos + 1
                c = g[nb]
                if c == 46:
                    g[nb] = 2
                    ap(nb)
                elif c == 1:
                    return la + lb
                nb = pos - st
                c = g[nb]
                if c == 46:
                    g[nb] = 2
                    ap(nb)
                elif c == 1:
                    return la + lb
                nb = pos + st
                c = g[nb]
                if c == 46:
                    g[nb] = 2
                    ap(nb)
                elif c == 1:
                    return la + lb
            fb = nxt
    return -1


def _bitset(block, w, s, e, manh):
    """Bitset level BFS; returns None to ask for the bidirectional search."""
    st = w + 1
    padded = b"#" * w + b"\n" + block + b"\n" + b"#" * w
    n = len(padded)
    unvis = int(padded.translate(_TAB), 2)
    frontier = 1 << (n - 1 - (s + st))
    target = 1 << (n - 1 - (e + st))
    unvis ^= frontier
    dist = 0
    cap = manh + 600
    if cap < 900:
        cap = 900
    while frontier:
        dist += 1
        frontier = (
            (frontier << 1) | (frontier >> 1) | (frontier << st) | (frontier >> st)
        ) & unvis
        if dist >= manh and frontier & target:
            return dist
        if not frontier:
            return -1
        unvis ^= frontier
        # A frontier that stays narrow means a corridor, where expanding
        # whole-grid bitsets level by level is the slow way round.
        if dist == 64 or (dist & 255) == 0:
            if dist < manh and frontier.bit_count() < 10:
                return None
            if dist >= cap:
                return None
    return -1


def solve(block):
    """Shortest S->E moves for one maze block (rows joined by '\\n')."""
    nl = block.find(b"\n")
    w = len(block) if nl < 0 else nl
    h = (len(block) + 1) // (w + 1)
    s = block.find(83)
    e = block.find(69)
    st = w + 1
    manh = abs(s // st - e // st) + abs(s % st - e % st)
    if manh == 1:
        return 1
    cells = w * h
    if cells >= 4000 and manh <= 1500:
        walls = block.count(35)
        if walls == 0:
            return manh
        if walls * 100 <= cells * 42:
            ans = _bitset(block, w, s, e, manh)
            if ans is not None:
                return ans
    return _bidir(block, w, s, e)


def main():
    try:
        names = [name for name in os.listdir("/input") if name.endswith(".in")]
    except OSError:
        names = []
    if names:
        name = names[0]
        with open("/input/" + name, "rb") as fh:
            data = fh.read()
    else:
        name = None
        data = sys.stdin.buffer.read()
    answers = [str(solve(block)) for block in data.rstrip(b"\n").split(b"\n\n")]
    out = ("\n".join(answers) + "\n").encode()
    if name is not None:
        with open("/output/" + name[:-3] + ".out", "wb") as fh:
            fh.write(out)
    else:
        sys.stdout.buffer.write(out)


if __name__ == "__main__":
    main()
