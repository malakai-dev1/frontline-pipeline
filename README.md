# frontline

**A live-conflict data pipeline: messy public sources in, a combat-model scenario out.**

This is the live companion to [stalingrad-combat-model](https://github.com/malakai-dev1/stalingrad-combat-model)
— that repo validates a combat model against history; this one demonstrates the other half of
the job: ingesting hostile, changing, third-party data and turning it into something a model
can load, defensively and reproducibly.

```
ACLED events ──┐
               ├─→ schema gate → 16×24 lattice (events binned, front traced) → scenario.yaml
ISW front line ┘                                                                    │
                                                     the combat engine loads it ←──┘
```

## What it does

- **Ingest** — ACLED conflict events (live, with your free key) and the ISW/CTP assessed
  front line (public ArcGIS layer). Every upstream is treated as hostile input: schema
  validation on every row, rejected rows counted and reported, loud failures — a transport
  error is never read as "no data".
- **Grid** — events and the front trace binned onto a row-major lattice matching the combat
  engine's conventions (Donetsk-axis sector by default).
- **Bridge** — `frontline export` emits a scenario YAML; `examples/run_in_milsim.py` runs it
  five steps through the combat engine. The scenario file carries its own disclaimer: this is
  an **uncalibrated pipeline demonstration**, not a model of the war, and the engine's WWII
  calibration transfers no claim to Ukraine.
- **Serve** — a thin FastAPI (`/health /events /grid /front`) over the same pipeline.

## Run it (offline, no keys)

```bash
uv sync --extra dev
uv run pytest              # 6 tests, all offline
make demo                  # sample events -> grid summary + scenario_frontline.yaml
uv run frontline serve     # API on :8000
```

The committed sample data is **synthetic and labelled as such** — schema-true, resembling a
front's event pattern, containing no licensed rows. Live pulls need `ACLED_EMAIL`/`ACLED_KEY`
(free registration) and credit ISW/CTP for the assessed-front geometry; neither source's raw
data is ever committed.

## Why it exists

A validated historical model proves research depth; a field role lives on dirty pipelines.
This repo is deliberately small: one loop, run end-to-end, with the failure handling visible.
