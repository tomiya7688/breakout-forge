"""Ball/Board collision detection and reflection for the process layer."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Protocol

from breakout_forge.contracts.layer_damage import LayerDamageResult
from breakout_forge.contracts.gameplay import RectSnapshot
from breakout_forge.process.model.board import Board, RectValue
from breakout_forge.process.processing.layer_damage_processing import LayerDamageProcessing


# {
#   Responsibility: [MutableBall: Define the mutable position, velocity, and size required by board collision resolution.]
#   Fields: [x: Current left position. y: Current top position. vx: Horizontal velocity. vy: Vertical velocity. size: Ball diameter.]
# }
class MutableBall(Protocol):
    x: float
    y: float
    vx: float
    vy: float
    size: float


# {
#   Responsibility: [BoardCollisionResult: Record whether a cell was hit, how the ball reflected, and any resulting layer damage.]
#   Fields: [collided: Whether a board cell was hit. column: Hit cell column when collided. row: Hit cell row when collided. reflected_x: Whether horizontal velocity was reversed. reflected_y: Whether vertical velocity was reversed. damage: Layer damage result when a cell was hit. rect: Snapshot of the hit cell bounds.]
# }
@dataclass(frozen=True, slots=True)
class BoardCollisionResult:
    collided: bool
    column: int | None = None
    row: int | None = None
    reflected_x: bool = False
    reflected_y: bool = False
    damage: LayerDamageResult | None = None
    rect: RectSnapshot | None = None


# {
#   Responsibility: [BoardCollisionProcessing: Resolve one stable block collision per ball per frame]
#   Fields: [_damage_processing: Component that applies damage to the selected cell layer.]
# }
class BoardCollisionProcessing:
    """Resolve one stable block collision per ball per frame."""

    # {
    #   Responsibility: [__init__: Select the layer-damage processor used after a block collision]
    #   Action: [1: retain the supplied processor or create the default LayerDamageProcessing]
    #   Param: [self: Collision processor being initialized. damage_processing: Optional handler for applying collision damage.]
    #   Return: [None]
    # }
    def __init__(self, damage_processing: LayerDamageProcessing | None = None) -> None:
        self._damage_processing = damage_processing or LayerDamageProcessing()

    # {
    #   Responsibility: [resolve: Resolve the nearest eligible block collision and apply layer damage]
    #   Action: [1: collect intersecting cells with a living collidable layer; 2: choose the shallowest penetration; 3: reflect and separate the ball; 4: apply damage and return collision details]
    #   Param: [self: Collision processor resolving the frame. ball: Mutable ball state to test and update. board: Board containing candidate cells. previous_x: Ball x-coordinate before movement. previous_y: Ball y-coordinate before movement. damage: Hit points to subtract from the selected layer.]
    #   Return: [BoardCollisionResult]
    # }
    def resolve(
        self,
        ball: MutableBall,
        board: Board,
        *,
        previous_x: float,
        previous_y: float,
        damage: int = 1,
    ) -> BoardCollisionResult:
        candidates = [
            cell
            for cell in board.non_empty_cells()
            if cell.top_collidable_layer() is not None
            and self._intersects(ball, cell.rect)
        ]
        if not candidates:
            return BoardCollisionResult(collided=False)

        cell = min(
            candidates,
            key=lambda candidate: self._penetration_score(ball, candidate.rect),
        )
        reflect_x, reflect_y = self._reflection_axes(
            ball,
            cell.rect,
            previous_x=previous_x,
            previous_y=previous_y,
        )

        if reflect_x:
            ball.vx = -ball.vx
        if reflect_y:
            ball.vy = -ball.vy

        self._separate(
            ball,
            cell.rect,
            previous_x=previous_x,
            previous_y=previous_y,
            reflect_x=reflect_x,
            reflect_y=reflect_y,
        )
        damage_result = self._damage_processing.apply(cell, damage)

        return BoardCollisionResult(
            collided=True,
            column=cell.column,
            row=cell.row,
            reflected_x=reflect_x,
            reflected_y=reflect_y,
            damage=damage_result,
            rect=RectSnapshot(
                x=cell.rect.x,
                y=cell.rect.y,
                width=cell.rect.width,
                height=cell.rect.height,
            ),
        )

    # {
    #   Responsibility: [_intersects: Test whether the ball rectangle overlaps a cell rectangle]
    #   Action: [1: compare the ball and cell edges on both axes; 2: return true only when both intervals overlap]
    #   Param: [ball: Ball rectangle represented by its position and size. rect: Cell bounds to test.]
    #   Return: [bool]
    # }
    @staticmethod
    def _intersects(ball: MutableBall, rect: RectValue) -> bool:
        return (
            ball.x < rect.x + rect.width
            and ball.x + ball.size > rect.x
            and ball.y < rect.y + rect.height
            and ball.y + ball.size > rect.y
        )

    # {
    #   Responsibility: [_penetration_score: Measure the smaller overlap depth between a ball and a cell]
    #   Action: [1: compute horizontal and vertical overlap; 2: return the shallower overlap for candidate ranking]
    #   Param: [ball: Ball rectangle represented by its position and size. rect: Cell bounds used for overlap calculation.]
    #   Return: [float]
    # }
    @staticmethod
    def _penetration_score(ball: MutableBall, rect: RectValue) -> float:
        overlap_x = min(ball.x + ball.size, rect.x + rect.width) - max(ball.x, rect.x)
        overlap_y = min(ball.y + ball.size, rect.y + rect.height) - max(ball.y, rect.y)
        return min(overlap_x, overlap_y)

    # {
    #   Responsibility: [_reflection_axes: Choose which velocity axes to reflect for a block impact]
    #   Action: [1: use the previous ball position to detect a single-axis crossing; 2: when neither edge identifies an entry, compare overlap depths and choose the shallower axis]
    #   Param: [ball: Current ball position and size. rect: Impacted cell bounds. previous_x: Ball x-coordinate before movement. previous_y: Ball y-coordinate before movement.]
    #   Return: [tuple[bool, bool]]
    # }
    @staticmethod
    def _reflection_axes(
        ball: MutableBall,
        rect: RectValue,
        *,
        previous_x: float,
        previous_y: float,
    ) -> tuple[bool, bool]:
        previous_right = previous_x + ball.size
        previous_bottom = previous_y + ball.size

        if previous_bottom <= rect.y or previous_y >= rect.y + rect.height:
            return False, True
        if previous_right <= rect.x or previous_x >= rect.x + rect.width:
            return True, False

        overlap_x = min(ball.x + ball.size, rect.x + rect.width) - max(ball.x, rect.x)
        overlap_y = min(ball.y + ball.size, rect.y + rect.height) - max(ball.y, rect.y)
        if overlap_x < overlap_y:
            return True, False
        return False, True

    # {
    #   Responsibility: [_separate: Move an overlapping ball outside the impacted cell after reflection]
    #   Action: [1: use the previous position and reflected axes to choose the exit edge; 2: adjust the ball position so it no longer penetrates the cell]
    #   Param: [ball: Mutable ball state to reposition. rect: Impacted cell bounds. previous_x: Ball x-coordinate before movement. previous_y: Ball y-coordinate before movement. reflect_x: Whether horizontal velocity was reflected. reflect_y: Whether vertical velocity was reflected.]
    #   Return: [None]
    # }
    @staticmethod
    def _separate(
        ball: MutableBall,
        rect: RectValue,
        *,
        previous_x: float,
        previous_y: float,
        reflect_x: bool,
        reflect_y: bool,
    ) -> None:
        if reflect_x:
            if previous_x + ball.size <= rect.x:
                ball.x = rect.x - ball.size
            elif previous_x >= rect.x + rect.width:
                ball.x = rect.x + rect.width
            elif ball.x + ball.size / 2.0 < rect.x + rect.width / 2.0:
                ball.x = rect.x - ball.size
            else:
                ball.x = rect.x + rect.width

        if reflect_y:
            if previous_y + ball.size <= rect.y:
                ball.y = rect.y - ball.size
            elif previous_y >= rect.y + rect.height:
                ball.y = rect.y + rect.height
            elif ball.y + ball.size / 2.0 < rect.y + rect.height / 2.0:
                ball.y = rect.y - ball.size
            else:
                ball.y = rect.y + rect.height
