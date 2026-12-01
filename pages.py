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


THEME_CSS = """
  :root { --cane: #b3262e; --snow: #fbf6ee; --pine: #1f5132; --gold: #e8b923; --ink: #2b2b2b; }
  /* candy-cane stripes only in the margins; everything readable sits on the card */
  body { margin: 0; min-height: 100vh; font-family: Georgia, 'Iowan Old Style', serif; color: var(--ink);
         background: repeating-linear-gradient(45deg, var(--cane) 0 22px, var(--snow) 22px 44px); }
  .card { max-width: 50rem; margin: 2.5rem auto; background: #fffdf8; border-radius: 14px;
          box-shadow: 0 10px 40px rgba(0,0,0,.35); overflow: hidden; }
  .card > header { background: var(--pine); color: var(--snow); padding: 1.2rem 1.8rem; }
  .card > header a { color: var(--gold); text-decoration: none; font-size: .9rem; letter-spacing: .05em; }
  main a { color: var(--cane); }
  .card > header h1 { margin: .3rem 0 0; font-size: 1.9rem; }
  .stars { color: var(--gold); letter-spacing: .15em; }
  main { padding: 1.2rem 1.8rem 1.8rem; line-height: 1.55; }
  h2 { color: var(--pine); border-bottom: 2px dashed var(--cane); padding-bottom: .2rem; margin-top: 1.8rem; }
  .lede { font-style: italic; color: #555; }
  .manifests { display: grid; grid-template-columns: repeat(auto-fit, minmax(20rem, 1fr)); gap: 1.2rem; }
  .manifest { border: 2px solid var(--pine); border-radius: 10px; padding: .2rem 1rem 1rem; background: #fff; }
  .manifest h3 { margin: .8rem 0 .2rem; color: var(--cane); }
  .manifest p { margin: 0 0 .6rem; font-size: .92rem; color: #555; }
  table { border-collapse: collapse; width: 100%; font-family: ui-monospace, Menlo, monospace; font-size: .95rem; }
  th, td { padding: .35rem .6rem; text-align: right; border-bottom: 1px solid #e6dfd2; }
  th:first-child, td:first-child { text-align: left; font-family: Georgia, serif; }
  thead th { background: var(--pine); color: var(--snow); font-weight: normal; }
  tbody tr:nth-child(even) { background: #faf5ea; }
  tfoot th { color: var(--cane); border-top: 2px solid var(--pine); border-bottom: none; }
  .stat { font-size: .95rem; }
  .bad { border: 3px solid var(--cane); background: #fdecec; color: #8a1820; padding: .8rem 1rem;
         border-radius: 8px; margin: 1rem 0; }
  textarea { width: 100%; box-sizing: border-box; height: 14rem; font-family: ui-monospace, Menlo, monospace;
             border: 2px solid var(--pine); border-radius: 8px; padding: .5rem; }
  button { background: var(--cane); color: var(--snow); border: none; border-radius: 8px; padding: .55rem 1.4rem;
           font-size: 1rem; cursor: pointer; }
  button:hover { background: #8f1d24; }
  .fine { font-size: .8rem; color: #777; }
"""


def layout(title: str, body: str, status: int = 200, stars: int = 0) -> HTMLResponse:
    star_html = f" <span class='stars'>{'★' * stars}</span>" if stars else ""
    return HTMLResponse(status_code=status, content=f"""<!doctype html>
<html><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>{escape(title)}</title><style>{THEME_CSS}</style></head>
<body><div class="card">
<header><nav><a href="/">ADVENT OF CODE {aoc.YEAR}: SOLUTIONS</a> · <a href="/about">ABOUT</a></nav>
<h1>{escape(title)}{star_html}</h1></header>
<main>{body}</main>
</div></body></html>""")


# ---------------- About ----------------

REPO_URL = "https://github.com/knollfear/AOC2026"
SKILL_URL = f"{REPO_URL}/blob/main/AOC-coach.md"

ABOUT_BODY = f"""
<p class="lede">A just-for-fun Advent of Code {aoc.YEAR} project: solve the puzzles, then build
something fun to show for each day.</p>

<h2>Not a race</h2>
<p>I'm not competing with anyone, and I'm not chasing solve times or leaderboards. I'm here
for the puzzles and for the fun of building things around them.</p>

<h2>Yes, I use AI</h2>
<p>I build this with Claude Code. It handles the tedious parts I could do myself but would
rather not spend my evenings on: parsing input, boilerplate, deployment, and getting the
candy-cane stripes just right.</p>
<p>The puzzle-solving is mine. I've set my AI up as a sparring partner, not a solver: it won't
hand me the key insight or the answer. When I'm stuck and ask, it gives me one small nudge at
a time, and if I pick a slow approach it lets me find that out myself.
The exact instructions it follows are public:
<a href="{SKILL_URL}">AOC-coach.md</a>.</p>

<h2>Right tool, right now</h2>
<p>AI is the best tool for this job today. If something better comes along next year, I'll use
that instead, and I won't feel guilty about it either.</p>

<h2>Hosting: stupidly simple</h2>
<p>This site runs on <a href="https://railway.com?referralCode=KNOLLFEAR">Railway</a>. Getting it on the
internet took a login, a new project and one deploy. Now every push to GitHub redeploys it on its own,
and pointing my own domain at it was a couple of DNS records.</p>
<p>If you want to try it, my referral code is <strong>KNOLLFEAR</strong>
(<a href="https://railway.com?referralCode=KNOLLFEAR">railway.com?referralCode=KNOLLFEAR</a>).
Full disclosure: I get 15% if you use it. I'd recommend Railway for personal projects either way.</p>

<p class="fine">Source: <a href="{REPO_URL}">github.com/knollfear/AOC2026</a>.
Advent of Code is made by Eric Wastl at <a href="https://adventofcode.com">adventofcode.com</a>;
this site isn't affiliated with it.</p>
"""


@router.get("/about", response_class=HTMLResponse)
def about_page():
    return layout("About", ABOUT_BODY)


# ---------------- Day 1: Dusty Shed ----------------

DAY01_TITLE = "Day 1: Dusty Shed"
DAY01_STORY = """<p class="lede">The planes are grounded, so the Elves have dusted off an old Christmas train.
Before it can leave, six kinds of parts have to be found and loaded, but the shed's inventory records are gone.
All anyone has is a list of crate IDs, and nobody remembers which ID means what.</p>"""

# The Elves remember there were lots of these...
COMMON_ITEMS = ["Contraptions", "Gizmos", "Apparatuses"]
# ...and that there were hardly any of these.
RARE_ITEMS = ["Thingamabobs", "Thingamajigs", "Screws"]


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


def day01_manifests(data: str) -> str:
    nums = day01.parse(data)
    distinct = day01.counts(data)

    def manifest(heading: str, blurb: str, items: list[str], rows: list[tuple[int, int]], part: str) -> str:
        body = "".join(
            f"<tr><td>{item}</td><td>{num}</td><td>{count}</td></tr>"
            for item, (num, count) in zip(items, rows)
        )
        product = prod(num for num, _count in rows)
        return f"""<div class="manifest"><h3>{heading}</h3><p>{blurb}</p>
<table><thead><tr><th>Item</th><th>Crate ID</th><th>Crates</th></tr></thead>
<tbody>{body}</tbody>
<tfoot><tr><th colspan="2">Part {part}: IDs multiplied</th><th>{product}</th></tr></tfoot></table></div>"""

    return (
        f"<p class='stat'><strong>{len(nums):,}</strong> crates on the list, "
        f"<strong>{len(distinct):,}</strong> different IDs.</p>"
        "<div class='manifests'>"
        + manifest("Piled to the rafters",
                   "The shed used to be full of these, so they should be the three most common IDs.",
                   COMMON_ITEMS, day01.top3(data), "A")
        + manifest("Across the shed",
                   "Grandpa Elf always had to walk all the way across the shed for these, "
                   "so they should be the three rarest IDs.",
                   RARE_ITEMS, day01.bottom3(data), "B")
        + "</div>"
    )


def day01_form(text: str = "") -> str:
    return f"""<h2>Check your own crate list</h2>
<p>Paste a list of crate IDs, one per line.</p>
<form method="post" action="/day/1">
  <textarea name="puzzle_input" placeholder="One crate ID per line">{escape(text)}</textarea>
  <p><button type="submit">Load the train</button></p>
</form>"""


@router.get("/day/1", response_class=HTMLResponse)
def day01_page():
    try:
        mine = "<h2>My shed</h2>" + day01_manifests(aoc.get_day(1).input)
    except AocdError as e:
        mine = f"<div class='bad'>Couldn't load my crate list: {escape(str(e))}</div>"
    return layout(DAY01_TITLE, DAY01_STORY + mine + day01_form(), stars=2)


@router.post("/day/1", response_class=HTMLResponse)
def day01_submit(puzzle_input: str = Form(default="")):
    try:
        data = validate_day01(puzzle_input)
    except BadInput as e:
        return layout(DAY01_TITLE,
                      f"<div class='bad'><strong>Bad Input:</strong> {escape(str(e))}</div>"
                      + day01_form(puzzle_input), status=400, stars=2)
    return layout(DAY01_TITLE, DAY01_STORY + "<h2>Your shed</h2>" + day01_manifests(data)
                  + day01_form(puzzle_input), stars=2)


# ---------------- Workbench: /solve/{day} ----------------
# Dev loop: paste the sample, run, tweak dayNN.py, run again (no restart), then try the real input.

import importlib
import io
import time
import traceback
from contextlib import redirect_stdout

from fastapi import Path as PathParam

WORKBENCH_CSS = """<style>
  .parts { display: grid; grid-template-columns: repeat(auto-fit, minmax(20rem, 1fr)); gap: 1.2rem; }
  .result { font-family: ui-monospace, Menlo, monospace; font-size: 1.5rem; color: var(--pine); margin: .3rem 0; }
  pre { background: #f6f1e6; border-radius: 8px; padding: .6rem; max-height: 22rem; overflow: auto; font-size: .85rem; }
  pre.bad { background: #fdecec; color: #8a1820; }
  .buttons button + button { margin-left: .6rem; background: var(--pine); }
</style>"""


def load_day_module(day: int):
    """Import dayNN.py fresh on every run so edits show up without restarting the server."""
    name = f"day{day:02d}"
    try:
        return importlib.reload(importlib.import_module(name))
    except ModuleNotFoundError as e:
        if e.name == name:
            return None
        raise


def run_part(fn, text: str) -> dict:
    out = io.StringIO()
    start = time.perf_counter()
    try:
        with redirect_stdout(out):
            result, error = fn(text), None
    except NotImplementedError:
        result, error = None, "not implemented yet"
    except Exception:
        result, error = None, traceback.format_exc()
    return {"result": result, "error": error, "output": out.getvalue(),
            "seconds": time.perf_counter() - start}


def part_card(name: str, r: dict) -> str:
    html = f"<div class='manifest'><h3>Part {name}</h3>"
    if r["error"] == "not implemented yet":
        html += "<p>Not implemented yet.</p>"
    elif r["error"]:
        html += f"<pre class='bad'>{escape(r['error'])}</pre>"
    else:
        html += f"<div class='result'>{escape(str(r['result']))}</div>"
    html += f"<p>{r['seconds'] * 1000:,.1f} ms</p>"
    if r["output"]:
        html += f"<pre>{escape(r['output'])}</pre>"
    return html + "</div>"


def workbench_form(day: int, text: str) -> str:
    return f"""<form method="post" action="/solve/{day}">
  <textarea name="text" placeholder="Paste the sample input here">{escape(text)}</textarea>
  <p class="buttons">
    <button type="submit" name="source" value="pasted">Run on pasted text</button>
    <button type="submit" name="source" value="real">Run on my real input</button>
  </p>
</form>"""


@router.get("/solve/{day}", response_class=HTMLResponse)
def workbench(day: int = PathParam(ge=1, le=25)):
    return layout(f"Workbench: Day {day}", WORKBENCH_CSS + workbench_form(day, ""))


@router.post("/solve/{day}", response_class=HTMLResponse)
def workbench_run(day: int = PathParam(ge=1, le=25), text: str = Form(default=""),
                  source: str = Form(default="pasted")):
    title = f"Workbench: Day {day}"
    try:
        module = load_day_module(day)
    except Exception:
        return layout(title, WORKBENCH_CSS + f"<pre class='bad'>{escape(traceback.format_exc())}</pre>"
                      + workbench_form(day, text))
    if module is None:
        return layout(title, WORKBENCH_CSS + f"<div class='bad'>No day{day:02d}.py yet. Create it with "
                      "<code>part_a(data)</code> and <code>part_b(data)</code>.</div>" + workbench_form(day, text))

    if source == "real":
        try:
            data, label = aoc.get_day(day).input, "my real input"
        except AocdError as e:
            return layout(title, WORKBENCH_CSS + f"<div class='bad'>Couldn't load real input: "
                          f"{escape(str(e))}</div>" + workbench_form(day, text))
    else:
        if not text.strip():
            return layout(title, WORKBENCH_CSS + "<div class='bad'><strong>Bad Input:</strong> nothing was pasted.</div>"
                          + workbench_form(day, text), status=400)
        data, label = text, "pasted text"

    cards = "".join(
        part_card(name, run_part(getattr(module, f"part_{name.lower()}"), data))
        for name in ("A", "B") if hasattr(module, f"part_{name.lower()}")
    )
    lines = len(data.splitlines())
    return layout(title, WORKBENCH_CSS + f"<h2>Ran on {label} ({lines:,} lines)</h2>"
                  f"<div class='parts'>{cards}</div>" + workbench_form(day, text))
