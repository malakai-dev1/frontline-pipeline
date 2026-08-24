"""
Ingest — ACLED live client + committed sample fallback, upstreams treated as hostile.

ACLED requires a (free) registered key and its terms restrict redistributing raw data, so:
  - live pulls need ACLED_EMAIL + ACLED_KEY in the environment and are never cached into git;
  - the committed sample (data/sample/events_sample.csv) is SYNTHETIC — schema-true, clearly
    labelled, resembling the Donetsk-axis event pattern without copying any ACLED row — so
    `make demo` works offline and nothing licensed lands in the repo.

Every row passes through the pydantic schema; rows that fail are counted and reported, never
silently dropped (a transport failure is not a verdict, and a parse failure is not absence).
"""

from __future__ import annotations

import csv
import os
from dataclasses import dataclass
from pathlib import Path

import httpx

from frontline.schema import ConflictEvent

ACLED_API = "https://api.acleddata.com/acled/read"
SAMPLE_CSV = Path(__file__).resolve().parents[2] / "data" / "sample" / "events_sample.csv"


@dataclass
class IngestResult:
    events: list[ConflictEvent]
    rejected: int
    source: str

    def summary(self) -> str:
        return f"{len(self.events)} events ({self.source}), {self.rejected} rejected by schema"


def _validate_rows(rows: list[dict], source: str) -> IngestResult:
    ok, bad = [], 0
    for r in rows:
        try:
            ok.append(ConflictEvent(
                event_date=r["event_date"],
                event_type=r.get("event_type", ""),
                latitude=float(r["latitude"]),
                longitude=float(r["longitude"]),
                fatalities=int(float(r.get("fatalities") or 0)),
                actor1=r.get("actor1", ""),
                source=source,
            ))
        except Exception:
            bad += 1
    return IngestResult(events=ok, rejected=bad, source=source)


def load_sample() -> IngestResult:
    with open(SAMPLE_CSV) as f:
        return _validate_rows(list(csv.DictReader(f)), source="sample")


def fetch_acled(country: str = "Ukraine", days: int = 30, limit: int = 5000,
                timeout: float = 30.0) -> IngestResult:
    """
    Live ACLED pull. Raises RuntimeError with a plain explanation when credentials are
    absent — a missing key must never silently degrade to the sample (the caller chooses).
    """
    email, key = os.environ.get("ACLED_EMAIL"), os.environ.get("ACLED_KEY")
    if not (email and key):
        raise RuntimeError(
            "ACLED credentials missing: set ACLED_EMAIL and ACLED_KEY "
            "(free registration at acleddata.com). Offline demo: use load_sample()."
        )
    params = {"email": email, "key": key, "country": country, "limit": limit,
              "event_date_where": "BETWEEN", "fields": "event_date|event_type|latitude|longitude|fatalities|actor1"}
    with httpx.Client(timeout=timeout) as client:
        resp = client.get(ACLED_API, params=params)
        resp.raise_for_status()
        payload = resp.json()
    rows = payload.get("data", [])
    return _validate_rows(rows, source="acled")
