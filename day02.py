import aoc

COLORS = "ROYGBV"

# STEPS[current][target] = squares to move forward to the next square of the target color (1-6).
# Same color means a full lap, so that's 6, not 0.
STEPS = {
    here: {there: (j - i) % len(COLORS) or len(COLORS) for j, there in enumerate(COLORS)}
    for i, here in enumerate(COLORS)
}


def parse(data: str) -> list[str]:
    # instructions may come as one line or several, upper or lower case; whitespace is ignored
    instructions = [c for c in data.upper() if not c.isspace()]
    unknown = sorted(set(instructions) - set(COLORS))
    if unknown:
        raise ValueError(f"unexpected characters in input: {unknown}")
    return instructions


def walk(instructions: list[str]) -> list[tuple[str, int, int, int]]:
    """Every move as (color landed on, squares moved, running total, wraps so far). No printing."""
    current, total, wraps, moves = "R", 0, 0, []
    for target in instructions:
        step = STEPS[current][target]
        total += step
        wraps += COLORS.index(target) <= COLORS.index(current)
        moves.append((target, step, total, wraps))
        current = target
    return moves


def score(instructions: list[str]) -> int:
    current = "R"
    total = n = 0
    for n, target in enumerate(instructions, start=1):
        step = STEPS[current][target]
        total += step
        if n <= 10:
            print(f"{current} -> {target}: {step} (total {total})")
        current = target
    print(f"moves: {n}, squares: {total}")
    return total


def part_a(data: str) -> int:
    return score(parse(data))


# Part B: same letters grouped together, groups in this order, then scored the same way
PART_B_ORDER = "RVBGYO"


def part_b(data: str) -> int:
    arranged = sorted(parse(data), key=PART_B_ORDER.index)
    print("order: " + " ".join(f"{c}x{arranged.count(c)}" for c in PART_B_ORDER))
    return score(arranged)


if __name__ == "__main__":
    aoc.run(2, part_a, part_b)
