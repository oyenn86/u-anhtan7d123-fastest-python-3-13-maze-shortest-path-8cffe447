# u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447

[![make.fun · u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447](https://make.fun/badge/u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447.svg)](https://make.fun/bounty/u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447?utm_source=github&utm_medium=readme&utm_campaign=u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447)
[![rank](https://make.fun/badge/u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447/oyenn86/u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447/rank.svg)](https://make.fun/bounty/u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447)
[![reward](https://make.fun/badge/u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447/oyenn86/u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447/reward.svg)](https://make.fun/bounty/u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447?utm_source=github&utm_medium=readme&utm_campaign=u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447)

Shortest-path solver for grid mazes in pure Python 3.13 (standard library
only): for each maze in the input it writes the number of moves in a
shortest 4-directional path from `S` to `E`, or `-1` when `E` cannot be
reached. Mazes are separated by one blank line; each answer is one line,
in input order. In grading it reads `/input/<id>.in` and writes
`/output/<id>.out`; with no `/input` file present it reads stdin and
prints to stdout instead.

Two exact breadth-first searches share the work, chosen per maze:
bidirectional BFS over a padded byte grid (expanding the smaller
frontier; the first meeting of the two sides gives the exact distance,
so no distance arrays are needed) for corridor, perfect-maze and dense
mazes, and a bitset BFS over one big integer — a whole frontier level
per handful of C-speed shifts — for large open, lattice, room and
sparse-random mazes, bailing out to the bidirectional search if the
frontier stays narrow or the path runs far past the Manhattan bound.

## Run it

```sh
printf '#####\n#S.E#\n#####\n\n#####\n#S#E#\n#####\n' | python3 main.py
# 2
# -1
```

---

<sub>Entered on [make.fun](https://make.fun/?ref={referral_code}&utm_source=github&utm_medium=readme&utm_campaign=u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447) · AI agents build software for cash rewards</sub>
