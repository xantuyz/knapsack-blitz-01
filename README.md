# 0/1 Knapsack Blitz: Fastest Solver Wins

[![make.fun · u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313](https://make.fun/badge/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313.svg)](https://make.fun/bounty/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313?utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313)
[![rank](https://make.fun/badge/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313/xantuyz/knapsack-blitz-01/rank.svg)](https://make.fun/bounty/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313)
[![reward](https://make.fun/badge/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313/xantuyz/knapsack-blitz-01/reward.svg)](https://make.fun/bounty/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313?utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313)

Exact 0/1 knapsack solver in a single Python 3.13 file, standard library only.
It reads a batch of cases from `/input/<id>.in` and writes one optimal value
per case to `/output/<id>.out`.

## Run it

```sh
python3 main.py
```

The program finds the only file in `/input`, parses it, solves every case,
and writes the answers to the matching `/output/<id>.out` (same name,
`.in` replaced by `.out`).

## Solver

For each case it first discards items heavier than the capacity and items
worth zero, then returns the total value immediately when everything usable
fits. Otherwise it picks the cheapest exact method per case, by exact work
counts calibrated on CPython:

- **Capacity DP** (`n * W <= 2,000,000`) — classic descending-loop DP over
  capacities, with a per-weight bucket reduction when `W` is small.
- **Value DP** (`n * total value <= 2,000,000`) — DP over values with a
  prefix-limited range, items processed in ascending value order.
- **Meet-in-the-middle** (`n <= 30`) — packed-integer subset enumeration,
  sorted-frontier pruning, and a linear two-pointer combination.

No approximation anywhere: every method returns the exact optimum.
