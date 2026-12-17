"""Futoshiki Blitz solver.

Bitmask domains with queue-driven propagation: a cell fixed to one value
removes that value from its row/column peers, and every inequality
a < b trims b to values above min(a) and a to values below max(b).
After propagation reaches a fixed point, branch on the open cell with
the fewest remaining values (MRV), trying values smallest first.
"""

import os
import sys

# Popcount for every mask a domain can hold (values 1..8 -> bits 0..7).
POPCOUNT = [bin(m).count("1") for m in range(256)]
# BELOW[v]: bits for values strictly under v. ABOVE[v]: bits over v.
BELOW = [0] + [(1 << (v - 1)) - 1 for v in range(1, 10)]
ABOVE = [0xFF ^ ((1 << v) - 1) for v in range(10)]


def build_peers(n):
    """Row/column peers of every cell, flattened row-major, cached by n."""
    peers = []
    for r in range(n):
        for c in range(n):
            cells = [r * n + cc for cc in range(n) if cc != c]
            cells += [rr * n + c for rr in range(n) if rr != r]
            peers.append(tuple(cells))
    return peers


PEERS = {n: build_peers(n) for n in range(4, 9)}
FULL = {n: (1 << n) - 1 for n in range(4, 9)}


def propagate(dom, peers, ineq, stack):
    """Shrink domains in place until fixed point. False on contradiction.

    dom[i] is the bitmask of values cell i can still take. ineq[i] holds
    (other, i_is_smaller) pairs. stack seeds the cells that just changed.
    """
    popcount = POPCOUNT
    below = BELOW
    above = ABOVE
    while stack:
        i = stack.pop()
        mask = dom[i]
        if mask == 0:
            return False
        if popcount[mask] == 1:
            # Fixed cell: its value leaves every peer in the row/column.
            for p in peers[i]:
                pm = dom[p]
                if pm & mask:
                    pm &= ~mask
                    if pm == 0:
                        return False
                    dom[p] = pm
                    stack.append(p)
        for other, i_is_smaller in ineq[i]:
            om = dom[other]
            if i_is_smaller:
                # i < other, so other must sit above i's smallest value.
                trimmed = om & above[(mask & -mask).bit_length()]
            else:
                # other < i, so other must sit below i's largest value.
                trimmed = om & below[mask.bit_length()]
            if trimmed != om:
                if trimmed == 0:
                    return False
                dom[other] = trimmed
                stack.append(other)
    return True


def search(dom, peers, ineq):
    """MRV backtracking over propagated domains; returns dom or None."""
    popcount = POPCOUNT
    best = -1
    best_size = 9
    for i, mask in enumerate(dom):
        size = popcount[mask]
        if 1 < size < best_size:
            best = i
            best_size = size
            if size == 2:
                break
    if best < 0:
        return dom
    mask = dom[best]
    while mask:
        bit = mask & -mask
        mask ^= bit
        trial = dom[:]
        trial[best] = bit
        if propagate(trial, peers, ineq, [best]):
            solved = search(trial, peers, ineq)
            if solved is not None:
                return solved
    return None


def solve_one(n, givens, pairs):
    """Solve one puzzle; givens/pairs are flat int slices. Returns rows."""
    peers = PEERS[n]
    ineq = [[] for _ in range(n * n)]
    for a, b in pairs:
        ineq[a].append((b, True))
        ineq[b].append((a, False))
    full = FULL[n]
    dom = [full] * (n * n)
    for i, v in enumerate(givens):
        if v:
            dom[i] = 1 << (v - 1)
    if not propagate(dom, peers, ineq, list(range(n * n))):
        raise ValueError("puzzle has no solution")
    solved = search(dom, peers, ineq)
    if solved is None:
        raise ValueError("puzzle has no solution")
    values = [mask.bit_length() for mask in solved]
    return [values[r * n:(r + 1) * n] for r in range(n)]


def solve_batch(data):
    """Parse the whole input text and render every solved grid."""
    nums = list(map(int, data.split()))
    if not nums:
        return ""
    pos = 1
    out_lines = []
    for _ in range(nums[0]):
        n, k = nums[pos], nums[pos + 1]
        pos += 2
        givens = nums[pos:pos + n * n]
        pos += n * n
        pairs = []
        for _ in range(k):
            r1, c1, r2, c2 = nums[pos:pos + 4]
            pos += 4
            pairs.append((r1 * n + c1, r2 * n + c2))
        for row in solve_one(n, givens, pairs):
            out_lines.append(" ".join(map(str, row)))
    return "\n".join(out_lines) + "\n"


def main():
    in_dir = os.environ.get("MAKEFUN_INPUT_DIR", "/input")
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    names = []
    try:
        names = [f for f in os.listdir(in_dir) if f.endswith(".in")]
    except OSError:
        names = []
    if names:
        name = sorted(names)[0]
        with open(os.path.join(in_dir, name), "r", encoding="utf-8") as fh:
            data = fh.read()
        answer = solve_batch(data)
        os.makedirs(out_dir, exist_ok=True)
        out_name = name[:-3] + ".out"
        with open(os.path.join(out_dir, out_name), "w", encoding="utf-8") as fh:
            fh.write(answer)
    else:
        sys.stdout.write(solve_batch(sys.stdin.read()))


if __name__ == "__main__":
    main()
