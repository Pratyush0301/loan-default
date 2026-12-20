"""Read-only web service: aggregates, a scorer for typed-in values, and the built website."""

import json
import math
import os
import time
from collections import deque
from pathlib import Path

from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import JSONResponse
from fastapi.staticfiles import StaticFiles

from loandefault.scorer import Scorer

ROOT = Path(__file__).resolve().parents[2]
HEADERS = {
    "X-Content-Type-Options": "nosniff",
    "X-Frame-Options": "DENY",
    "Referrer-Policy": "strict-origin-when-cross-origin",
}


class RateLimiter:
    """At most `limit` requests per visitor in a sliding minute; in memory, one process."""

    def __init__(self, limit: int, window: float = 60.0, max_clients: int = 10_000):
        self.limit, self.window, self.max_clients = limit, window, max_clients
        self.hits: dict[str, deque] = {}

    def allow(self, client: str, now: float | None = None) -> bool:
        now = time.monotonic() if now is None else now
        if len(self.hits) >= self.max_clients and client not in self.hits:
            self.hits.clear()
        q = self.hits.setdefault(client, deque())
        while q and now - q[0] >= self.window:
            q.popleft()
        if len(q) >= self.limit:
            return False
        q.append(now)
        return True


def visitor(request: Request) -> str:
    """Behind the host's proxies the forwarded hop changes, so its own header comes first."""
    own = request.headers.get("cf-connecting-ip")
    if own:
        return own.strip()
    forwarded = request.headers.get("x-forwarded-for")
    if forwarded:
        return forwarded.split(",")[-1].strip()
    return request.client.host if request.client else "unknown"


def validate(body: dict, form: list[dict]) -> dict:
    """Turn the posted values into model inputs, or explain what is wrong."""
    fields = {f["key"]: f for f in form}
    unknown = sorted(set(body) - set(fields))
    if unknown:
        raise HTTPException(422, f"Unknown fields: {', '.join(unknown[:5])}")
    clean = {}
    for key, f in fields.items():
        value = body.get(key)
        if value is None or value == "":
            clean[key] = None
        elif f["type"] == "number":
            if (
                isinstance(value, bool)
                or not isinstance(value, int | float)
                or not math.isfinite(value)
            ):
                raise HTTPException(422, f"{f['label']} must be a number.")
            low, high = (1, 120) if key == "LoanDuration" else (-1e7, 1e7)
            if not low <= value <= high:
                raise HTTPException(422, f"{f['label']} must be between {low:g} and {high:g}.")
            clean[key] = float(value)
        else:
            if isinstance(value, bool):
                value = str(value)
            if not isinstance(value, str) or len(value) > 40:
                raise HTTPException(422, f"{f['label']} must be one of the listed choices.")
            clean[key] = value
    missing_core = [
        k for k in ("AppliedAmount", "LoanDuration", "IncomeTotal") if clean.get(k) is None
    ]
    if missing_core:
        raise HTTPException(422, "Requested amount, loan term and income are required.")
    return clean


def create_app(
    data_dir: Path | None = None, web: Path = ROOT / "web" / "dist", limit: int = 120
) -> FastAPI:
    data_dir = Path(data_dir or os.environ.get("LOANDEFAULT_DATA") or ROOT / "data" / "serving")
    site = json.loads((data_dir / "site.json").read_text("utf-8"))
    model = Scorer(json.loads((data_dir / "scorer.json").read_text("utf-8")))
    threshold = site["track"]["threshold"]
    app = FastAPI(title="Loan default demonstration", docs_url=None, redoc_url=None)
    limiter = RateLimiter(limit)

    @app.middleware("http")
    async def guard(request: Request, call_next):
        if request.url.path.startswith("/api/") and not limiter.allow(visitor(request)):
            return JSONResponse(
                {"detail": "Too many requests. Try again in a minute."},
                status_code=429,
                headers={"Retry-After": "60"},
            )
        if request.method == "POST" and int(request.headers.get("content-length") or 0) > 20_000:
            return JSONResponse({"detail": "Request too large."}, status_code=413)
        response = await call_next(request)
        response.headers.update(HEADERS)
        return response

    @app.get("/api/health")
    def health():
        return {"status": "ok", "data_through": site["meta"]["data_through"]}

    def section(name: str):
        def endpoint():
            return site[name]

        return endpoint

    for name in ("meta", "overview", "track", "simulator", "monitoring"):
        app.add_api_route(f"/api/{name}", section(name), methods=["GET"])

    @app.get("/api/scorer/form")
    def form():
        return site["form"]

    @app.post("/api/score")
    def score(body: dict):
        out = model.score(validate(body, site["form"]))
        out["risk"] = round(out["risk"], 4)
        out["percentile"] = round(out["percentile"], 3)
        out["declined_by_example_rule"] = out["risk"] >= threshold
        return out

    if web.exists():
        app.mount("/", StaticFiles(directory=web, html=True), name="web")
    return app


app = create_app() if (ROOT / "data" / "serving" / "site.json").exists() else None
