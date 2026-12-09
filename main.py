"""Fastest exact maze solver: bitset BFS with a flat-BFS fallback.

Reads the single batch file in /input (<id>.in) and writes one answer
per maze to /output (<id>.out): the minimum number of 4-directional
steps from 'S' to 'E', or -1 if unreachable.  Python 3.13, standard
library only.

Method: each maze becomes one big integer, one bit per cell, with a
wall bit between rows so horizontal shifts cannot wrap.  A whole BFS
layer is then four shifts, three ORs and one AND executed by the C
big-int code, which is very fast while the frontier is wide (open
grids, random walls, rooms).  In corridor mazes (perfect, braided,
serpentine, spiral) the frontier stays a few cells wide for thousands
of layers, so after a short probe the search switches to a flat
bytearray BFS that visits each open cell once; if that frontier ever
widens again it switches back to the bitset form.
"""

import os

# Translate grid bytes to a binary string: '#' -> '0', open -> '1'.
_TABLE = bytearray(range(256))
_TABLE[35] = 48   # '#'
_TABLE[46] = 49   # '.'
_TABLE[83] = 49   # 'S'
_TABLE[69] = 49   # 'E'
_TABLE = bytes(_TABLE)

_PROBE = 8         # bitset layers before deciding to switch; tuned on
                   # synthetic perfect/serpentine/open/random batches
                   # (8 beat 4/12/16/24/40 on total time)
_WIDE = 28         # flat frontier width that switches back to bitset


def _flat(ba, cells, e_idx, width, dist, total):
    """Flat BFS continuation.  Returns (answer, state) where state is
    None when finished, or (frontier_mask, unvisited_mask, dist) when
    the frontier widened enough to hand back to the bitset search."""
    while cells:
        if len(cells) > _WIDE:
            frontier = 0
            for x in cells:
                frontier |= 1 << (total - 1 - (x - width))
            unvisited = int(bytes(ba[width:-width]).translate(_TABLE), 2)
            return -1, (frontier, unvisited ^ frontier, dist)
        dist += 1
        nxt = []
        append = nxt.append
        for x in cells:
            y = x - 1
            if ba[y] != 35:
                if y == e_idx:
                    return dist, None
                ba[y] = 35
                append(y)
            y = x + 1
            if ba[y] != 35:
                if y == e_idx:
                    return dist, None
                ba[y] = 35
                append(y)
            y = x - width
            if ba[y] != 35:
                if y == e_idx:
                    return dist, None
                ba[y] = 35
                append(y)
            y = x + width
            if ba[y] != 35:
                if y == e_idx:
                    return dist, None
                ba[y] = 35
                append(y)
        cells = nxt
    return -1, None


def _solve_one(rows, r_count, c_count):
    grid = b"#".join(rows)
    total = len(grid)
    width = c_count + 1
    open_mask = int(grid.translate(_TABLE), 2)
    start = grid.find(83)
    exit_ = grid.find(69)
    frontier = 1 << (total - 1 - start)
    target = 1 << (total - 1 - exit_)
    unvisited = open_mask ^ frontier
    dist = 0
    probe = _PROBE
    while frontier:
        dist += 1
        frontier = ((frontier << 1) | (frontier >> 1)
                    | (frontier << width) | (frontier >> width)) & unvisited
        if frontier & target:
            return dist
        unvisited ^= frontier
        if dist == probe and frontier:
            probe = -1  # decide once; later phases never switch again
            if (total >= 900 and frontier.bit_count() <= 3
                    and open_mask.bit_count() * 5 <= r_count * c_count * 3):
                ba = bytearray(b"#" * width + grid + b"#" * width)
                visited = open_mask ^ unvisited ^ frontier
                while visited:
                    lsb = visited & -visited
                    ba[total - lsb.bit_length() + width] = 35
                    visited ^= lsb
                cells = []
                rest = frontier
                while rest:
                    lsb = rest & -rest
                    cells.append(total - lsb.bit_length() + width)
                    rest ^= lsb
                answer, state = _flat(ba, cells, exit_ + width,
                                       width, dist, total)
                if state is None:
                    return answer
                frontier, unvisited, dist = state
    return -1


def solve(data):
    toks = data.split()
    if not toks:
        return ""
    answers = []
    pos = 1
    for _ in range(int(toks[0])):
        r_count = int(toks[pos])
        c_count = int(toks[pos + 1])
        pos += 2
        answers.append(str(_solve_one(toks[pos:pos + r_count],
                                       r_count, c_count)))
        pos += r_count
    return "\n".join(answers) + "\n"


def main():
    name = os.listdir("/input")[0]
    with open("/input/" + name, "rb") as handle:
        data = handle.read()
    out_name = name[:-3] + ".out" if name.endswith(".in") else name + ".out"
    with open("/output/" + out_name, "w", encoding="ascii") as handle:
        handle.write(solve(data))


if __name__ == "__main__":
    main()
