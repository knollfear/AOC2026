import re
from itertools import groupby
from math import prod

import aoc

sample_data = ("""
57
57
55
57
76
78
57
45
43
78
43
76
43
78
57
45
57
76
43
43
76
""")
def parse(data: str) -> list[int]:
    # grabs every integer regardless of separator (newlines, commas, spaces)
    return [int(n) for n in re.findall(r"-?\d+", data)]


def counts(data: str) -> list[tuple[int, int]]:
    nums = sorted(parse(data))
    # sorted, so equal values sit next to each other: each run is (number, how many)
    return [(num, len(list(run))) for num, run in groupby(nums)]


def top3(data: str) -> list[tuple[int, int]]:
    return sorted(counts(data), key=lambda c: c[1], reverse=True)[:3]


def bottom3(data: str) -> list[tuple[int, int]]:
    return sorted(counts(data), key=lambda c: c[1])[:3]


def part_a(data: str) -> int:
    top3_ = top3(data)
    solution = prod(num for num, _count in top3_)
    for rank, (num, _count) in enumerate(top3_, start=1):
        print(f"#{rank} number: {num}")
    print(f"solution = {solution}")
    return solution


def part_b(data: str) -> int:
    bottom3_ = bottom3(data)
    solution = prod(num for num, _count in bottom3_)
    for rank, (num, _count) in enumerate(bottom3_, start=1):
        print(f"#{rank} least common number: {num}")
    print(f"solution = {solution}")
    return solution


if __name__ == "__main__":
    aoc.run(1, part_a, part_b)
