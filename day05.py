import re
from itertools import product

import aoc

# Example from the puzzle text, as (buttons, expected sum of reachable numbers).
EXAMPLE = ("[9] [*9] [/2] [1->9] [oct] [bksp]", 4268)
# Part B: same buttons, four-digit screen, any number of presses.
EXAMPLE_B = (EXAMPLE[0], 35332647)


def parse(data: str) -> list[str]:
    """The buttons, as the text inside each pair of brackets: ['9', '*9', '/2', '1->9', 'oct', 'bksp']."""
    return re.findall(r"\[(.*?)]", data)


# Every worked example from the button descriptions, as (value, button, expected value).
PRESS_EXAMPLES = [
    (0, "3", 3), (3, "3", 33),
    (0, "*11", 0), (123, "*11", 1353),
    (118, "/7", 16), (16, "/7", 2),
    (101, "1->8", 808), (0, "0->8", 8),
    (123, "oct", 173), (173, "oct", 255),
    (26, "bksp", 2), (2, "bksp", 0), (0, "bksp", 0),
]


def press(value: int, button: str) -> int:
    """The displayed value after pressing one button."""
    if button == "oct":
        # the octal digits, read back as an ordinary number
        return int(oct(value)[2:])
    if button == "bksp":
        return value // 10
    if button.startswith("*"):
        return value * int(button[1:])
    if button.startswith("/"):
        return value // int(button[1:])
    if "->" in button:
        old, new = button.split("->")
        return int(str(value).replace(old, new))
    # a plain number: append it; int() drops the leading 0 when the display was 0
    return int(str(value) + button)


def capped_press(value: int, button: str) -> int:
    """press(), on a screen with room for four digits: a press that would overflow does nothing."""
    after = press(value, button)
    return value if after > 9999 else after


def check_press() -> None:
    for value, button, expected in PRESS_EXAMPLES:
        got = press(value, button)
        mark = "ok" if got == expected else "MISMATCH"
        print(f"{value} [{button}]: got {got}, expected {expected}  [{mark}]")


def reachable(buttons: list[str], most: int) -> list[int]:
    """The number left on the display by every sequence of up to `most` presses (repeats included)."""
    results = []
    for count in range(most + 1):
        for presses in product(buttons, repeat=count):
            microwave = 0
            for button in presses:
                microwave = press(microwave, button)
            results.append(microwave)
    return results


def part_a(data: str) -> int:
    results = reachable(parse(data), 3)
    print(f"{len(results)} sequences, {len(set(results))} distinct numbers")
    # each distinct number counts once
    return sum(set(results))


def every_number(buttons: list[str]) -> set[int]:
    """Every number the four-digit screen can show: fill in one row per number until nothing new turns up."""
    found = {0}
    todo = [0]  # numbers found but whose buttons haven't been pressed yet
    while todo:
        value = todo.pop()
        for button in buttons:
            after = capped_press(value, button)
            if after not in found:
                found.add(after)
                todo.append(after)
    return found


def part_b(data: str) -> int:
    found = every_number(parse(data))
    print(f"{len(found)} distinct numbers")
    return sum(found)


if __name__ == "__main__":
    check_press()
    text, expected = EXAMPLE
    try:
        got = part_a(text)
        print(f"example: got {got}, expected {expected}  [{'ok' if got == expected else 'MISMATCH'}]")
    except NotImplementedError:
        print("example: part a not implemented yet")
    text, expected = EXAMPLE_B
    got = part_b(text)
    print(f"example b: got {got}, expected {expected}  [{'ok' if got == expected else 'MISMATCH'}]")
    aoc.run(5, part_a, part_b)
