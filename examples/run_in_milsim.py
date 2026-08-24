"""
The round trip: a frontline-pipeline scenario running inside the combat engine.

Export here, then run in the ENGINE's environment (it owns the geo stack):
    uv run frontline export --out scenario_frontline.yaml
    cd "../MilSim Project" && uv run python \
        "../frontline-pipeline/examples/run_in_milsim.py" \
        "../frontline-pipeline/scenario_frontline.yaml"

Five integrated steps on the live-data-seeded lattice. Everything printed is a pipeline
demonstration; the disclaimer in the scenario file is the load-bearing sentence.
"""

import sys
from pathlib import Path

import numpy as np
import yaml

MILSIM_SRC = Path(__file__).resolve().parents[2] / "MilSim Project" / "src"
sys.path.insert(0, str(MILSIM_SRC))


def main(path: str) -> None:
    doc = yaml.safe_load(open(path))
    print(f"scenario: {doc['meta']['generator']}  events={doc['meta']['n_events']}  "
          f"window={doc['meta']['window']}")
    print(f"DISCLAIMER: {doc['meta']['disclaimer']}\n")

    from libpysal.weights import lat2W
    import geopandas as gpd
    from milsim.hetero import assemble_hetero, step_hetero
    from milsim.spatial import build_grid
    from milsim.units import COMP_GERMAN_6TH, COMP_SOV_PINCER, N_TYPES

    nrows, ncols = doc["grid"]["nrows"], doc["grid"]["ncols"]
    blue2d = np.array(doc["blue_strength"], dtype=float)
    red2d = np.array(doc["red_strength"], dtype=float)

    n = nrows * ncols
    blue_units = blue2d.ravel()[:, None] * COMP_SOV_PINCER[None, :]
    red_units = red2d.ravel()[:, None] * COMP_GERMAN_6TH[None, :]

    grid = build_grid(nrows, ncols)
    W = lat2W(nrows, ncols, rook=False); W.transform = "R"
    rivers = gpd.GeoDataFrame(geometry=[], crs=grid.crs)
    t = assemble_hetero(nrows, ncols, grid, rivers, np.ones(n), W, blue_units, red_units)

    print("step | blue total | red total | contact cells")
    for s in range(5):
        lb, lr = step_hetero(t)
        contact = int(((lb > 1e-9) | (lr > 1e-9)).sum())
        print(f"  {s}  | {t.total_blue().sum():9.1f} | {t.total_red().sum():8.1f} | {contact}")
    print("\nround trip complete: live-data scenario -> combat-engine lattice -> stepped.")


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "scenario_frontline.yaml")
