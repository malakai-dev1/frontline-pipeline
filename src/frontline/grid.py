"""Grid-binning: events + front trace onto the lattice conventions the combat engine uses."""

from __future__ import annotations

from datetime import date

import numpy as np

from frontline.schema import ConflictEvent, FrontPoint, GridSummary

# Donetsk-axis working bbox (lon_min, lat_min, lon_max, lat_max) — a sector, not the war.
DONETSK_BBOX = (36.2, 47.4, 38.8, 49.0)


def bin_events(events: list[ConflictEvent], nrows: int = 16, ncols: int = 24,
               bbox: tuple[float, float, float, float] = DONETSK_BBOX) -> dict:
    """
    Per-cell intensity (event count, fatality sum) on an nrows x ncols lattice, row 0 =
    north — the same row-major convention as the combat engine's grids.
    """
    lon0, lat0, lon1, lat1 = bbox
    counts = np.zeros((nrows, ncols))
    fatal = np.zeros((nrows, ncols))
    kept = 0
    for e in events:
        if not (lon0 <= e.longitude <= lon1 and lat0 <= e.latitude <= lat1):
            continue
        c = min(int((e.longitude - lon0) / (lon1 - lon0) * ncols), ncols - 1)
        r_from_south = min(int((e.latitude - lat0) / (lat1 - lat0) * nrows), nrows - 1)
        r = nrows - 1 - r_from_south
        counts[r, c] += 1
        fatal[r, c] += e.fatalities
        kept += 1
    dates = [e.event_date for e in events] or [date.today()]
    return {
        "counts": counts, "fatalities": fatal,
        "summary": GridSummary(nrows=nrows, ncols=ncols, bbox=bbox, n_events=kept,
                               date_min=min(dates), date_max=max(dates)),
    }


def front_columns(front: list[FrontPoint], nrows: int = 16, ncols: int = 24,
                  bbox: tuple[float, float, float, float] = DONETSK_BBOX) -> np.ndarray:
    """
    Per-row front position: for each lattice row, the mean front-trace column crossing it.
    Rows the trace never crosses get the nearest crossed row's value (a front is continuous).
    """
    lon0, lat0, lon1, lat1 = bbox
    cols = np.full(nrows, np.nan)
    sums = np.zeros(nrows)
    ns = np.zeros(nrows)
    for p in front:
        if not (lon0 <= p.longitude <= lon1 and lat0 <= p.latitude <= lat1):
            continue
        r_from_south = min(int((p.latitude - lat0) / (lat1 - lat0) * nrows), nrows - 1)
        r = nrows - 1 - r_from_south
        c = (p.longitude - lon0) / (lon1 - lon0) * ncols
        sums[r] += c
        ns[r] += 1
    has = ns > 0
    cols[has] = sums[has] / ns[has]
    if not has.any():
        raise ValueError("front trace does not intersect the bbox")
    # fill gaps from nearest observed row
    idx = np.flatnonzero(has)
    for r in range(nrows):
        if np.isnan(cols[r]):
            cols[r] = cols[idx[np.argmin(np.abs(idx - r))]]
    return cols
