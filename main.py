# Exact 0/1 knapsack solver.
#
# Reads a batch of cases from a file and writes one answer line per case
# to a file.  The grader mounts the batch at /input/<id>.in and expects the
# answers at /output/<id>.out; standard input is closed and standard
# output is not read, so this program never prints answers.
#
# Input: first line T, then per case a line "N W" followed by N lines
# "weight value".  Output: one line per case, the maximum total value of
# a subset of the items whose total weight is at most W.
#
# Every case is guaranteed to meet at least one of four bounds (n counts
# the usable items, weight at most W):
#   (1) n * W <= 2,000,000            -> DP over capacities
#   (2) n * total usable value <= 2,000,000 -> DP over values
#   (3) n <= 30                       -> meet in the middle
#   (4) total usable weight <= W      -> every usable item fits
# This solver picks the cheapest exact method per case.
#
# Speed notes: ranking is by CPU time, so the inner DP loops are plain
# reverse loops over lists (benchmarked locally as the fastest shape on
# every case size, ahead of C-level map/slice updates, which pay a fresh
# list copy per item), parsing reads the whole file at once, and there is
# no sleeping, no threads and no multiprocessing anywhere.

import os
import sys
from bisect import bisect_right

# A case only ever needs a DP when one of these products is small.
DP_LIMIT = 2_000_000

# Larger than any weight sum the bounds allow (20000 items * 1e12).
INF = 10 ** 30


def solve_capacity(items, cap):
    """Max value with total weight at most cap; dp[c] is the best value
    using capacity c.  The update walks capacities downward so each item
    is used at most once.  Benchmarked locally against a C-level
    map/max slice update and a list-comprehension update: the plain
    reverse loop below was fastest on every shape (W=60 with n=20000,
    W=650 with n=100, W=8000 with n=150), because the slice versions
    pay a fresh list copy per item; the loop allocates nothing."""
    dp = [0] * (cap + 1)
    for w, v in items:
        for c in range(cap, w - 1, -1):
            nxt = dp[c - w] + v
            if nxt > dp[c]:
                dp[c] = nxt
    return dp[cap]


def solve_values(items, cap, total_value):
    """Min weight to reach each exact value; dp[u] is the lightest weight
    achieving total value u.  Same plain reverse loop as solve_capacity
    (also benchmarked fastest here), then the answer is the largest
    value reachable within the capacity."""
    dp = [INF] * (total_value + 1)
    dp[0] = 0
    for w, v in items:
        for u in range(total_value, v - 1, -1):
            nxt = dp[u - v] + w
            if nxt < dp[u]:
                dp[u] = nxt
    for value in range(total_value, -1, -1):
        if dp[value] <= cap:
            return value
    return 0


def _subsets(part):
    """All (weight, value) pairs of a half, built by doubling."""
    pairs = [(0, 0)]
    for w, v in part:
        pairs += [(pw + w, pv + v) for pw, pv in pairs]
    return pairs


def _pareto(pairs):
    """Keep only pairs no other pair beats: sorted by weight, the values
    strictly increase, so each kept pair is the best value at its weight
    or lighter."""
    pairs.sort()
    kept = []
    best = -1
    for w, v in pairs:
        if v > best:
            best = v
            kept.append((w, v))
    return kept


def solve_mitm(items, cap):
    """Meet in the middle: split the items, enumerate both halves,
    prune each half to its Pareto frontier, then match every left pair
    with the heaviest right pair that still fits, by binary search."""
    half = len(items) // 2
    left = _pareto(_subsets(items[:half]))
    right = _pareto(_subsets(items[half:]))
    right_weights = [w for w, _ in right]
    right_values = [v for _, v in right]
    best = 0
    for w, v in left:
        room = cap - w
        if room < 0:
            continue
        i = bisect_right(right_weights, room) - 1
        if i >= 0:
            total = v + right_values[i]
            if total > best:
                best = total
    return best


def solve_frontier(items, cap):
    """Exact fallback: keep the Pareto frontier of (weight, value) pairs
    and extend it item by item.  Only used if a case met none of the four
    bounds, which the competition guarantees never happens."""
    frontier = [(0, 0)]
    for w, v in items:
        grown = [(fw + w, fv + v) for fw, fv in frontier if fw + w <= cap]
        merged = sorted(frontier + grown)
        frontier = []
        best = -1
        for fw, fv in merged:
            if fv > best:
                best = fv
                frontier.append((fw, fv))
    return frontier[-1][1]


def solve_case(items, cap):
    """items: usable (weight, value) pairs, weight <= cap and value > 0.
    Returns the exact optimal total value."""
    n = len(items)
    if n == 0 or cap <= 0:
        return 0
    total_weight = 0
    total_value = 0
    for w, v in items:
        total_weight += w
        total_value += v
    if total_weight <= cap:
        return total_value
    cost_cap = n * cap
    cost_val = n * total_value
    if n <= 30:
        # Enumerating 2 ** (n / 2) subsets per half, priced in rough
        # DP-cell units; meet in the middle wins when both DPs are big.
        cost_mitm = (1 << (n // 2 + 1)) * 8
        if cost_mitm < cost_cap and cost_mitm < cost_val:
            return solve_mitm(items, cap)
    if cost_cap <= DP_LIMIT or cost_val <= DP_LIMIT:
        if cost_cap <= cost_val:
            return solve_capacity(items, cap)
        return solve_values(items, cap, total_value)
    if n <= 30:
        return solve_mitm(items, cap)
    return solve_frontier(items, cap)


def main():
    if len(sys.argv) >= 3:
        in_path, out_path = sys.argv[1], sys.argv[2]
    else:
        names = [name for name in os.listdir("/input") if name.endswith(".in")]
        if not names:
            names = os.listdir("/input")
        name = names[0]
        in_path = os.path.join("/input", name)
        out_path = os.path.join("/output", name[:-3] + ".out")
        os.makedirs("/output", exist_ok=True)
    with open(in_path, "rb") as handle:
        numbers = list(map(int, handle.read().split()))
    pos = 0
    cases = numbers[pos]
    pos += 1
    answers = []
    for _ in range(cases):
        n, cap = numbers[pos], numbers[pos + 1]
        pos += 2
        # Items heavier than the capacity can never be used, and an item
        # worth 0 never raises the answer, so both are dropped up front.
        # Dropping them also shrinks n, which is what the four bounds
        # count, and keeps the per-case sums exact.
        items = []
        for _ in range(n):
            w, v = numbers[pos], numbers[pos + 1]
            pos += 2
            if w <= cap and v > 0:
                items.append((w, v))
        answers.append(str(solve_case(items, cap)))
    with open(out_path, "w") as handle:
        handle.write("\n".join(answers))
        handle.write("\n")


if __name__ == "__main__":
    main()
