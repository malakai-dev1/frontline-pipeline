"""Thin API over the pipeline — the running-thing half of dirty-data-to-running-thing."""

from __future__ import annotations

from fastapi import FastAPI

from frontline.grid import bin_events, front_columns
from frontline.ingest import load_sample
from frontline.isw import load_sample_front

app = FastAPI(title="frontline", description="Conflict-data pipeline demo (offline sample mode)")


@app.get("/health")
def health() -> dict:
    return {"ok": True}


@app.get("/events")
def events(limit: int = 100) -> dict:
    r = load_sample()
    return {"source": r.source, "rejected": r.rejected,
            "events": [e.model_dump(mode="json") for e in r.events[:limit]]}


@app.get("/grid")
def grid() -> dict:
    r = load_sample()
    g = bin_events(r.events)
    return {"summary": g["summary"].model_dump(mode="json"),
            "counts": g["counts"].tolist()}


@app.get("/front")
def front() -> dict:
    cols = front_columns(load_sample_front())
    return {"front_col_by_row": [round(float(c), 2) for c in cols]}
