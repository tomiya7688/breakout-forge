"""Framework-neutral stage catalog item returned to the UI layer."""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class StageSummary:
    id: str
    name: str
    stage_number: int
    kind: str
    image_layer_count: int
    columns: int
    rows: int
