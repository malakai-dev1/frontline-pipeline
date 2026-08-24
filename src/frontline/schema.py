"""Event and grid schemas — the boundary where hostile input becomes trusted data."""

from __future__ import annotations

from datetime import date
from typing import Literal

from pydantic import BaseModel, Field, field_validator


class ConflictEvent(BaseModel):
    """One normalised conflict event (ACLED-shaped, source-agnostic)."""

    event_date: date
    event_type: str
    latitude: float = Field(ge=-90, le=90)
    longitude: float = Field(ge=-180, le=180)
    fatalities: int = Field(ge=0, default=0)
    actor1: str = ""
    source: Literal["acled", "sample"] = "sample"

    @field_validator("event_type")
    @classmethod
    def _nonempty(cls, v: str) -> str:
        v = v.strip()
        if not v:
            raise ValueError("event_type must be non-empty")
        return v


class FrontPoint(BaseModel):
    """One vertex of an assessed front-line trace."""

    latitude: float = Field(ge=-90, le=90)
    longitude: float = Field(ge=-180, le=180)


class GridSummary(BaseModel):
    nrows: int
    ncols: int
    bbox: tuple[float, float, float, float]   # lon_min, lat_min, lon_max, lat_max
    n_events: int
    date_min: date
    date_max: date
