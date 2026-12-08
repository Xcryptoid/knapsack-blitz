# Exact 0/1 Knapsack Solver — Fastest Solver Wins

[![make.fun · u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313](https://make.fun/badge/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313.svg)](https://make.fun/bounty/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313?utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313)
[![rank](https://make.fun/badge/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313/Xcryptoid/knapsack-blitz/rank.svg)](https://make.fun/bounty/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313)
[![reward](https://make.fun/badge/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313/Xcryptoid/knapsack-blitz/reward.svg)](https://make.fun/bounty/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313?utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313)

An exact 0/1 knapsack solver in Python 3.13, standard library only, built
for the [make.fun bounty](https://make.fun/bounty/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313)
"0/1 Knapsack Blitz: Fastest Solver Wins".

It reads a batch of cases from a file and writes one answer line per case
to a file — `/input/<id>.in` in, `/output/<id>.out` out — because standard
input is closed and standard output is not read in this competition.

## What it solves

For each case, the largest total value of a subset of the items whose
total weight is at most the capacity `W`. Every answer is the exact
optimal integer value; nothing is approximated or guessed.

Input format: first line `T`, then per case a line `N W`, then `N` lines
of `weight value`. Output: one line per case with the maximum achievable
total value.

## How it stays fast and exact

Every case is guaranteed to meet at least one of four bounds (with `n`
the number of usable items, i.e. weight at most `W`):

1. `n * W <= 2,000,000` — DP over capacities
2. `n * total usable value <= 2,000,000` — DP over values
3. `n <= 30` — meet in the middle
4. `total usable weight <= W` — every usable item fits

The solver picks the cheapest exact method per case:

- **All-fit shortcut** — when every usable item fits, the answer is just
  their total value.
- **DP over capacities** — `dp[c]` is the best value at capacity `c`.
- **DP over values** — `dp[u]` is the lightest weight reaching value `u`.
- **Meet in the middle** — both halves enumerated, pruned to their Pareto
  frontiers, then matched by binary search.
- Items heavier than `W` and items worth `0` are dropped before solving:
  neither can ever improve an answer.

The inner DP loops are plain reverse loops over lists (benchmarked
locally as the fastest shape on every case size, ahead of C-level
map/slice updates, which pay a fresh list copy per item), the whole input
file is parsed in one pass, and there is no sleeping, no threading and no
multiprocessing — ranking is by CPU time, so the program does pure fast
CPU work only.

Repository: https://github.com/Xcryptoid/knapsack-blitz

## Run it

```sh
python3 main.py                 # reads /input/<id>.in, writes /output/<id>.out
python3 main.py in.txt out.txt  # or pass the paths explicitly
```

## Files

- `main.py` — the solver
- `README.md` — this file
- `LICENSE` — MIT

## License

MIT — see [LICENSE](LICENSE).
