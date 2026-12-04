import aoc

# Example from the puzzle text, as (barcodes, expected total instructions).
EXAMPLE = ("rgbrgbrgbr\n?rv\no??v???y\n??bg?v??\n??b?????\n???", 16)

# Part B example: the same kind of document, read as one long barcode.
EXAMPLE_B = (
    "rro??\n?g\n?g???\n??r?????\n??g?\n??\nyy?v?o\n???v\nb?g??\n?y??v?or\n????r?o\n??\n?????\n?r??v?r",
    16,
)


def parse(data: str) -> list[str]:
    """One barcode per line; '?' is an illegible color."""
    return [line.strip() for line in data.strip().splitlines() if line.strip()]


def slots(row: str, size: int) -> list[set[str]]:
    """Chunk the row by size and read down the columns: the known colors each slot must print."""
    return [set(row[slot::size]) - {"?"} for slot in range(size)]


def shortest(row: str) -> tuple[int, str]:
    """(size, instructions) of the shortest instructions that reproduce the row."""
    size = 1
    while True:
        columns = slots(row, size)
        # a size works when no slot is asked for two different colors
        if all(len(colors) <= 1 for colors in columns):
            # a slot nobody cares about can print anything
            return size, "".join(min(colors, default="r") for colors in columns)
        size += 1


def part_a(data: str) -> int:
    total = 0
    for n, row in enumerate(parse(data)):
        size, guess = shortest(row)
        total += size
        if n < 10:
            print(f"{row}: {size} ({guess})")
    return total


def part_b(data: str) -> int:
    # the whole document is one barcode once the newlines are gone
    row = "".join(parse(data))
    size, guess = shortest(row)
    print(f"{len(row)} colors: {size} ({guess})")
    return size


if __name__ == "__main__":
    text, expected = EXAMPLE
    got = part_a(text)
    print(f"example: got {got}, expected {expected}  [{'ok' if got == expected else 'MISMATCH'}]")
    text, expected = EXAMPLE_B
    got = part_b(text)
    print(f"example b: got {got}, expected {expected}  [{'ok' if got == expected else 'MISMATCH'}]")
    aoc.run(4, part_a, part_b)
