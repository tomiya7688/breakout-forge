"""Framework-neutral stage catalog item returned to the UI layer."""

from __future__ import annotations

from dataclasses import dataclass


# {
#   Responsibility: [
#     StageSummary: Provide display-ready catalog metadata without loading a stage.
#   ]
#   Fields: [
#     id: Stable stage identifier used to resolve its definition.
#     name: User-facing stage name.
#     stage_number: Optional ordering number, or zero when not assigned.
#     kind: Stage category such as standard, image, or layered.
#     image_layer_count: Number of image layers declared by the stage.
#     columns: Logical stage or image split column count shown in the catalog.
#     rows: Logical stage or image split row count shown in the catalog.
#   ]
# }
@dataclass(frozen=True, slots=True)
class StageSummary:
    id: str
    name: str
    stage_number: int
    kind: str
    image_layer_count: int
    columns: int
    rows: int
