"""frontline CLI: fetch | grid | export | serve."""

from __future__ import annotations

import argparse
import sys


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(prog="frontline")
    sub = ap.add_subparsers(dest="cmd", required=True)
    f = sub.add_parser("fetch", help="live ACLED pull (needs ACLED_EMAIL/ACLED_KEY)")
    f.add_argument("--days", type=int, default=30)
    sub.add_parser("grid", help="bin the sample events and print the summary")
    e = sub.add_parser("export", help="emit a combat-engine scenario YAML from sample data")
    e.add_argument("--out", default="scenario_frontline.yaml")
    s = sub.add_parser("serve", help="run the API (sample mode)")
    s.add_argument("--port", type=int, default=8000)
    args = ap.parse_args(argv)

    if args.cmd == "fetch":
        from frontline.ingest import fetch_acled
        try:
            r = fetch_acled(days=args.days)
        except RuntimeError as err:
            print(f"error: {err}", file=sys.stderr)
            return 2
        print(r.summary())
    elif args.cmd == "grid":
        from frontline.grid import bin_events
        from frontline.ingest import load_sample
        r = load_sample()
        g = bin_events(r.events)
        print(r.summary())
        print(g["summary"].model_dump_json(indent=2))
    elif args.cmd == "export":
        from frontline.bridge import to_milsim_scenario
        from frontline.grid import bin_events, front_columns
        from frontline.ingest import load_sample
        from frontline.isw import load_sample_front
        r = load_sample()
        g = bin_events(r.events)
        cols = front_columns(load_sample_front())
        path = to_milsim_scenario(cols, g["counts"], g["summary"], args.out)
        print(f"scenario → {path}")
    elif args.cmd == "serve":
        import uvicorn
        uvicorn.run("frontline.api:app", port=args.port)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
