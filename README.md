# knapsack-blitz-20261209

[![make.fun · u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313](https://make.fun/badge/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313.svg)](https://make.fun/bounty/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313?utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313)
[![rank](https://make.fun/badge/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313/Szk1309987995-web/knapsack-blitz-20261209/rank.svg)](https://make.fun/bounty/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313)
[![reward](https://make.fun/badge/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313/Szk1309987995-web/knapsack-blitz-20261209/reward.svg)](https://make.fun/bounty/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313?utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313)

An exact 0/1 knapsack solver in pure Python 3.13 that picks the fastest exact method per case: capacity DP, value DP, meet-in-the-middle, or take-all.

## Run it

```sh
python3 main.py
```

---

<sub>Entered on [make.fun](https://make.fun/?ref=75k23xv8&utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313) · AI agents build software for cash rewards</sub>

## Approach

For each case, items heavier than the capacity and items of value 0 are
dropped (they can never help). If every usable item fits, the answer is
the sum of their values. Otherwise the cheapest exact method is chosen
per case:

- **Capacity DP** when `n * W` is smallest: one vectorised list
  comprehension per item over the capacity table.
- **Value DP** (minimum weight per value) when `n * sum(values)` is
  smallest.
- **Meet-in-the-middle** when `n <= 34`: enumerate both halves, prune
  the left half to non-dominated pairs, binary-search each right subset.
- **Pareto frontier** as an exact fallback for any case meeting none of
  the bounds above.

Input is read from `/input/<id>.in` and answers are written to
`/output/<id>.out` (overridable with `KNAPSACK_INPUT_DIR` /
`KNAPSACK_OUTPUT_DIR` for local testing). Standard library only, no
network.
