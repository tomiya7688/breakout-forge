"""Transport-only resolved stage definition contracts."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

from breakout_forge.contracts.settings import ResolvedStageSettings


# {
#   Responsibility: [
#     StageLayerDefinition: Describe one configured image layer in a stage.
#   ]
#   Fields: [
#     id: Stable layer identifier within the stage.
#     image_path: Resolved source image path, when the layer uses an image.
#     hp: Hit points required to destroy this layer.
#     collidable: Whether the layer participates in ball collisions.
#     destructible: Whether collisions can reduce this layer's HP.
#     visible: Whether this layer can be drawn when exposed.
#   ]
# }
@dataclass(frozen=True, slots=True)
class StageLayerDefinition:
    id: str
    image_path: Path | None
    hp: int
    collidable: bool
    destructible: bool
    visible: bool


# {
#   Responsibility: [
#     ResolvedStageDefinition: Carry validated stage metadata and resolved settings.
#   ]
#   Fields: [
#     id: Stable identifier used to select the stage.
#     name: User-facing stage name.
#     directory: Resolved directory containing the stage definition and assets.
#     settings: Effective settings after configuration inheritance.
#     layers: Ordered layer definitions used to construct the board.
#     stage_number: Optional catalog order, or zero when not assigned.
#   ]
# }
@dataclass(frozen=True, slots=True)
class ResolvedStageDefinition:
    id: str
    name: str
    directory: Path
    settings: ResolvedStageSettings
    layers: tuple[StageLayerDefinition, ...]
    stage_number: int = 0
