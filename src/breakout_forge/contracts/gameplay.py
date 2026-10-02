"""Framework-neutral gameplay snapshots shared across layers."""

from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class RectSnapshot:
    x: float
    y: float
    width: float
    height: float


@dataclass(frozen=True, slots=True)
class SourceRectSnapshot:
    x: int
    y: int
    width: int
    height: int


@dataclass(frozen=True, slots=True)
class BallSnapshot:
    x: float
    y: float
    size: float


@dataclass(frozen=True, slots=True)
class BlockSnapshot:
    column: int
    row: int
    rect: RectSnapshot
    asset_id: str | None = None
    source_rect: SourceRectSnapshot | None = None


@dataclass(frozen=True, slots=True)
class ImpactFeedback:
    """A short-lived visual description of one block impact."""

    column: int
    row: int
    rect: RectSnapshot
    hp_before: int | None
    hp_after: int | None
    damage_applied: int
    layer_destroyed: bool
    next_layer_revealed: bool
    cell_destroyed: bool


@dataclass(frozen=True, slots=True)
class GameplaySnapshot:
    paddle: RectSnapshot
    balls: tuple[BallSnapshot, ...]
    playfield_width: float
    playfield_height: float
    blocks: tuple[BlockSnapshot, ...] = ()
    score: int = 0
