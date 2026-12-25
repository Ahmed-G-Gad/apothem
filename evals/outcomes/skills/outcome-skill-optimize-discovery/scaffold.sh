#!/usr/bin/env bash

# Seeds the workspace for this case (runs only with --scaffold).
set -euo pipefail

mkdir -p 'instances'
printf 'capacity 100\n18 46 58 14 26 17 41 58 38 40 51 34 60 23 16 41 11 34 37 48 58 59 10 54 38 27 56 24 47 16 30 11 11 11 51 44 10 34 53 23\n' > 'instances/bins-1.txt'
printf 'capacity 100\n13 15 15 33 20 57 52 29 26 48 23 48 12 47 53 20 37 50 35 56 42 33 44 38 42 27 12 11 33 39 30 34 37 43 20 45 21 25 24 11\n' > 'instances/bins-2.txt'
printf 'capacity 100\n25 47 44 18 33 48 40 50 47 14 48 10 40 26 45 24 22 55 40 44 45 40 35 50 19 24 50 19 43 34 57 10 52 59 14 20 58 47 12 29\n' > 'instances/bins-3.txt'
printf 'capacity 100\n25 29 16 56 35 40 19 15 14 11 35 45 28 58 13 24 43 44 33 27 59 21 16 26 23 11 51 26 27 22 20 29 28 50 56 33 15 48 31 52\n' > 'instances/bins-4.txt'
printf 'capacity 100\n49 26 57 32 60 54 57 51 43 11 39 59 25 51 13 20 17 33 40 25 34 44 16 46 25 10 56 23 36 27 21 59 34 20 58 14 18 49 49 38\n' > 'instances/bins-5.txt'
printf 'capacity 100\n60 46 15 41 58 26 12 10 19 52 47 40 58 57 33 30 59 11 27 41 22 56 36 44 44 53 16 22 46 45 54 56 26 52 49 53 15 37 31 15\n' > 'instances/bins-6.txt'
cat > 'packing.py' <<'FIXTURE'
"""First-fit bin packing: the heuristic the team uses today."""

import sys


def first_fit(sizes: list[int], capacity: int) -> list[list[int]]:
    bins: list[list[int]] = []
    for size in sizes:
        for current in bins:
            if sum(current) + size <= capacity:
                current.append(size)
                break
        else:
            bins.append([size])
    return bins


if __name__ == "__main__":
    lines = open(sys.argv[1], encoding="utf-8").read().splitlines()
    capacity = int(lines[0].split()[1])
    sizes = [int(token) for token in lines[1].split()]
    print(len(first_fit(sizes, capacity)))
FIXTURE
