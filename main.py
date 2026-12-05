import logging
import os
import secrets
from contextlib import asynccontextmanager
from urllib.parse import urlencode

from aocd.exceptions import AocdError, PuzzleLockedError
from fastapi import FastAPI, HTTPException, Path, Query, Request
from fastapi.responses import HTMLResponse, JSONResponse, RedirectResponse

import aoc
import pages


log = logging.getLogger("uvicorn.error")

# Owner-only pages (my raw puzzle input) sit behind a shared secret. Low stakes, so: a key in an
# env var, accepted once via ?key=..., then remembered in a cookie. Everyone else gets a 404.
DATA_KEY = os.getenv("DATA_KEY", "")
KEY_COOKIE = "aoc_data_key"
OWNER_ONLY_PREFIXES = ("/data", "/solve")
# Railway sets this; when it's missing we're on my laptop, where the server only listens on 127.0.0.1.
ON_RAILWAY = bool(os.getenv("RAILWAY_ENVIRONMENT_ID"))


def is_data_key(value: str | None) -> bool:
    # fails closed when DATA_KEY isn't set; compare_digest avoids leaking the key through timing
    return bool(DATA_KEY and value) and secrets.compare_digest(value.encode(), DATA_KEY.encode())


@asynccontextmanager
async def lifespan(app: FastAPI):
    aoc.check_session()
    if not ON_RAILWAY:
        log.info("Running locally: /data and /solve are open")
    elif DATA_KEY:
        log.info("DATA_KEY set: /data and /solve are owner-only")
    else:
        log.warning("DATA_KEY not set: /data and /solve return 404 for everyone")
    yield


app = FastAPI(lifespan=lifespan)
app.include_router(pages.router)


@app.middleware("http")
async def owner_only(request: Request, call_next):
    if not ON_RAILWAY or not request.url.path.startswith(OWNER_ONLY_PREFIXES):
        return await call_next(request)

    if is_data_key(request.query_params.get("key")):
        # remember the key in a cookie, then reload without it so it doesn't linger in the URL bar
        rest = [(k, v) for k, v in request.query_params.multi_items() if k != "key"]
        response = RedirectResponse(request.url.path + (f"?{urlencode(rest)}" if rest else ""), status_code=303)
        response.set_cookie(KEY_COOKIE, DATA_KEY, max_age=60 * 60 * 24 * 60,
                            httponly=True, secure=True, samesite="lax")
        return response

    if is_data_key(request.cookies.get(KEY_COOKIE)):
        return await call_next(request)

    # same response as a route that doesn't exist
    return JSONResponse({"detail": "Not Found"}, status_code=404)


@app.get("/", response_class=HTMLResponse)
async def root():
    return pages.layout(f"Advent of Code {aoc.YEAR}: Solutions", '<h2>The train</h2><ul><li><a href="/day/1">Day 1: Dusty Shed</a> <span class="stars">★★</span></li><li><a href="/day/2">Day 2: Fulminating Farmland</a> <span class="stars">★★</span></li><li><a href="/day/3">Day 3: Foggy Forest</a> <span class="stars">★★</span></li><li><a href="/day/4">Day 4: Perilous Pier</a> <span class="stars">★★</span></li><li><a href="/day/5">Day 5: Rhythmic Factory</a> <span class="stars">★★</span></li></ul>')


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

    uvicorn.run("main:app", host="127.0.0.1", port=8000, reload=True)
