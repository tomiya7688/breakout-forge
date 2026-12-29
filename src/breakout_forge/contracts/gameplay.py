"""Framework-neutral gameplay snapshots shared across layers."""

from dataclasses import dataclass


# {
#   Responsibility: [
#     RectSnapshot: Describe a floating-point rectangle without UI dependencies.
#   ]
#   Fields: [
#     x: Left coordinate in playfield space.
#     y: Top coordinate in playfield space.
#     width: Rectangle width in playfield units.
#     height: Rectangle height in playfield units.
#   ]
# }
@dataclass(frozen=True, slots=True)
class RectSnapshot:
    x: float
    y: float
    width: float
    height: float


# {
#   Responsibility: [
#     SourceRectSnapshot: Describe an integer rectangle within an image asset.
#   ]
#   Fields: [
#     x: Left coordinate within the source image.
#     y: Top coordinate within the source image.
#     width: Source rectangle width in pixels.
#     height: Source rectangle height in pixels.
#   ]
# }
@dataclass(frozen=True, slots=True)
class SourceRectSnapshot:
    x: int
    y: int
    width: int
    height: int


# {
#   Responsibility: [
#     BallSnapshot: Describe a ball position and size for rendering.
#   ]
#   Fields: [
#     x: Ball left coordinate in playfield space.
#     y: Ball top coordinate in playfield space.
#     size: Ball diameter in playfield units.
#   ]
# }
@dataclass(frozen=True, slots=True)
class BallSnapshot:
    x: float
    y: float
    size: float


# {
#   Responsibility: [
#     BlockSnapshot: Describe one visible board cell and its optional image tile.
#   ]
#   Fields: [
#     column: Zero-based board column.
#     row: Zero-based board row.
#     rect: Destination rectangle in playfield space.
#     asset_id: Optional prepared image identifier for the visible block.
#     source_rect: Optional source image region for the visible block.
#   ]
# }
@dataclass(frozen=True, slots=True)
class BlockSnapshot:
    column: int
    row: int
    rect: RectSnapshot
    asset_id: str | None = None
    source_rect: SourceRectSnapshot | None = None


# {
#   Responsibility: [
#     ImpactFeedback: Describe one collision and damage outcome for a brief UI effect.
#   ]
#   Fields: [
#     column: Board column hit by the ball.
#     row: Board row hit by the ball.
#     rect: Hit cell rectangle in playfield space.
#     hp_before: Target layer HP before damage, when a damage target exists.
#     hp_after: Target layer HP after damage, when a damage target exists.
#     damage_applied: Amount of HP removed by the collision.
#     layer_destroyed: Whether the hit destroyed its target layer.
#     next_layer_revealed: Whether another layer is now visible in the cell.
#     cell_destroyed: Whether the hit left the cell empty.
#   ]
# }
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


# {
#   Responsibility: [
#     GameplaySnapshot: Carry renderable gameplay state across layer boundaries.
#   ]
#   Fields: [
#     paddle: Paddle rectangle in playfield space.
#     balls: Current ball positions and sizes.
#     playfield_width: Logical playfield width.
#     playfield_height: Logical playfield height.
#     blocks: Visible board cells, including optional image source regions.
#     score: Current score accumulated by the stage runtime.
#   ]
# }
@dataclass(frozen=True, slots=True)
class GameplaySnapshot:
    paddle: RectSnapshot
    balls: tuple[BallSnapshot, ...]
    playfield_width: float
    playfield_height: float
    blocks: tuple[BlockSnapshot, ...] = ()
    score: int = 0
