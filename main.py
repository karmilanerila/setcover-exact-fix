"""Exact minimum set cover for a batch of instances, least CPU time.

Lean decision search: dedupe and drop dominated subsets, relabel
elements by degree ascending (the lowest uncovered bit is then a
cheap branch element), lower bound from subset sizes and packing,
greedy upper bound, then test k = lb, lb+1, ... with a DFS that
branches on the lowest uncovered element, prunes with the packing
and size-prefix bounds, filters doomed children in the parent, and
memoises failed states. All subsets are Python int bitmasks.
"""
import os
import sys


def solve_instance(masks_in, U):
    full = (1 << U) - 1
    seen = set()
    masks = []
    union = 0
    for m in masks_in:
        if m and m not in seen:
            seen.add(m)
            masks.append(m)
            union |= m
    if union != full:
        return -1
    if full in seen:
        return 1
    masks.sort(key=int.bit_count, reverse=True)
    keep = []
    for m in masks:
        for k in keep:
            if m | k == k:
                break
        else:
            keep.append(m)
    masks = keep
    elem_sets = [[] for _ in range(U)]
    for i, m in enumerate(masks):
        mm = m
        while mm:
            b = mm & -mm
            elem_sets[b.bit_length() - 1].append(i)
            mm ^= b
    order = sorted(range(U), key=lambda e: len(elem_sets[e]))
    remap = [0] * U
    for new, old in enumerate(order):
        remap[old] = new
    new_masks = []
    for m in masks:
        r = 0
        while m:
            b = m & -m
            r |= 1 << remap[b.bit_length() - 1]
            m ^= b
        new_masks.append(r)
    masks = new_masks
    elem_sets = [elem_sets[old] for old in order]
    conflict = [0] * U
    for e in range(U):
        c = 0
        for i in elem_sets[e]:
            c |= masks[i]
        conflict[e] = c
    elem_cands = [[masks[i] for i in elem_sets[e]] for e in range(U)]
    pref = [0]
    for m in masks:
        pref.append(pref[-1] + m.bit_count())
    lb = 0
    while pref[lb] < U:
        lb += 1
    rem = full
    pack = 0
    while rem:
        b = rem & -rem
        pack += 1
        rem &= ~conflict[b.bit_length() - 1]
    if pack > lb:
        lb = pack
    unc = full
    ub = 0
    while unc:
        best = 0
        bg = 0
        for m in masks:
            g = (m & unc).bit_count()
            if g > bg:
                bg = g
                best = m
        unc &= ~best
        ub += 1
    if ub == lb:
        return ub
    failed = {}

    def dfs(uncovered, r, cnt):
        if not uncovered:
            return True
        if r == 0 or cnt > pref[r]:
            return False
        if r == 1:
            for m in masks:
                if m & uncovered == uncovered:
                    return True
            return False
        prev = failed.get(uncovered)
        if prev is not None and prev >= r:
            return False
        rem = uncovered
        pack = 0
        while rem:
            b = rem & -rem
            pack += 1
            if pack > r:
                failed[uncovered] = r
                return False
            rem &= ~conflict[b.bit_length() - 1]
        e = (uncovered & -uncovered).bit_length() - 1
        cand = [m & uncovered for m in elem_cands[e]]
        cand.sort(key=int.bit_count, reverse=True)
        cand = list(dict.fromkeys(cand))
        if r >= 3:  # measured: dominance from r=3 cuts ~14% vs r>=6
            kept = []
            for g in cand:
                for k in kept:
                    if g | k == k:
                        break
                else:
                    kept.append(g)
            cand = kept
        cap = pref[r - 1]
        for g in cand:
            child = uncovered & ~g
            ccnt = cnt - g.bit_count()
            if ccnt > cap:
                continue
            if dfs(child, r - 1, ccnt):
                return True
        prev = failed.get(uncovered)
        if prev is None or r > prev:
            failed[uncovered] = r
        return False

    for k in range(lb, ub):
        if dfs(full, k, U):
            return k
    return ub


def solve_all(data):
    nums = list(map(int, data.split()))
    if not nums:
        return b""
    answers = []
    i = 1
    for _ in range(nums[0]):
        U = nums[i]
        M = nums[i + 1]
        i += 2
        masks = []
        for _ in range(M):
            k = nums[i]
            i += 1
            m = 0
            for e in nums[i:i + k]:
                m |= 1 << e
            i += k
            masks.append(m)
        answers.append(solve_instance(masks, U))
    return ("\n".join(map(str, answers)) + "\n").encode()


def main():
    idir = os.environ.get("MAKEFUN_INPUT_DIR") or (
        "/input" if os.path.isdir("/input") else None)
    if idir:
        names = [n for n in os.listdir(idir) if n.endswith(".in")]
        name = names[0]
        with open(os.path.join(idir, name), "rb") as f:
            out = solve_all(f.read())
        odir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
        with open(os.path.join(odir, name[:-3] + ".out"), "wb") as f:
            f.write(out)
    else:
        sys.stdout.buffer.write(solve_all(sys.stdin.buffer.read()))


if __name__ == "__main__":
    main()
