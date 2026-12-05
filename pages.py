"""HTML pages ("visualizations") for each day, served by main.py."""
import re
from html import escape
from math import isqrt, prod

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


# ---------------- Day 2: the color track ----------------

import json

import day02

DAY02_TITLE = "Day 2: Fulminating Farmland"
DAY02_STORY = """<p class="lede">The train's first stop is a farm that harvests thunder from passing storms,
which explains why the crates being loaded keep rumbling. Out in the fields, the Elves are tinkering with a farm robot
that waters, fertilizes and weeds as it follows a long row of waypoints painted in a repeating rainbow:
red, orange, yellow, green, blue, violet. The robot starts on red, and each color in its program sends it to the next
waypoint of that color.</p>"""

COLOR_NAME = {"R": "Red", "O": "Orange", "Y": "Yellow", "G": "Green", "B": "Blue", "V": "Violet"}
COLOR_HEX = {"R": "#d62828", "O": "#f77f00", "Y": "#f2c500", "G": "#2a9d4b", "B": "#1d6fd6", "V": "#7b3fbf"}

DAY02_CSS = """<style>
  .formula { font-family: ui-monospace, Menlo, monospace; font-size: 1.15rem; background: #f6f1e6;
             border-radius: 8px; padding: .7rem 1rem; margin: .6rem 0; }
  .formula b { color: var(--cane); }
  .stepper { display: grid; grid-template-columns: 15rem 1fr; gap: 1.4rem; align-items: center; }
  .ring { position: relative; width: 15rem; height: 15rem; }
  .ring .sq { position: absolute; width: 3.2rem; height: 3.2rem; border-radius: 50%; display: grid;
              place-items: center; color: #fff; font-weight: bold; font-family: ui-monospace, Menlo, monospace;
              opacity: .35; transition: opacity .15s, transform .15s; }
  .ring .sq.on { opacity: 1; transform: scale(1.25); box-shadow: 0 0 0 4px #fff, 0 0 0 7px var(--ink); }
  .ring .hub { position: absolute; inset: 4.6rem; border-radius: 50%; background: #f6f1e6; display: grid;
               place-items: center; text-align: center; font-size: .8rem; line-height: 1.2; }
  .ring .hub strong { display: block; font-size: 1.5rem; font-family: ui-monospace, Menlo, monospace; }
  .readout td, .readout th { text-align: left; font-family: ui-monospace, Menlo, monospace; }
  .strip { font-family: ui-monospace, Menlo, monospace; font-size: 1.1rem; letter-spacing: .12em;
           overflow: hidden; white-space: nowrap; margin: .6rem 0; }
  .strip span.done { opacity: .45; } .strip span.now { outline: 2px solid var(--ink); border-radius: 3px; }
  .controls { display: flex; gap: .5rem; align-items: center; flex-wrap: wrap; margin-top: .6rem; }
  .controls input[type=range] { flex: 1; min-width: 12rem; }
  .controls button { padding: .35rem .8rem; }
</style>"""


def validate_day02(text: str) -> list[str]:
    """Strict: only the letters R O Y G B V (any case) plus whitespace. Raises BadInput."""
    if len(text) > MAX_CHARS:
        raise BadInput(f"input is {len(text):,} characters; the limit is {MAX_CHARS:,}.")
    if not text.strip():
        raise BadInput("nothing was pasted.")
    for i, c in enumerate(text, start=1):
        if not c.isspace() and c.upper() not in day02.COLORS:
            raise BadInput(f"character {i} is {c!r}. Only the letters R, O, Y, G, B and V are allowed "
                           "(upper or lower case, spaces and line breaks are ignored).")
    return day02.parse(text)


def day02_formulas(instructions: list[str]) -> str:
    n = len(instructions)
    moves = day02.walk(instructions)
    last, _step, total_a, wraps = moves[-1]
    last_num = day02.COLORS.index(last)

    arranged = sorted(instructions, key=day02.PART_B_ORDER.index)
    total_b = day02.walk(arranged)[-1][2]
    present = [c for c in day02.PART_B_ORDER if c in instructions]
    end = present[-1]
    shortfall = (len(day02.COLORS) - day02.COLORS.index(end)) % len(day02.COLORS)
    counts = " ".join(f"{c}×{instructions.count(c)}" for c in day02.PART_B_ORDER)

    check_b = "✓ matches the walk" if 6 * n - shortfall == total_b else f"✗ walk says {total_b}"
    return f"""<div class="manifests">
<div class="manifest"><h3>Part A: run the program</h3>
<p>Every move that steps backwards or lands on the same color wraps around a whole rainbow.
Everything else cancels out, leaving the last color's number plus 6 for every wrap.</p>
<div class="formula">last ({last} = {last_num}) + 6 × wraps ({wraps:,})<br>= <b>{total_a:,}</b></div>
<p>{n:,} instructions in the program.</p></div>
<div class="manifest"><h3>Part B: the Elves\' trick</h3>
<p>With broken keys, the Elves can only rearrange the program, always picking the farthest move.
That groups the colors in R V B G Y O order: repeats are full laps of 6, and each change of group falls a little short.
The total shortfall is how far back around the rainbow the last group ({end}) sits from red.</p>
<div class="formula">6 × n ({n:,}) − shortfall ({shortfall})<br>= <b>{6 * n - shortfall:,}</b></div>
<p>{counts}<br><span class="fine">{check_b}</span></p></div>
</div>"""


def day02_stepper(instructions: list[str]) -> str:
    moves = day02.walk(instructions)
    data = json.dumps({
        "colors": day02.COLORS, "hex": COLOR_HEX, "name": COLOR_NAME,
        "landed": "".join(m[0] for m in moves),
        "step": [m[1] for m in moves], "total": [m[2] for m in moves], "wraps": [m[3] for m in moves],
    })
    return f"""<h2>Follow the robot</h2>
<div class="stepper">
  <div class="ring" id="ring"><div class="hub"><div>total<strong id="hub-total">0</strong></div></div></div>
  <div>
    <table class="readout"><tbody>
      <tr><th>Instruction</th><td id="r-index"></td></tr>
      <tr><th>Move</th><td id="r-move"></td></tr>
      <tr><th>Running total</th><td id="r-total"></td></tr>
      <tr><th>Wraps so far</th><td id="r-wraps"></td></tr>
    </tbody></table>
  </div>
</div>
<div class="strip" id="strip"></div>
<div class="controls">
  <button type="button" id="b-start">⏮</button><button type="button" id="b-prev">◀</button>
  <button type="button" id="b-play">▶ Play</button><button type="button" id="b-next">▶</button>
  <button type="button" id="b-end">⏭</button>
  <input type="range" id="slider" min="0" max="{len(moves)}" value="0">
</div>
<script>
(() => {{
  const D = {data};
  const n = D.landed.length, $ = id => document.getElementById(id);
  const ring = $("ring"), squares = {{}};
  [...D.colors].forEach((c, i) => {{
    const el = document.createElement("div"), a = (i / 6) * 2 * Math.PI - Math.PI / 2;
    el.className = "sq"; el.textContent = c; el.style.background = D.hex[c];
    el.style.left = `calc(50% + ${{Math.cos(a) * 5.6}}rem - 1.6rem)`;
    el.style.top = `calc(50% + ${{Math.sin(a) * 5.6}}rem - 1.6rem)`;
    ring.appendChild(el); squares[c] = el;
  }});
  let i = 0, timer = null;
  function show(k) {{
    i = Math.max(0, Math.min(n, k)); $("slider").value = i;
    const here = i === 0 ? "R" : D.landed[i - 1], from = i <= 1 ? "R" : D.landed[i - 2];
    Object.entries(squares).forEach(([c, el]) => el.classList.toggle("on", c === here));
    const total = i === 0 ? 0 : D.total[i - 1], wraps = i === 0 ? 0 : D.wraps[i - 1];
    $("hub-total").textContent = total.toLocaleString(); $("hub-total").style.color = D.hex[here];
    $("r-index").textContent = i === 0 ? `start (0 of ${{n.toLocaleString()}})` : `${{i.toLocaleString()}} of ${{n.toLocaleString()}}: ${{D.name[here]}}`;
    $("r-move").textContent = i === 0 ? "start on Red" : `${{D.name[from]}} → ${{D.name[here]}}: ${{D.step[i - 1]}} square${{D.step[i - 1] === 1 ? "" : "s"}}${{D.step[i - 1] === 6 || D.colors.indexOf(here) <= D.colors.indexOf(from) ? " (wrap)" : ""}}`;
    $("r-total").textContent = total.toLocaleString();
    $("r-wraps").textContent = wraps.toLocaleString();
    const lo = Math.max(0, i - 20), hi = Math.min(n, i + 20);
    $("strip").innerHTML = (lo > 0 ? "… " : "") + [...D.landed.slice(lo, hi)].map((c, k) =>
      `<span class="${{lo + k + 1 < i ? "done" : lo + k + 1 === i ? "now" : ""}}" style="color:${{D.hex[c]}}">${{c}}</span>`
    ).join("") + (hi < n ? " …" : "");
  }}
  function stop() {{ clearInterval(timer); timer = null; $("b-play").textContent = "▶ Play"; }}
  $("b-start").onclick = () => {{ stop(); show(0); }};
  $("b-prev").onclick = () => {{ stop(); show(i - 1); }};
  $("b-next").onclick = () => {{ stop(); show(i + 1); }};
  $("b-end").onclick = () => {{ stop(); show(n); }};
  $("slider").oninput = e => {{ stop(); show(+e.target.value); }};
  $("b-play").onclick = () => {{
    if (timer) return stop();
    if (i >= n) show(0);
    $("b-play").textContent = "⏸ Pause";
    timer = setInterval(() => i >= n ? stop() : show(i + 1), Math.max(30, 4000 / n));
  }};
  show(0);
}})();
</script>"""


def day02_form(text: str = "") -> str:
    return f"""<h2>Try your own program</h2>
<p>Submit a robot program (a string of R, O, Y, G, B and V) to see a walkthrough, one waypoint at a time.</p>
<form method="post" action="/day/2">
  <textarea name="puzzle_input" placeholder="e.g. ROYGBV">{escape(text)}</textarea>
  <p><button type="submit">Start the robot</button></p>
</form>"""


@router.get("/day/2", response_class=HTMLResponse)
def day02_page():
    try:
        mine = "<h2>My input</h2>" + day02_formulas(day02.parse(aoc.get_day(2).input))
    except AocdError as e:
        mine = f"<div class='bad'>Couldn't load my input: {escape(str(e))}</div>"
    return layout(DAY02_TITLE, DAY02_CSS + DAY02_STORY + mine + day02_form(), stars=2)


@router.post("/day/2", response_class=HTMLResponse)
def day02_submit(puzzle_input: str = Form(default="")):
    try:
        instructions = validate_day02(puzzle_input)
    except BadInput as e:
        return layout(DAY02_TITLE, DAY02_CSS + f"<div class='bad'><strong>Bad Input:</strong> {escape(str(e))}</div>"
                      + day02_form(puzzle_input), status=400, stars=2)
    return layout(DAY02_TITLE, DAY02_CSS + DAY02_STORY + "<h2>Your program</h2>"
                  + day02_formulas(instructions) + day02_stepper(instructions) + day02_form(puzzle_input), stars=2)


# ---------------- Day 3: Foggy Forest ----------------

import day03

DAY03_TITLE = "Day 3: Foggy Forest"
DAY03_STORY = """<p class="lede">The train stops in a large, misty forest, where the Elves have come for petrichor.
The best petrichor comes from natural forests, but nobody remembers whether this stretch was planted.
Planted forests follow afforestation protocols that space the trees evenly, and those patterns can linger:
four trees standing exactly at the corners of a grid-aligned square.</p>"""

DAY03_CSS = """<style>
  .forest-wrap { overflow-x: auto; background: #f6f1e6; border-radius: 8px; padding: .6rem; text-align: center; }
  .size-readout { font-family: ui-monospace, Menlo, monospace; font-size: 1.05rem; margin: .6rem 0 .2rem; }
  .size-readout b { color: var(--cane); }
  .legend { display: flex; gap: 1.2rem; flex-wrap: wrap; font-size: .85rem; color: #555; margin: .3rem 0 .6rem; }
  .legend i { display: inline-block; width: .9rem; height: .9rem; border-radius: 2px; vertical-align: -.1rem;
              margin-right: .3rem; }
  .toggles { display: flex; gap: 1.4rem; flex-wrap: wrap; font-size: .95rem; margin: .4rem 0; }
  .controls { display: flex; gap: .5rem; align-items: center; flex-wrap: wrap; margin-top: .6rem; }
  .controls input[type=range] { flex: 1; min-width: 12rem; }
  .controls button { padding: .35rem .8rem; }
</style>"""

# a demo map for the page before anyone pastes their own: the 6-square rotated example from the puzzle
DAY03_DEMO = day03.EXAMPLES_B[5][0]
# both parts check every tree against every offset, so keep pasted maps around the size of the real one
DAY03_MAX_SIDE = 200


def validate_day03(text: str) -> list[str]:
    """Strict: a rectangular map of '#' and '.' only, at most DAY03_MAX_SIDE on a side. Raises BadInput."""
    if len(text) > MAX_CHARS:
        raise BadInput(f"input is {len(text):,} characters; the limit is {MAX_CHARS:,}.")
    grid = day03.parse(text)
    if not grid:
        raise BadInput("nothing was pasted.")
    width = len(grid[0])
    if len(grid) > DAY03_MAX_SIDE or width > DAY03_MAX_SIDE:
        raise BadInput(f"the map is {len(grid):,} × {width:,}; the limit is {DAY03_MAX_SIDE} × {DAY03_MAX_SIDE}.")
    for r, row in enumerate(grid, start=1):
        bad = next((c for c in row if c not in "#."), None)
        if bad is not None:
            raise BadInput(f"line {r} contains {bad!r}. Only '#' (tree) and '.' (ground) are allowed.")
        if len(row) != width:
            raise BadInput(f"line {r} is {len(row)} characters wide, but line 1 is {width}. "
                           "Every line of the map must be the same width.")
    return grid


def side_label(d2: int) -> str:
    """Side length from its square: 25 -> '5', 5 -> '√5 ≈ 2.24'."""
    root = isqrt(d2)
    return str(root) if root * root == d2 else f"√{d2} ≈ {d2 ** .5:.2f}"


def day03_summary(grid: list[str]) -> str:
    aligned = day03.find_squares(grid)
    rotated = day03.find_rotated_squares(grid)
    total_a = sum(len(c) for c in aligned.values())
    total_b = sum(len(c) for c in rotated.values())
    sizes_b = len({down * down + right * right for down, right in rotated})
    return f"""<table><thead><tr><th></th><th>Sizes</th><th>Squares</th></tr></thead>
<tbody><tr><td>Part A: grid-aligned</td><td>{len(aligned):,}</td><td>{total_a:,}</td></tr>
<tr><td>Part B: any rotation</td><td>{sizes_b:,}</td><td>{total_b:,}</td></tr></tbody></table>"""


def day03_viewer(grid: list[str], heading: str = "Squares by size") -> str:
    rotated = day03.find_rotated_squares(grid)
    if not rotated:
        return "<p class='stat'>No squares at all. This forest looks natural.</p>"
    # one entry per size (squared side length), each square as [row, col, down, right] of its top corner + edge
    groups: dict[int, list[list[int]]] = {}
    for (down, right), corners in rotated.items():
        groups.setdefault(down * down + right * right, []).extend([r, c, down, right] for r, c in corners)
    data = json.dumps({
        "rows": grid,
        "sizes": [{"d2": d2, "label": side_label(d2), "squares": groups[d2]} for d2 in sorted(groups)],
    })
    return f"""<h2>{escape(heading)}</h2>
<p>Pick a size. Every tree that is a corner of a square of that size lights up, and its sides are drawn between
the corners. Rotated squares come in sizes like √5, the diagonal of a 1 × 2 step.</p>
<div class="toggles">
  <label><input type="checkbox" id="f-rot" checked> Include rotated squares (Part B)</label>
  <label><input type="checkbox" id="f-sides" checked> Draw sides</label>
</div>
<div class="size-readout" id="f-readout"></div>
<div class="legend"><span><i style="background:#c9d6c4"></i>ground</span>
  <span><i style="background:#1f5132"></i>tree</span><span><i style="background:#b3262e"></i>corner of a square this size</span>
  <span><i style="background:#fff;outline:1px solid #999"></i>side of a square</span></div>
<div class="forest-wrap" id="f-wrap"><canvas id="f-canvas"></canvas></div>
<div class="controls">
  <button type="button" id="f-prev">◀</button>
  <input type="range" id="f-slider" min="0" value="0">
  <button type="button" id="f-next">▶</button>
</div>
<script>
(() => {{
  const D = {data};
  const $ = id => document.getElementById(id);
  const H = D.rows.length, W = D.rows[0].length;
  const canvas = $("f-canvas"), ctx = canvas.getContext("2d");
  const dpr = window.devicePixelRatio || 1;
  const cell = Math.max(2, Math.min(28, Math.floor(($("f-wrap").clientWidth - 16) / W)));
  const gap = cell >= 8 ? 1 : 0;
  canvas.width = W * cell * dpr; canvas.height = H * cell * dpr;
  canvas.style.width = `${{W * cell}}px`; canvas.style.height = `${{H * cell}}px`;
  ctx.scale(dpr, dpr);

  // the sizes on offer: everything, or only the grid-aligned squares (down == 0) for Part A
  let sizes = [], k = 0;
  function pickSizes() {{
    const was = sizes[k] && sizes[k].d2;
    sizes = $("f-rot").checked ? D.sizes : D.sizes
      .map(s => ({{...s, squares: s.squares.filter(q => q[2] === 0)}})).filter(s => s.squares.length);
    $("f-slider").max = sizes.length - 1;
    const same = sizes.findIndex(s => s.d2 === was);
    show(same >= 0 ? same : 0);
  }}

  const corners = ([r, c, dn, rt]) => [[r, c], [r + dn, c + rt], [r + dn + rt, c + rt - dn], [r + rt, c - dn]];
  const centre = v => v * cell + (cell - gap) / 2;

  function show(next) {{
    k = Math.max(0, Math.min(sizes.length - 1, next)); $("f-slider").value = k;
    const size = sizes[k] || {{ label: "–", squares: [] }}, lit = new Set();
    for (const q of size.squares) for (const [r, c] of corners(q)) lit.add(r * W + c);
    const cellAt = (r, c, colour) => {{ ctx.fillStyle = colour; ctx.fillRect(c * cell, r * cell, cell - gap, cell - gap); }};

    ctx.fillStyle = "#f6f1e6"; ctx.fillRect(0, 0, W * cell, H * cell);
    for (let r = 0; r < H; r++) for (let c = 0; c < W; c++)
      cellAt(r, c, D.rows[r][c] === "#" ? "#1f5132" : "#c9d6c4");

    if ($("f-sides").checked) {{
      ctx.save();
      ctx.strokeStyle = "#ffffff"; ctx.lineJoin = "round";
      ctx.lineWidth = Math.max(1, cell / 5);
      ctx.shadowColor = "rgba(0,0,0,.45)"; ctx.shadowBlur = Math.max(1, cell / 6);
      ctx.beginPath();
      for (const q of size.squares) {{
        const pts = corners(q);
        ctx.moveTo(centre(pts[0][1]), centre(pts[0][0]));
        for (const [r, c] of pts.slice(1)) ctx.lineTo(centre(c), centre(r));
        ctx.closePath();
      }}
      ctx.stroke();
      ctx.restore();
    }}
    // corners last, so the red stays on top of the sides
    for (const at of lit) cellAt(Math.floor(at / W), at % W, "#b3262e");

    const n = size.squares.length;
    if (!sizes.length) {{ $("f-readout").textContent = "No grid-aligned squares in this forest."; return; }}
    $("f-readout").innerHTML = `Side <b>${{size.label}}</b>: <b>${{n.toLocaleString()}}</b> square${{n === 1 ? "" : "s"}}, ` +
      `${{lit.size.toLocaleString()}} tree${{lit.size === 1 ? "" : "s"}} lit · size ${{k + 1}} of ${{sizes.length.toLocaleString()}}`;
  }}
  $("f-prev").onclick = () => show(k - 1);
  $("f-next").onclick = () => show(k + 1);
  $("f-slider").oninput = e => show(+e.target.value);
  $("f-sides").onchange = () => show(k);
  $("f-rot").onchange = pickSizes;
  pickSizes();
}})();
</script>"""


def day03_form(text: str = "") -> str:
    return f"""<h2>Survey your own forest</h2>
<p>Paste a map of trees (<code>#</code>) and ground (<code>.</code>), up to {DAY03_MAX_SIDE} × {DAY03_MAX_SIDE},
to count its squares and step through them by size.</p>
<form method="post" action="/day/3">
  <textarea name="puzzle_input" placeholder="#.#.#&#10;.....&#10;#.#.#">{escape(text)}</textarea>
  <p><button type="submit">Survey the forest</button></p>
</form>"""


@router.get("/day/3", response_class=HTMLResponse)
def day03_page():
    try:
        mine = "<h2>My forest</h2>" + day03_summary(day03.parse(aoc.get_day(3).input))
    except AocdError as e:
        mine = f"<div class='bad'>Couldn't load my map: {escape(str(e))}</div>"
    demo = day03.parse(DAY03_DEMO)
    return layout(DAY03_TITLE, DAY03_CSS + DAY03_STORY + mine
                  + day03_viewer(demo, "Squares by size: an example forest") + day03_form(), stars=2)


@router.post("/day/3", response_class=HTMLResponse)
def day03_submit(puzzle_input: str = Form(default="")):
    try:
        grid = validate_day03(puzzle_input)
    except BadInput as e:
        return layout(DAY03_TITLE, DAY03_CSS + f"<div class='bad'><strong>Bad Input:</strong> {escape(str(e))}</div>"
                      + day03_form(puzzle_input), status=400, stars=2)
    return layout(DAY03_TITLE, DAY03_CSS + DAY03_STORY + "<h2>Your forest</h2>" + day03_summary(grid)
                  + day03_viewer(grid) + day03_form(puzzle_input), stars=2)


# ---------------- Day 4: Perilous Pier ----------------

import day04

DAY04_TITLE = "Day 4: Perilous Pier"
DAY04_STORY = """<p class="lede">The train, a little longer after every stop, pulls up beside the shipping containers
of a top secret North Pole port, where the Elves are after a shipment of parabolas. The weather has left the
containers in disarray and their color barcodes too damaged to read in places. Every barcode has to be reprinted,
on a printer that charges per instruction rather than per color printed: each instruction is one color, and the
printer repeats the list until the barcode is long enough. Illegible colors can come out as anything, so the
question is how short the list can be.</p>"""

DAY04_CSS = """<style>
  .wrap-box { overflow: auto; max-height: 30rem; background: #f6f1e6; border-radius: 8px; padding: .6rem;
              text-align: center; }
  .size-readout { font-family: ui-monospace, Menlo, monospace; font-size: 1.05rem; margin: .6rem 0 .2rem;
                  overflow-wrap: anywhere; }
  .size-readout b { color: var(--cane); } .size-readout .ok { color: var(--pine); }
  .size-readout .ins { font-weight: bold; letter-spacing: .08em; }
  .legend { display: flex; gap: 1.2rem; flex-wrap: wrap; font-size: .85rem; color: #555; margin: .3rem 0 .6rem; }
  .legend i { display: inline-block; width: .9rem; height: .9rem; border-radius: 2px; vertical-align: -.1rem;
              margin-right: .3rem; }
  .chart { display: block; width: 100%; height: 90px; cursor: pointer; background: #f6f1e6; border-radius: 8px; }
  .controls { display: flex; gap: .5rem; align-items: center; flex-wrap: wrap; margin-top: .6rem; }
  .controls input[type=range] { flex: 1; min-width: 12rem; }
  .controls button { padding: .35rem .8rem; }
</style>"""

# a demo barcode for the page before anyone pastes their own: the Part B example from the puzzle
DAY04_DEMO = day04.EXAMPLE_B[0]
# every size gets tried against the whole barcode, so keep pasted ones around the size of the real one
DAY04_MAX_COLORS = 20_000
DAY04_LETTERS = "roygbv"


def validate_day04(text: str) -> list[str]:
    """Strict: only r o y g b v (any case), '?' and line breaks. Returns the lines, lower case. Raises BadInput."""
    if len(text) > MAX_CHARS:
        raise BadInput(f"input is {len(text):,} characters; the limit is {MAX_CHARS:,}.")
    rows = day04.parse(text.lower())
    if not rows:
        raise BadInput("nothing was pasted.")
    for n, row in enumerate(rows, start=1):
        bad = next((c for c in row if c not in DAY04_LETTERS + "?"), None)
        if bad is not None:
            raise BadInput(f"line {n} contains {bad!r}. Only the letters R, O, Y, G, B and V (upper or lower case) "
                           "and '?' for an illegible color are allowed.")
    colors = sum(len(row) for row in rows)
    if colors > DAY04_MAX_COLORS:
        raise BadInput(f"the barcode is {colors:,} colors long; the limit is {DAY04_MAX_COLORS:,}.")
    return rows


def day04_size(row: str) -> int:
    """Shortest instruction list for one barcode: the same rule as day04.shortest, done with bit masks.

    day04.shortest is quick on real puzzle input, but a hostile paste (20,000 legible colors that only fit at
    full length) keeps it busy for over a minute. Here each color's positions are one big integer; folding it
    every `size` bits gives the slots that color lands in, and two colors sharing a slot is a clash.
    """
    where = [int(row.translate({ord(c): "1" if c == letter else "0" for c in set(row)})[::-1], 2)
             for letter in set(row) - {"?"}]
    size = 1
    while True:
        mask, taken = (1 << size) - 1, 0
        for positions in where:
            slots = 0
            while positions:
                slots |= positions & mask
                positions >>= size
            if slots & taken:
                break
            taken |= slots
        else:
            return size
        size += 1


def day04_summary(rows: list[str]) -> str:
    joined = "".join(rows)
    legible = len(joined) - joined.count("?")
    total_a = sum(day04_size(row) for row in rows)
    size_b = day04_size(joined)
    return f"""<p class='stat'><strong>{legible:,}</strong> of <strong>{len(joined):,}</strong> colors are still legible.</p>
<table><thead><tr><th></th><th>Barcodes</th><th>Instructions</th></tr></thead>
<tbody><tr><td>Part A: every line is its own barcode</td><td>{len(rows):,}</td><td>{total_a:,}</td></tr>
<tr><td>Part B: the whole document is one barcode</td><td>1</td><td>{size_b:,}</td></tr></tbody></table>"""


DAY04_JS = r"""
(() => {
  const D = __DATA__;
  const $ = id => document.getElementById(id);
  const S = D.barcode, N = S.length, BEST = D.best, MAXK = D.maxK;
  const BIT = { r: 1, o: 2, y: 4, g: 8, b: 16, v: 32 };
  const LETTER = { 1: "r", 2: "o", 4: "y", 8: "g", 16: "b", 32: "v" };
  const CANE = "#b3262e", dpr = window.devicePixelRatio || 1;

  // only the legible colors matter: where they are, and which color (as one bit each)
  const pos = [], bit = [];
  for (let i = 0; i < N; i++) if (BIT[S[i]]) { pos.push(i); bit.push(BIT[S[i]]); }

  // slot s of a size-k list prints positions s, s+k, s+2k...; masks[s] collects the colors asked of it.
  // More than one bit set means two different colors: that slot clashes.
  const buffer = new Uint8Array(MAXK);
  function masks(k) {
    buffer.fill(0, 0, k);
    for (let j = 0; j < pos.length; j++) buffer[pos[j] % k] |= bit[j];
    return buffer;
  }
  const clashes = new Int32Array(MAXK + 1);
  for (let k = 1; k <= MAXK; k++) {
    const m = masks(k);
    let count = 0;
    for (let s = 0; s < k; s++) if (m[s] & (m[s] - 1)) count++;
    clashes[k] = count;
  }

  // ---- chart: share of slots that clash, for every size ----
  const chart = $("p-chart"), cctx = chart.getContext("2d");
  const CW = chart.clientWidth, CH = chart.clientHeight, buckets = Math.min(MAXK, CW);
  chart.width = CW * dpr; chart.height = CH * dpr; cctx.scale(dpr, dpr);
  const bucketOf = size => Math.min(buckets - 1, Math.floor((size - 1) * buckets / MAXK));
  const firstIn = b => Math.floor(b * MAXK / buckets) + 1;
  const lastIn = b => Math.max(firstIn(b), Math.floor((b + 1) * MAXK / buckets));
  function drawChart() {
    cctx.clearRect(0, 0, CW, CH);
    const bw = CW / buckets, pad = bw >= 4 ? 1 : 0, top = 6, base = CH - 10;
    for (let b = 0; b < buckets; b++) {
      let sum = 0, clean = false;
      for (let size = firstIn(b); size <= lastIn(b); size++) {
        sum += clashes[size] / size;
        if (!clashes[size]) clean = true;
      }
      const share = sum / (lastIn(b) - firstIn(b) + 1), h = share * (base - top);
      // a clean size leaves a gap in the bars, even when it shares its pixel with sizes that clash
      if (clean) { cctx.fillStyle = "#1f5132"; cctx.fillRect(b * bw, base + 2, Math.max(3, bw - pad), 8); }
      else { cctx.fillStyle = "rgba(179,38,46,.8)"; cctx.fillRect(b * bw, base - h, bw - pad, h); }
    }
    const at = bucketOf(k);
    cctx.fillStyle = "#2b2b2b"; cctx.fillRect(at * bw + (bw - pad) / 2 - 1, 0, 2, base);
  }
  chart.onclick = e => {
    const b = Math.max(0, Math.min(buckets - 1, Math.floor(e.offsetX * buckets / CW)));
    // a click on a bucket with a clean size in it means that size
    let size = firstIn(b);
    for (let c = firstIn(b); c <= lastIn(b); c++) if (!clashes[c]) { size = c; break; }
    stop(); show(size);
  };

  // ---- the barcode, wrapped at the chosen size ----
  const canvas = $("p-canvas"), ctx = canvas.getContext("2d"), box = $("p-box");
  let k = 1, timer = null;

  function show(next) {
    k = Math.max(1, Math.min(MAXK, next)); $("p-slider").value = k;
    const m = masks(k), rows = Math.ceil(N / k);
    // as big as fits the box, both ways; huge barcodes fall back to tiny cells and scrolling
    const avail = box.clientWidth - 20;
    const cell = Math.max(2, Math.min(28, Math.floor(Math.min(avail / k, 440 / (rows + 1.5)))));
    const most = Math.floor(16000 / (cell * dpr));
    const cols = Math.min(k, most), shown = Math.min(rows, most - 2);
    const gap = cell >= 8 ? 1 : 0, sep = Math.max(4, Math.round(cell / 2)), top = cell + sep;
    canvas.width = cols * cell * dpr; canvas.height = (top + shown * cell) * dpr;
    canvas.style.width = `${cols * cell}px`; canvas.style.height = `${top + shown * cell}px`;
    ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
    ctx.font = `bold ${Math.round(cell * .55)}px ui-monospace, Menlo, monospace`;
    ctx.textAlign = "center"; ctx.textBaseline = "middle";
    const label = (text, x, y, colour) => {
      if (cell < 16) return;
      ctx.fillStyle = colour; ctx.fillText(text, x + (cell - gap) / 2, y + (cell - gap) / 2 + 1);
    };

    // top row: what each slot has to print
    for (let s = 0; s < cols; s++) {
      const bad = m[s] & (m[s] - 1), x = s * cell;
      ctx.fillStyle = bad ? CANE : m[s] ? D.hex[LETTER[m[s]]] : "#ffffff";
      ctx.fillRect(x, 0, cell - gap, cell - gap);
      if (!m[s] && cell >= 8) { ctx.strokeStyle = "#b9b0a0"; ctx.lineWidth = 1; ctx.strokeRect(x + .5, .5, cell - gap - 1, cell - gap - 1); }
      if (bad) label("✕", x, 0, "#fff");
      else if (m[s]) label(LETTER[m[s]].toUpperCase(), x, 0, LETTER[m[s]] === "y" ? "#2b2b2b" : "#fff");
    }
    // below: the barcode, one chunk per row, so each column is one slot's workload
    for (let r = 0; r < shown; r++) for (let c = 0; c < cols; c++) {
      const i = r * k + c;
      if (i >= N) break;
      const ch = S[i], bad = m[c] & (m[c] - 1), x = c * cell, y = top + r * cell;
      ctx.fillStyle = BIT[ch] ? D.hex[ch] : bad ? "#f1c9c9" : "#e6dfd2";
      ctx.fillRect(x, y, cell - gap, cell - gap);
      if (BIT[ch]) label(ch.toUpperCase(), x, y, ch === "y" ? "#2b2b2b" : "#fff");
    }

    const n = clashes[k];
    let html = `Size <b>${k.toLocaleString()}</b>: `;
    if (n) {
      html += `<b>${n.toLocaleString()}</b> of ${k.toLocaleString()} slot${k === 1 ? "" : "s"} asked for two different colors`;
    } else {
      const ins = [];
      for (let s = 0; s < Math.min(k, 80); s++) ins.push(m[s]
        ? `<span style="color:${D.hex[LETTER[m[s]]]}">${LETTER[m[s]].toUpperCase()}</span>` : `<span style="color:#aaa">·</span>`);
      html += `<span class="ok">no slot clashes${k === BEST ? ", and nothing shorter works" : `, but ${BEST.toLocaleString()} is shorter`}</span>` +
        `<br>instructions: <span class="ins">${ins.join("")}${k > 80 ? "…" : ""}</span>`;
    }
    if (cols < k || shown < rows) html += `<br><span class="fine">drawing the first ${cols.toLocaleString()} slots and ${shown.toLocaleString()} rows</span>`;
    $("p-readout").innerHTML = html;
    drawChart();
  }

  function stop() { clearInterval(timer); timer = null; $("p-play").textContent = "▶ Play"; }
  $("p-prev").onclick = () => { stop(); show(k - 1); };
  $("p-next").onclick = () => { stop(); show(k + 1); };
  $("p-best").onclick = () => { stop(); show(BEST); };
  $("p-slider").oninput = e => { stop(); show(+e.target.value); };
  $("p-play").onclick = () => {
    if (timer) return stop();
    if (k >= BEST) show(1);
    const stride = Math.max(1, Math.ceil(BEST / 150)), steps = Math.ceil((BEST - k) / stride);
    $("p-play").textContent = "⏸ Pause";
    timer = setInterval(() => { show(Math.min(BEST, k + stride)); if (k >= BEST) stop(); },
                        Math.max(30, Math.min(350, 4000 / Math.max(1, steps))));
  };
  show(1);
})();
"""


def day04_viewer(rows: list[str], heading: str = "Wrap the barcode") -> str:
    barcode = "".join(rows)
    best = day04_size(barcode)
    # go far enough past the answer to show that its multiples work too
    max_k = min(len(barcode), max(2 * best, best + 8))
    data = json.dumps({"barcode": barcode, "best": best, "maxK": max_k,
                       "hex": {c.lower(): h for c, h in COLOR_HEX.items()}})
    swatches = "".join(f"<i style='background:{h};margin-right:1px'></i>" for h in COLOR_HEX.values())
    return f"""<h2>{escape(heading)}</h2>
<p>Pick a size for the list of instructions. The barcode is wrapped into rows that many colors wide, so each column
holds everything one instruction slot has to print. A slot can only print one color: if its column holds two
different colors, that size is out. The shortest size where every column agrees is the answer, and nobody ever
had to guess the instructions.</p>
<div class="size-readout" id="p-readout"></div>
<div class="legend"><span>{swatches} legible color</span>
  <span><i style="background:#e6dfd2"></i>illegible</span>
  <span><i style="background:#b3262e"></i>slot asked for two colors</span>
  <span><i style="background:#fff;outline:1px solid #b9b0a0"></i>free slot (any color)</span></div>
<div class="wrap-box" id="p-box"><canvas id="p-canvas"></canvas></div>
<div class="controls">
  <button type="button" id="p-prev">◀</button>
  <input type="range" id="p-slider" min="1" max="{max_k}" value="1">
  <button type="button" id="p-next">▶</button>
  <button type="button" id="p-play">▶ Play</button>
  <button type="button" id="p-best">Shortest</button>
</div>
<h3>Every size at once</h3>
<p class="fine">Share of slots that clash at each size from 1 to {max_k:,}. Green marks a size where nothing
clashes. Click to jump there.</p>
<canvas class="chart" id="p-chart"></canvas>
<script>{DAY04_JS.replace("__DATA__", data)}</script>"""


def day04_form(text: str = "") -> str:
    return f"""<h2>Reprint your own barcode</h2>
<p>Paste a document of damaged barcodes (<code>r o y g b v</code>, with <code>?</code> for an illegible color),
up to {DAY04_MAX_COLORS:,} colors, to count the instructions and wrap it at any size.</p>
<form method="post" action="/day/4">
  <textarea name="puzzle_input" placeholder="rro??&#10;?g&#10;?g???">{escape(text)}</textarea>
  <p><button type="submit">Warm up the printer</button></p>
</form>"""


@router.get("/day/4", response_class=HTMLResponse)
def day04_page():
    try:
        mine = "<h2>My barcodes</h2>" + day04_summary(day04.parse(aoc.get_day(4).input))
    except AocdError as e:
        mine = f"<div class='bad'>Couldn't load my barcodes: {escape(str(e))}</div>"
    demo = day04.parse(DAY04_DEMO)
    return layout(DAY04_TITLE, DAY04_CSS + DAY04_STORY + mine
                  + day04_viewer(demo, "Wrap the barcode: the example from the puzzle") + day04_form(), stars=2)


@router.post("/day/4", response_class=HTMLResponse)
def day04_submit(puzzle_input: str = Form(default="")):
    try:
        rows = validate_day04(puzzle_input)
    except BadInput as e:
        return layout(DAY04_TITLE, DAY04_CSS + f"<div class='bad'><strong>Bad Input:</strong> {escape(str(e))}</div>"
                      + day04_form(puzzle_input), status=400, stars=2)
    return layout(DAY04_TITLE, DAY04_CSS + DAY04_STORY + "<h2>Your barcode</h2>" + day04_summary(rows)
                  + day04_viewer(rows) + day04_form(puzzle_input), stars=2)


# ---------------- Day 5: Rhythmic Factory ----------------

import day05

DAY05_TITLE = "Day 5: Rhythmic Factory"
DAY05_STORY = """<p class="lede">Out of the mountain pass, the train pulls in at a huge manufacturing facility to take on
tanks of magic smoke. In one room a group of Elves can't work out how to enter a cook time for their lunch, because
this is a fancy microwave: the screen starts at 0, and instead of digits its buttons append numbers, multiply, divide,
swap digits, switch to octal or backspace. The Elves want to know every number they can get it to show.</p>"""

DAY05_CSS = """<style>
  .mw { display: grid; grid-template-columns: 1fr 15rem; gap: .9rem; max-width: 44rem; margin: 1rem auto;
        padding: 1rem; border-radius: 16px; background: linear-gradient(#50565d, #2f3338);
        box-shadow: inset 0 0 0 3px #1d2023, 0 6px 16px rgba(0,0,0,.3); }
  .mw-door { min-height: 15rem; display: grid; place-items: center; border-radius: 10px; border: 3px solid #5d646c;
             background: #16181b radial-gradient(#30353b 1px, transparent 1.6px) 0 0 / 8px 8px;
             transition: box-shadow .25s; }
  .mw.on .mw-door { box-shadow: inset 0 0 70px rgba(232,185,35,.6); }
  .mw-food { font-size: 4.5rem; transition: transform .45s; }
  .mw-panel { display: flex; flex-direction: column; gap: .6rem; }
  .mw-screen { background: #0b120c; color: #7cfc9a; font-family: ui-monospace, Menlo, monospace; font-size: 2.4rem;
               text-align: right; padding: .25rem .7rem; border-radius: 8px; letter-spacing: .12em;
               box-shadow: inset 0 0 8px #000; text-shadow: 0 0 8px rgba(124,252,154,.7); }
  .mw-screen.nope { color: #ff8a80; text-shadow: 0 0 8px rgba(255,138,128,.8); animation: mw-shake .3s; }
  @keyframes mw-shake { 25% { transform: translateX(-4px); } 75% { transform: translateX(4px); } }
  .mw-keys { display: grid; grid-template-columns: repeat(3, 1fr); gap: .4rem; }
  .mw-keys button, .mw-clear { background: #e9e4d8; color: #2b2b2b; font-family: ui-monospace, Menlo, monospace;
               font-size: .95rem; padding: .55rem .2rem; border-radius: 6px; box-shadow: 0 2px 0 #8d887c; }
  .mw-keys button:hover { background: #fff; }
  .mw-keys button:active, .mw-clear:active { transform: translateY(2px); box-shadow: none; }
  button.mw-clear { background: var(--cane); color: #fff; margin-top: auto; }
  @media (max-width: 36rem) { .mw { grid-template-columns: 1fr; } .mw-door { min-height: 9rem; } }
  .mw-note { font-family: ui-monospace, Menlo, monospace; font-size: 1rem; min-height: 3.2em; overflow-wrap: anywhere; }
  .mw-note b { color: var(--cane); } .mw-note .ok { color: var(--pine); }
  .tally { font-family: ui-monospace, Menlo, monospace; font-size: 1.05rem; margin: .6rem 0 .2rem; }
  .tally b { color: var(--cane); }
  .legend { display: flex; gap: 1.2rem; flex-wrap: wrap; font-size: .85rem; color: #555; margin: .3rem 0 .6rem; }
  .legend i { display: inline-block; width: .9rem; height: .9rem; border-radius: 2px; vertical-align: -.1rem;
              margin-right: .3rem; }
  .map-box { background: #f6f1e6; border-radius: 8px; padding: .6rem; text-align: center; }
  .controls { display: flex; gap: .5rem; align-items: center; flex-wrap: wrap; margin-top: .6rem; }
  .controls button { padding: .35rem .8rem; }
</style>"""

DAY05_DEMO = day05.EXAMPLE[0]
# Part A tries every sequence of three presses, so keep the button count sensible
DAY05_MAX_BUTTONS = 20
DAY05_BUTTON = re.compile(r"\d{1,4}|\*\d{1,4}|/\d{1,4}|\d{1,4}->\d{1,4}|oct|bksp")


def validate_day05(text: str) -> list[str]:
    """Strict: a row of [buttons] in the six kinds the puzzle describes, nothing else. Raises BadInput."""
    if len(text) > MAX_CHARS:
        raise BadInput(f"input is {len(text):,} characters; the limit is {MAX_CHARS:,}.")
    if not text.strip():
        raise BadInput("nothing was pasted.")
    leftover = re.sub(r"\[[^\[\]]*]", "", text).strip()
    if leftover:
        shown = leftover if len(leftover) <= 40 else leftover[:40] + "…"
        raise BadInput(f"found {shown!r} outside a button. Every button goes in square brackets, like [9] [*9] [oct].")
    buttons = [b.strip().lower() for b in day05.parse(text)]
    if len(buttons) > DAY05_MAX_BUTTONS:
        raise BadInput(f"that is {len(buttons)} buttons; the limit is {DAY05_MAX_BUTTONS}.")
    for button in buttons:
        if not DAY05_BUTTON.fullmatch(button):
            raise BadInput(f"[{button}] isn't a button this microwave knows. The kinds are [A], [*A], [/A], [A->B], "
                           "[oct] and [bksp], where A and B are whole numbers of up to four digits.")
        if button.startswith("/") and int(button[1:]) == 0:
            raise BadInput(f"[{button}] would divide by zero.")
    return buttons


def day05_summary(buttons: list[str]) -> str:
    three = set(day05.reachable(buttons, 3))
    every = day05.every_number(buttons)
    return f"""<p class='stat'><strong>{len(buttons)}</strong> buttons.</p>
<table><thead><tr><th></th><th>Numbers</th><th>Sum</th></tr></thead>
<tbody><tr><td>Part A: at most three presses</td><td>{len(three):,}</td><td>{sum(three):,}</td></tr>
<tr><td>Part B: any number of presses, four-digit screen</td><td>{len(every):,}</td><td>{sum(every):,}</td></tr></tbody></table>"""


DAY05_JS = r"""
(() => {
  const D = __DATA__;
  const $ = id => document.getElementById(id), LIMIT = 9999, fmt = n => n.toLocaleString();

  // the same six buttons as day05.press
  function press(v, b) {
    if (b === "oct") return parseInt(v.toString(8), 10);
    if (b === "bksp") return Math.floor(v / 10);
    if (b[0] === "*") return v * +b.slice(1);
    if (b[0] === "/") return Math.floor(v / +b.slice(1));
    if (b.includes("->")) { const [from, to] = b.split("->"); return parseInt(String(v).split(from).join(to), 10); }
    return parseInt(String(v) + b, 10);
  }

  // every number the four-digit screen can show, in the order a row-by-row search finds them
  // (fewest[n] is the fewest presses that get to n, so the order runs from few presses to many)
  const reach = new Uint8Array(LIMIT + 1), fewest = new Uint16Array(LIMIT + 1), order = [0];
  reach[0] = 1;
  for (let i = 0; i < order.length; i++) for (const b of D.buttons) {
    const after = press(order[i], b);
    if (after <= LIMIT && !reach[after]) { reach[after] = 1; fewest[after] = fewest[order[i]] + 1; order.push(after); }
  }
  // within[d] = how many numbers are at most d presses from 0; they are the first within[d] of the order
  const within = [0, 1, 2, 3].map(d => order.filter(n => fewest[n] <= d).length);

  const seen = new Uint8Array(LIMIT + 1);
  let value = 0, count = 1, presses = [], turns = 0, timer = null, filled = 0;
  seen[0] = 1;

  // ---- the map: one cell per number, 100 to a row ----
  const canvas = $("m-map"), ctx = canvas.getContext("2d"), dpr = window.devicePixelRatio || 1;
  const cell = Math.max(2, Math.min(6, Math.floor(($("m-box").clientWidth - 20) / 100))), gap = cell >= 4 ? 1 : 0;
  canvas.width = canvas.height = 100 * cell * dpr;
  canvas.style.width = canvas.style.height = `${100 * cell}px`;
  ctx.scale(dpr, dpr);
  function drawMap() {
    ctx.fillStyle = "#f6f1e6"; ctx.fillRect(0, 0, 100 * cell, 100 * cell);
    for (let n = 0; n <= LIMIT; n++) {
      ctx.fillStyle = n === value ? "#b3262e" : seen[n] ? "#1f5132" : reach[n] ? "#b9cdb2" : "#e9e2d3";
      ctx.fillRect((n % 100) * cell, Math.floor(n / 100) * cell, cell - gap, cell - gap);
    }
    // ring the current number so it can be found on a busy map
    ctx.strokeStyle = "#b3262e"; ctx.lineWidth = 2;
    ctx.strokeRect((value % 100) * cell - 3, Math.floor(value / 100) * cell - 3, cell - gap + 6, cell - gap + 6);
  }
  canvas.onmousemove = e => {
    const n = Math.floor(e.offsetY / cell) * 100 + Math.floor(e.offsetX / cell);
    if (n < 0 || n > LIMIT) return;
    $("m-hover").textContent = `${fmt(n)}: ` + (n === value ? "on the screen now" : seen[n] ? "found"
      : reach[n] ? "can be reached, not found yet" : "can't be reached with these buttons");
  };
  canvas.onmouseleave = () => { $("m-hover").textContent = "Hover over the map to check a number."; };

  function tally() {
    $("m-tally").innerHTML = `Found <b>${fmt(count)}</b> of the <b>${fmt(order.length)}</b> numbers this microwave can show.`;
    const shown = presses.slice(-24).map(b => `[${b}]`).join("");
    $("m-seq").textContent = presses.length
      ? `${fmt(presses.length)} press${presses.length === 1 ? "" : "es"}: ${presses.length > 24 ? "…" : ""}${shown}` : "No presses yet.";
    drawMap();
  }
  function note(html) { $("m-note").innerHTML = html; }

  function push(b) {
    const before = value, after = press(value, b), screen = $("m-screen");
    presses.push(b);
    if (after > LIMIT) {
      screen.classList.remove("nope"); void screen.offsetWidth; screen.classList.add("nope");
      note(`[${b}] would show <b>${fmt(after)}</b>, which is more than four digits, so nothing happens.`);
    } else {
      value = after; screen.classList.remove("nope"); screen.textContent = value;
      const fresh = !seen[value];
      if (fresh) { seen[value] = 1; count++; }
      note(`[${b}]: ${fmt(before)} → <b>${fmt(value)}</b>` + (fresh ? ` <span class="ok">· a new number</span>`
        : before === value ? " · no change" : " · been here before"));
    }
    $("m-food").style.transform = `rotate(${++turns * 40}deg)`;
    $("m-mw").classList.add("on"); setTimeout(() => $("m-mw").classList.remove("on"), 350);
    tally();
  }

  for (const b of D.buttons) {
    const key = document.createElement("button");
    key.type = "button"; key.textContent = b; key.onclick = () => push(b);
    $("m-keys").appendChild(key);
  }
  $("m-clear").onclick = () => {
    value = 0; presses = []; $("m-screen").classList.remove("nope"); $("m-screen").textContent = 0;
    note("Cleared. The numbers you have found stay on the map."); tally();
  };

  // ---- let the page do the pressing: one row per number, in the order they were found ----
  function stop() { clearInterval(timer); timer = null; $("m-auto").textContent = "▶ Find them all"; }
  $("m-auto").onclick = () => {
    if (timer) return stop();
    if (count >= order.length) return;
    $("m-auto").textContent = "⏸ Pause";
    const stride = Math.max(1, Math.ceil(order.length / 240));
    timer = setInterval(() => {
      for (let k = 0; k < stride && filled < order.length; k++, filled++)
        if (!seen[order[filled]]) { seen[order[filled]] = 1; count++; }
      note(`Pressing every button on every number found so far: ${fmt(filled)} of ${fmt(order.length)} done.`);
      tally();
      if (filled >= order.length) { stop(); note(`Nothing new turns up any more: all <b>${fmt(order.length)}</b> numbers found.`); }
    }, 30);
  };
  // Part A's question on this screen: wipe everything, then light up 0, 1, 2 and 3 presses from 0 in turn
  $("m-three").onclick = () => {
    stop(); value = 0; presses = []; $("m-screen").classList.remove("nope"); $("m-screen").textContent = 0;
    seen.fill(0); count = 0; filled = 0;
    let d = 0;
    const step = () => {
      for (; filled < within[d]; filled++) { seen[order[filled]] = 1; count++; }
      note(d === 0 ? "No presses yet: just the 0 the screen starts on."
        : `Within ${d} press${d === 1 ? "" : "es"} of 0: <b>${fmt(count)}</b> number${count === 1 ? "" : "s"}.`);
      tally();
      if (++d > 3) stop();
    };
    step(); timer = setInterval(step, 700);
  };
  $("m-forget").onclick = () => {
    stop(); seen.fill(0); seen[value] = 1; count = 1; filled = 0;
    note("Map wiped. Only the number on the screen is marked."); tally();
  };

  note("Press a button to start cooking."); canvas.onmouseleave(); tally();
})();
"""


def day05_microwave(buttons: list[str], heading: str = "The microwave") -> str:
    data = json.dumps({"buttons": buttons})
    return f"""<h2>{escape(heading)}</h2>
<p>Press away. The screen holds four digits, so a press that would need a fifth does nothing, as in Part B.</p>
<div class="mw" id="m-mw">
  <div class="mw-door"><div class="mw-food" id="m-food">🍲</div></div>
  <div class="mw-panel">
    <div class="mw-screen" id="m-screen">0</div>
    <div class="mw-keys" id="m-keys"></div>
    <button type="button" class="mw-clear" id="m-clear">CLEAR</button>
  </div>
</div>
<div class="mw-note"><span id="m-note"></span><br><span class="fine" id="m-seq"></span></div>
<h3>Every number it can show</h3>
<p>One cell per number, 0 at the top left and 9,999 at the bottom right, 100 to a row. How you reached a number
never matters, only that you got there, so finding them all means pressing every button once on each number found.</p>
<div class="tally" id="m-tally"></div>
<div class="legend"><span><i style="background:#b3262e"></i>on the screen</span>
  <span><i style="background:#1f5132"></i>found</span>
  <span><i style="background:#b9cdb2"></i>reachable, not found yet</span>
  <span><i style="background:#e9e2d3"></i>can't be reached</span></div>
<div class="map-box" id="m-box"><canvas id="m-map"></canvas></div>
<p class="fine" id="m-hover"></p>
<div class="controls">
  <button type="button" id="m-three">▶ Three presses</button>
  <button type="button" id="m-auto">▶ Find them all</button>
  <button type="button" id="m-forget">Wipe the map</button>
</div>
<script>{DAY05_JS.replace("__DATA__", data)}</script>"""


def day05_form(text: str = "") -> str:
    return f"""<h2>Wire up your own microwave</h2>
<p>List the buttons in square brackets, up to {DAY05_MAX_BUTTONS} of them: <code>[A]</code> appends,
<code>[*A]</code> multiplies, <code>[/A]</code> divides and rounds down, <code>[A->B]</code> swaps digits,
<code>[oct]</code> switches to octal and <code>[bksp]</code> removes the last digit.</p>
<form method="post" action="/day/5">
  <textarea name="puzzle_input" style="height:5rem" placeholder="[9] [*9] [/2] [1->9] [oct] [bksp]">{escape(text)}</textarea>
  <p><button type="submit">Plug it in</button></p>
</form>"""


@router.get("/day/5", response_class=HTMLResponse)
def day05_page():
    try:
        mine = "<h2>My microwave</h2>" + day05_summary(day05.parse(aoc.get_day(5).input))
    except AocdError as e:
        mine = f"<div class='bad'>Couldn't load my buttons: {escape(str(e))}</div>"
    demo = day05.parse(DAY05_DEMO)
    return layout(DAY05_TITLE, DAY05_CSS + DAY05_STORY + mine
                  + day05_microwave(demo, "The microwave from the puzzle's example") + day05_form(), stars=2)


@router.post("/day/5", response_class=HTMLResponse)
def day05_submit(puzzle_input: str = Form(default="")):
    try:
        buttons = validate_day05(puzzle_input)
    except BadInput as e:
        return layout(DAY05_TITLE, DAY05_CSS + f"<div class='bad'><strong>Bad Input:</strong> {escape(str(e))}</div>"
                      + day05_form(puzzle_input), status=400, stars=2)
    return layout(DAY05_TITLE, DAY05_CSS + DAY05_STORY + "<h2>Your microwave</h2>" + day05_summary(buttons)
                  + day05_microwave(buttons) + day05_form(puzzle_input), stars=2)
