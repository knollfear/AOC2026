"""HTML pages ("visualizations") for each day, served by main.py."""
import re
from html import escape
from math import prod

from aocd.exceptions import AocdError
from fastapi import APIRouter, Form
from fastapi.responses import HTMLResponse

import aoc
import day01

router = APIRouter()

MAX_CHARS = 200_000
MAX_LINES = 20_000
NUMBER_LINE = re.compile(r"\d{1,18}")


class BadInput(ValueError):
    pass


def layout(title: str, body: str, status: int = 200) -> HTMLResponse:
    return HTMLResponse(status_code=status, content=f"""<!doctype html>
<html><head><meta charset="utf-8"><title>{escape(title)}</title>
<style>
  body {{ font-family: system-ui, sans-serif; max-width: 52rem; margin: 2rem auto; padding: 0 1rem; }}
  table {{ border-collapse: collapse; margin: .5rem 0 1.5rem; }}
  th, td {{ border: 1px solid #999; padding: .3rem .8rem; text-align: right; }}
  th {{ background: #eee; }}
  .bad {{ border: 2px solid #c00; background: #fee; color: #900; padding: .8rem; margin: 1rem 0; }}
  textarea {{ width: 100%; height: 14rem; font-family: monospace; }}
</style></head>
<body><p><a href="/">AoC 2026</a></p><h1>{escape(title)}</h1>{body}</body></html>""")


# ---------------- Day 1 ----------------

def validate_day01(text: str) -> str:
    """Strict: one non-negative whole number per line, nothing else. Raises BadInput."""
    if len(text) > MAX_CHARS:
        raise BadInput(f"input is {len(text):,} characters; the limit is {MAX_CHARS:,}.")
    text = text.strip()
    if not text:
        raise BadInput("nothing was pasted.")
    lines = text.splitlines()
    if len(lines) > MAX_LINES:
        raise BadInput(f"input has {len(lines):,} lines; the limit is {MAX_LINES:,}.")
    for i, line in enumerate(lines, start=1):
        if not NUMBER_LINE.fullmatch(line.strip()):
            shown = line if len(line) <= 40 else line[:40] + "…"
            raise BadInput(
                f"line {i} is {shown!r}. Every line must be a single whole number "
                "(digits only, no blank lines, signs, decimals, commas or spaces between numbers)."
            )
    distinct = len(set(int(line) for line in lines))
    if distinct < 3:
        raise BadInput(f"only {distinct} distinct number(s) found; at least 3 are needed.")
    return text


def day01_tables(data: str) -> str:
    nums = day01.parse(data)
    distinct = day01.counts(data)

    def table(heading: str, rows: list[tuple[int, int]]) -> str:
        body = "".join(
            f"<tr><td>#{rank}</td><td>{num}</td><td>{count}</td></tr>"
            for rank, (num, count) in enumerate(rows, start=1)
        )
        product = prod(num for num, _count in rows)
        return (f"<h3>{heading}</h3><table><tr><th>Rank</th><th>Number</th><th>Times seen</th></tr>"
                f"{body}<tr><th colspan='2'>Solution (product)</th><th>{product}</th></tr></table>")

    return (f"<p>{len(nums):,} numbers, {len(distinct):,} distinct.</p>"
            + table("Part A: 3 most common", day01.top3(data))
            + table("Part B: 3 least common", day01.bottom3(data)))


def day01_form(text: str = "") -> str:
    return f"""<h2>Try your own input</h2>
<form method="post" action="/day/1">
  <textarea name="puzzle_input" placeholder="One number per line">{escape(text)}</textarea>
  <p><button type="submit">Run</button></p>
</form>"""


@router.get("/day/1", response_class=HTMLResponse)
def day01_page():
    try:
        mine = "<h2>My input</h2>" + day01_tables(aoc.get_day(1).input)
    except AocdError as e:
        mine = f"<div class='bad'>Couldn't load my input: {escape(str(e))}</div>"
    return layout("Day 1", mine + day01_form(day01.sample_data.strip()))


@router.post("/day/1", response_class=HTMLResponse)
def day01_submit(puzzle_input: str = Form(default="")):
    try:
        data = validate_day01(puzzle_input)
    except BadInput as e:
        return layout("Day 1", f"<div class='bad'><strong>Bad Input:</strong> {escape(str(e))}</div>"
                      + day01_form(puzzle_input), status=400)
    return layout("Day 1", "<h2>Your input</h2>" + day01_tables(data) + day01_form(puzzle_input))
