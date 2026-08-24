"""
The bridge — emit a scenario the combat engine loads. The pipeline's whole point in one file.

to_milsim_scenario() converts a binned grid + front-position estimate into the YAML shape the
stalingrad-combat-model theatre builders consume: per-side strength fields seeded either side
of the assessed front, event intensity carried as a per-cell activity layer. Stated plainly in
the output itself: this is an UNCALIBRATED DEMONSTRATION of the data path — the engine's WWII
kill matrices say nothing about this war, and no Ukraine claim is made.
"""

from __future__ import annotations

from datetime import date

import numpy as np
import yaml

from frontline.schema import GridSummary


def to_milsim_scenario(front_cols: np.ndarray, counts: np.ndarray,
                       summary: GridSummary, out_path: str,
                       base_strength: float = 6.0) -> str:
    nrows, ncols = counts.shape
    blue = np.zeros((nrows, ncols))
    red = np.zeros((nrows, ncols))
    for r in range(nrows):
        f = front_cols[r]
        for c in range(ncols):
            if c < f - 0.5:
                blue[r, c] = base_strength          # west of the front
            elif c > f + 0.5:
                red[r, c] = base_strength           # east of the front
    activity = counts / counts.max() if counts.max() > 0 else counts

    doc = {
        "meta": {
            "generated": str(date.today()),
            "generator": "frontline-pipeline",
            "disclaimer": (
                "UNCALIBRATED PIPELINE DEMONSTRATION. Seeded from public assessed-front "
                "geometry and event density; the combat engine's WWII calibration does not "
                "transfer to this war and no analytical claim is made."
            ),
            "n_events": summary.n_events,
            "window": [str(summary.date_min), str(summary.date_max)],
            "bbox": list(summary.bbox),
        },
        "grid": {"nrows": nrows, "ncols": ncols},
        "blue_strength": np.round(blue, 2).tolist(),
        "red_strength": np.round(red, 2).tolist(),
        "activity": np.round(activity, 3).tolist(),
    }
    with open(out_path, "w") as f:
        yaml.safe_dump(doc, f, sort_keys=False)
    return out_path
