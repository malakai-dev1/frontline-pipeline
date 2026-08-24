"""
ISW/CTP assessed front line — public ArcGIS layer, fetched defensively, sampled locally.

The Critical Threats / ISW interactive map serves assessed-control polygons from public
ArcGIS FeatureServer layers. The layer URL drifts as they reorganise (that fragility is part
of what this repo demonstrates handling), so the endpoint is config, failures are loud, and a
committed DERIVED sample — a thinned front-line trace, credited to ISW/CTP — keeps the demo
running offline. The sample is derived assessment geometry (a line of lon/lats), not their
data files.
"""

from __future__ import annotations

import json
from pathlib import Path

import httpx

from frontline.schema import FrontPoint

SAMPLE_JSON = Path(__file__).resolve().parents[2] / "data" / "sample" / "front_sample.json"

# Config, not constant-by-pretence: expect to update this when the layer moves.
ISW_LAYER_QUERY = (
    "https://services9.arcgis.com/1cGSCanXBRLrLYbX/arcgis/rest/services/"
    "UkraineControlMapAO/FeatureServer/0/query"
)


def load_sample_front() -> list[FrontPoint]:
    pts = json.loads(SAMPLE_JSON.read_text())["front"]
    return [FrontPoint(longitude=p[0], latitude=p[1]) for p in pts]


def fetch_front(timeout: float = 30.0, max_points: int = 4000) -> list[FrontPoint]:
    """Live pull of the assessed-control boundary; loud failure, no silent sample fallback."""
    params = {"where": "1=1", "outFields": "*", "f": "geojson", "resultRecordCount": 50}
    with httpx.Client(timeout=timeout) as client:
        resp = client.get(ISW_LAYER_QUERY, params=params)
        resp.raise_for_status()
        gj = resp.json()
    pts: list[FrontPoint] = []
    for feat in gj.get("features", []):
        geom = feat.get("geometry") or {}
        coords = geom.get("coordinates") or []
        stack = [coords]
        while stack and len(pts) < max_points:
            c = stack.pop()
            if isinstance(c, (list, tuple)) and c and isinstance(c[0], (int, float)) and len(c) >= 2:
                pts.append(FrontPoint(longitude=float(c[0]), latitude=float(c[1])))
            elif isinstance(c, (list, tuple)):
                stack.extend(c)
    if not pts:
        raise RuntimeError("ISW layer returned no geometry — endpoint likely moved; update ISW_LAYER_QUERY")
    return pts
