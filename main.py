"""Exact 0/1 knapsack solver (pure Python 3.13 standard library).

Reads one batch of cases from a single file in the input directory
(/input/<id>.in, or $KNAPSACK_INPUT_DIR) and writes one answer line per
case to the output directory (/output/<id>.out, or $KNAPSACK_OUTPUT_DIR).
Standard input is closed and standard output is not read, so this program
does all of its I/O through those files.

Input format: first line T, then per case a line "N W", then N lines
"weight value".  Output: T lines, the maximum total value per case.

Method, chosen per case (all exact):
  * drop items heavier than W and items of value 0 (they can never help);
  * if every usable item fits, the answer is the sum of their values;
  * otherwise pick the cheapest exact method for the case:
      - DP over capacities when n*W is smallest (C-speed list
        comprehensions, one vectorised pass per item);
      - DP over values (minimum weight per value) when n*sum(values)
        is smallest;
      - meet-in-the-middle when n <= 34 (subset lists, sort, prune
        dominated pairs, binary search);
      - a dominance-pruned Pareto frontier as a fallback for any case
        meeting none of the above bounds.
"""

import os
from bisect import bisect_right

INF = 1 << 62


def solve_capacity(items, W):
    """0/1 knapsack by DP over capacities.

    dp[c] = best value with total weight exactly <= c (monotone in c).
    Per item, dp[w:] = max(dp[w:], dp[:-w] + v) done as two list
    comprehensions; both are evaluated on the old dp before the
    assignment lands, so each item is used at most once.
    """
    dp = [0] * (W + 1)
    for w, v in items:
        sh = [x + v for x in dp[:W + 1 - w]]
        dp[w:] = [a if a >= b else b for a, b in zip(dp[w:], sh)]
    return dp[W]


def solve_value(items, W, sum_v):
    """0/1 knapsack by DP over values: dp[x] = min weight for value x."""
    dp = [INF] * (sum_v + 1)
    dp[0] = 0
    for w, v in items:
        sh = [x + w for x in dp[:sum_v + 1 - v]]
        dp[v:] = [a if a <= b else b for a, b in zip(dp[v:], sh)]
    best = 0
    for j, d in enumerate(dp):
        if d <= W and j > best:
            best = j
    return best


def solve_mitm(items, W):
    """Meet in the middle: enumerate both halves, prune the left half to
    its non-dominated (weight, value) pairs, binary-search each right
    subset against it.  Exact, including subsets that fill W exactly."""
    n = len(items)
    half = n // 2
    left = [(0, 0)]
    for w, v in items[:half]:
        left += [(a + w, b + v) for a, b in left if a + w <= W]
    left.sort()
    lw = []
    lv = []
    best = -1
    for a, b in left:
        if b > best:
            lw.append(a)
            lv.append(b)
            best = b
    right = [(0, 0)]
    for w, v in items[half:]:
        right += [(a + w, b + v) for a, b in right if a + w <= W]
    ans = 0
    for a, b in right:
        i = bisect_right(lw, W - a) - 1
        if i >= 0:
            t = b + lv[i]
            if t > ans:
                ans = t
    return ans


def solve_pareto(items, W):
    """Dominance-pruned Pareto frontier, built item by item.  Exact
    fallback: the frontier holds every (weight, value) pair no other
    pair beats, so the best value at weight <= W is the answer."""
    front = [(0, 0)]
    for w, v in items:
        cand = [(a + w, b + v) for a, b in front if a + w <= W]
        if not cand:
            continue
        merged = sorted(front + cand)
        pruned = []
        best = -1
        for a, b in merged:
            if pruned and pruned[-1][0] == a:
                if b > pruned[-1][1]:
                    pruned[-1] = (a, b)
                    best = b
                continue
            if b > best:
                pruned.append((a, b))
                best = b
        front = pruned
    return front[-1][1] if front else 0


def solve_case(raw, W):
    """raw: flat list of (weight, value) pairs for one case."""
    items = []
    sum_w = 0
    sum_v = 0
    for w, v in raw:
        if w <= W and v > 0:
            items.append((w, v))
            sum_w += w
            sum_v += v
    if not items:
        return 0
    if sum_w <= W:
        return sum_v
    n = len(items)
    # Estimated work of each exact method; only methods whose table
    # fits in memory are eligible.  At least one bound always holds,
    # but the Pareto fallback keeps the solver exact even if none does.
    cap = n * W if W <= 2000000 else None
    val = n * sum_v if sum_v <= 2000000 else None
    mitm = 1 << (n // 2 + 2) if n <= 34 else None
    which = None
    best = None
    if cap is not None:
        best, which = cap, 0
    if val is not None and (best is None or val < best):
        best, which = val, 1
    if mitm is not None and (best is None or mitm < best):
        best, which = mitm, 2
    if which == 0:
        return solve_capacity(items, W)
    if which == 1:
        return solve_value(items, W, sum_v)
    if which == 2:
        return solve_mitm(items, W)
    return solve_pareto(items, W)


def main():
    in_dir = os.environ.get("KNAPSACK_INPUT_DIR", "/input")
    out_dir = os.environ.get("KNAPSACK_OUTPUT_DIR", "/output")
    names = sorted(n for n in os.listdir(in_dir) if n.endswith(".in"))
    name = names[0]
    with open(os.path.join(in_dir, name), "rb") as f:
        data = f.read()
    nums = list(map(int, data.split()))
    pos = 0
    t = nums[0]
    pos = 1
    out = []
    for _ in range(t):
        n = nums[pos]
        W = nums[pos + 1]
        pos += 2
        raw = list(zip(nums[pos:pos + 2 * n:2], nums[pos + 1:pos + 2 * n:2]))
        pos += 2 * n
        out.append(str(solve_case(raw, W)))
    os.makedirs(out_dir, exist_ok=True)
    with open(os.path.join(out_dir, name[:-3] + ".out"), "w") as f:
        f.write("\n".join(out))
        f.write("\n")


if __name__ == "__main__":
    main()
