"""Offline pipeline: sample loads through the schema, bins deterministically, bridges to a
scenario the combat engine's conventions accept, and the API serves it all."""

import numpy as np
from fastapi.testclient import TestClient

from frontline.api import app
from frontline.bridge import to_milsim_scenario
from frontline.grid import bin_events, front_columns
from frontline.ingest import fetch_acled, load_sample
from frontline.isw import load_sample_front


def test_sample_loads_and_validates():
    r = load_sample()
    assert len(r.events) > 300 and r.source == "sample"
    assert all(e.actor1 == "SYNTHETIC SAMPLE" for e in r.events[:5])


def test_missing_acled_key_is_loud(monkeypatch):
    monkeypatch.delenv("ACLED_KEY", raising=False)
    monkeypatch.delenv("ACLED_EMAIL", raising=False)
    import pytest
    with pytest.raises(RuntimeError, match="ACLED credentials missing"):
        fetch_acled()


def test_binning_is_deterministic_and_inside_grid():
    r = load_sample()
    a, b = bin_events(r.events), bin_events(r.events)
    np.testing.assert_array_equal(a["counts"], b["counts"])
    assert a["counts"].sum() > 200
    assert a["summary"].nrows == 16 and a["summary"].ncols == 24


def test_front_columns_continuous():
    cols = front_columns(load_sample_front())
    assert cols.shape == (16,)
    assert np.isfinite(cols).all()
    assert (np.abs(np.diff(cols)) < 8).all(), "a front does not teleport between rows"


def test_bridge_emits_loadable_scenario(tmp_path):
    import yaml
    r = load_sample()
    g = bin_events(r.events)
    cols = front_columns(load_sample_front())
    path = to_milsim_scenario(cols, g["counts"], g["summary"], str(tmp_path / "s.yaml"))
    doc = yaml.safe_load(open(path))
    assert "UNCALIBRATED" in doc["meta"]["disclaimer"]
    blue = np.array(doc["blue_strength"]); red = np.array(doc["red_strength"])
    assert blue.shape == red.shape == (16, 24)
    assert (blue * red == 0).all(), "no cell is held by both sides at seed"
    assert blue.sum() > 0 and red.sum() > 0


def test_api_serves_offline():
    c = TestClient(app)
    assert c.get("/health").json() == {"ok": True}
    assert len(c.get("/events").json()["events"]) > 0
    assert c.get("/front").json()["front_col_by_row"]
