from contextlib import asynccontextmanager

from aocd.exceptions import AocdError, PuzzleLockedError
from fastapi import FastAPI, HTTPException, Path, Query
from fastapi.responses import HTMLResponse

import aoc
import pages


@asynccontextmanager
async def lifespan(app: FastAPI):
    aoc.check_session()
    yield


app = FastAPI(lifespan=lifespan)
app.include_router(pages.router)


@app.get("/", response_class=HTMLResponse)
async def root():
    return pages.layout(f"Advent of Code {aoc.YEAR}", '<h2>The train</h2><ul><li><a href="/day/1">Day 1: Dusty Shed</a> <span class="stars">★★</span></li></ul>')


# Plain `def` (not async) so FastAPI runs the blocking aocd download in a thread.
@app.get("/data/{day}")
def get_data(day: int = Path(ge=1, le=25), year: int = Query(default=aoc.YEAR)):
    try:
        d = aoc.get_day(day, year)
    except PuzzleLockedError as e:
        raise HTTPException(status_code=425, detail=str(e))
    except AocdError as e:
        raise HTTPException(status_code=502, detail=f"{type(e).__name__}: {e}")

    return {
        "year": d.year,
        "day": d.day,
        "input_line_count": len(d.input.splitlines()),
        "input_lines": d.input.splitlines(),
        "examples": [
            {
                "answer_a": ex.answer_a,
                "answer_b": ex.answer_b,
                "input_lines": ex.input.splitlines(),
            }
            for ex in d.examples
        ],
        "examples_error": d.examples_error,
    }


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(app, host="127.0.0.1", port=8000)
