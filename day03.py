from collections import defaultdict

import aoc

# Examples from the puzzle text, as (map, expected number of squares).
# aocd's scraper probably won't sort out this many small maps, so we check them here.
EXAMPLES = [
    ("#...#\n.....\n.....\n.....\n#...#", 1),
    (".#..#\n.....\n.....\n.#..#\n.....", 1),
    (".....\n.....\n.##..\n.##..\n.....", 1),
    ("#.###\n.##.#\n##.##\n.#.#.\n.##.#", 1),
    ("#..#\n.##.\n.##.\n#..#", 2),
    ("#...#\n.....\n..#.#\n.....\n#.#.#", 2),
    ("#...#..\n.......\n..#...#\n.......\n#...#..\n.......\n..#...#", 2),
    (".##..\n.##.#\n.....\n#.##.\n..##.", 2),
    ("#.#.#\n.....\n#.#.#\n.....\n#.#.#", 5),
    ("#####\n#####\n#####\n#####\n#####", 30),
]

# Part B examples (rotated squares count too), as (map, expected number of squares).
EXAMPLES_B = [
    ("#...#\n.....\n.....\n.....\n#...#", 1),
    (".#...\n....#\n.....\n#....\n...#.", 1),
    ("..#..\n.....\n#...#\n.....\n..#..", 1),
    ("....#..\n.......\n#......\n.......\n......#\n.......\n..#....", 1),
    ("#..#..#\n.......\n.......\n#..#..#\n.......\n.......\n#..#..#", 6),
    ("..#....\n....#..\n.#....#\n...#...\n#....#.\n..#....\n....#..", 6),
    ("#.###\n.##.#\n##.##\n.#.#.\n.##.#", 5),
    ("\n".join(["#######"] * 7), 196),
]


def parse(data: str) -> list[str]:
    """The map as a list of rows; grid[r][c] is '#' for a tree, '.' for ground."""
    return [line.strip() for line in data.strip().splitlines() if line.strip()]


def find_squares(grid: list[str]) -> dict[int, list[tuple[int, int]]]:
    """Every square, grouped by side: {side: [(row, col) of each top-left corner, ...]}.

    side is the distance between corners, so a 2x2 block of trees has side 1.
    The corners are (row, col), (row, col+side), (row+side, col), (row+side, col+side).
    """
    height = len(grid)
    squares = defaultdict(list)
    for row in range(height):
        width = len(grid[row])
        for col in range(width):
            if grid[row][col] != "#":
                continue
            # this tree is a potential top-left corner; go out as far as the line or the map allows
            for side in range(1, min(width - col, height - row)):
                if (grid[row][col + side] == "#"
                        and grid[row + side][col] == "#"
                        and grid[row + side][col + side] == "#"):
                    squares[side].append((row, col))
    return dict(squares)


def part_a(data: str) -> int:
    return sum(len(corners) for corners in find_squares(parse(data)).values())


def find_rotated_squares(grid: list[str]) -> dict[tuple[int, int], list[tuple[int, int]]]:
    """Every square at any rotation, grouped by edge: {(down, right): [(row, col) of each top corner, ...]}.

    Each tree is tried as the top corner. Going clockwise from it, the next corner is (down, right)
    away, and each following edge is the previous one turned 90 degrees clockwise:
        top    (row, col)
        right  (row + down, col + right)
        bottom (row + down + right, col + right - down)
        left   (row + right, col - down)
    right >= 1 and down >= 0, so for an unrotated square the top corner is the top-left one and
    (0, side) is the same square as side in find_squares.
    """
    height = len(grid)
    squares = defaultdict(list)
    for row in range(height):
        width = len(grid[row])
        for col in range(width):
            if grid[row][col] != "#":
                continue
            # left corner must stay on the map (col - down >= 0), right corner too (col + right < width),
            # and the bottom corner must not fall off the bottom (row + down + right < height)
            for down in range(min(height - row, col + 1)):
                for right in range(1, min(width - col, height - row - down)):
                    if (grid[row + down][col + right] == "#"
                            and grid[row + down + right][col + right - down] == "#"
                            and grid[row + right][col - down] == "#"):
                        squares[(down, right)].append((row, col))
    return dict(squares)


def part_b(data: str) -> int:
    return sum(len(corners) for corners in find_rotated_squares(parse(data)).values())


def check_examples(fn, examples=EXAMPLES, label="a") -> None:
    for i, (grid, expected) in enumerate(examples):
        try:
            got = fn(grid)
        except NotImplementedError:
            print(f"part {label} examples: not implemented yet")
            return
        mark = "ok" if got == expected else "MISMATCH"
        print(f"part {label} example {i}: got {got}, expected {expected}  [{mark}]")


if __name__ == "__main__":
    check_examples(part_a)
    check_examples(part_b, EXAMPLES_B, "b")
    aoc.run(3, part_a, part_b)
