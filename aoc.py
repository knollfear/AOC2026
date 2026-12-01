"""Advent of Code data loading: session check, real input, and parsed examples.

Wraps `advent-of-code-data` (aocd). aocd also keeps its own on-disk cache under
~/.config/aocd, so restarting the server doesn't re-download anything.
"""
import logging
import os
from dataclasses import dataclass

from aocd.exceptions import AocdError
from aocd.models import AOCD_CONFIG_DIR, Puzzle

log = logging.getLogger("uvicorn.error")

YEAR = int(os.getenv("AOC_YEAR", "2026"))


@dataclass(frozen=True)
class Example:
    input: str
    answer_a: str | None
    answer_b: str | None


@dataclass(frozen=True)
class DayData:
    year: int
    day: int
    input: str
    examples: list[Example]
    examples_error: str | None = None


_cache: dict[tuple[int, int], DayData] = {}


def check_session() -> bool:
    """Log whether an AoC session token is available. Never logs the token itself."""
    if os.getenv("AOC_SESSION"):
        log.info("AoC session found in AOC_SESSION env var")
        return True
    token_file = AOCD_CONFIG_DIR / "token"
    if token_file.is_file() and token_file.read_text(encoding="utf-8").strip():
        log.info("AoC session found in %s", token_file)
        return True
    log.warning(
        "No AoC session found. Set AOC_SESSION or write the cookie to %s", token_file
    )
    return False


def get_day(day: int, year: int = YEAR) -> DayData:
    """Real input + examples for a day, cached in memory for the life of the process."""
    key = (year, day)
    if key in _cache:
        return _cache[key]

    puzzle = Puzzle(year=year, day=day)
    data = puzzle.input_data  # raises if locked / no token; nothing gets cached

    examples: list[Example] = []
    examples_error = None
    try:
        examples = [
            Example(ex.input_data, ex.answer_a, ex.answer_b) for ex in puzzle.examples
        ]
    except AocdError as e:  # example scraping is heuristic; don't lose the real input over it
        examples_error = str(e)

    result = DayData(year, day, data, examples, examples_error)
    _cache[key] = result
    log.info("Loaded %d/%02d: %d input lines, %d example(s)",
             year, day, len(data.splitlines()), len(examples))
    return result


def run(day: int, part_a, part_b=None, year: int = YEAR) -> None:
    """Run each part against the examples (showing expected vs. got), then the real input."""
    d = get_day(day, year)
    if d.examples_error:
        print(f"(example parsing failed: {d.examples_error})")
    for name, fn, expected_attr in (("a", part_a, "answer_a"), ("b", part_b, "answer_b")):
        if fn is None:
            continue
        try:
            for i, ex in enumerate(d.examples):
                expected = getattr(ex, expected_attr)
                if expected is None:
                    continue
                got = fn(ex.input)
                mark = "ok" if str(got) == str(expected) else "MISMATCH"
                print(f"part {name} example {i}: got {got}, expected {expected}  [{mark}]")
            print(f"part {name} real input: {fn(d.input)}")
        except NotImplementedError:
            print(f"part {name}: not implemented yet")
