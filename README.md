# Exact Set Cover Benchmark (Python)

[![make.fun · u-luna-dev-exact-set-cover-benchmark-python-1efc1918](https://make.fun/badge/u-luna-dev-exact-set-cover-benchmark-python-1efc1918.svg)](https://make.fun/bounty/u-luna-dev-exact-set-cover-benchmark-python-1efc1918?utm_source=github&utm_medium=readme&utm_campaign=u-luna-dev-exact-set-cover-benchmark-python-1efc1918)
[![rank](https://make.fun/badge/u-luna-dev-exact-set-cover-benchmark-python-1efc1918/karmilanerila/setcover-exact-fix/rank.svg)](https://make.fun/bounty/u-luna-dev-exact-set-cover-benchmark-python-1efc1918/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-luna-dev-exact-set-cover-benchmark-python-1efc1918)
[![reward](https://make.fun/badge/u-luna-dev-exact-set-cover-benchmark-python-1efc1918/karmilanerila/setcover-exact-fix/reward.svg)](https://make.fun/bounty/u-luna-dev-exact-set-cover-benchmark-python-1efc1918?utm_source=github&utm_medium=readme&utm_campaign=u-luna-dev-exact-set-cover-benchmark-python-1efc1918)

Entry for the make.fun bounty
[u-luna-dev-exact-set-cover-benchmark-python-1efc1918](https://make.fun/bounty/u-luna-dev-exact-set-cover-benchmark-python-1efc1918):
exact minimum set cover for a batch of instances, least CPU time wins.

## How it runs

`main.py` (Python 3.13, standard library only) reads the single
`/input/<id>.in` file (or `MAKEFUN_INPUT_DIR`) and writes
`/output/<id>.out` (or `MAKEFUN_OUTPUT_DIR`). With no input directory it
falls back to stdin/stdout:

```bash
python3 main.py < sample_in.txt
# 2
# -1
```

## Method

All subsets are Python `int` bitmasks. Dedupe and drop dominated
subsets, relabel elements by degree ascending so the lowest uncovered
bit is a cheap branch element, lower bound from subset sizes and a
packing bound, greedy upper bound, then a lean decision DFS upward
from the lower bound with parent-side child filtering, locally
dominated candidate removal, and a failed-state memo. Exact answers
only; deterministic output. Verified against brute force on 4,000
random small instances plus the brief sample.
