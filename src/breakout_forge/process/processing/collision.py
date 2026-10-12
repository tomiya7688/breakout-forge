"""Ball/Board collision detection and reflection for the process layer."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Protocol

from breakout_forge.contracts.layer_damage import LayerDamageResult
from breakout_forge.contracts.gameplay import RectSnapshot
from breakout_forge.process.model.board import Board, RectValue
from breakout_forge.process.processing.layer_damage_processing import LayerDamageProcessing


# {
#   Responsibility: [MutableBall: Handle Mutable Ball.]
#   Fields: [x: Current left position. y: Current top position. vx: Horizontal velocity. vy: Vertical velocity. size: Ball diameter.]
# }
class MutableBall(Protocol):
    x: float
    y: float
    vx: float
    vy: float
    size: float


# {
#   Responsibility: [BoardCollisionResult: Handle Board Collision Result.]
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
    #   Responsibility: [__init__: Handle init.]
    #   Action: [1: Handle init.]
    #   Param: [damage_processing: Input damage processing.self: Resolves ball collisions and delegates layer damage. ]
    #   Return: [None]
    # }
    def __init__(self, damage_processing: LayerDamageProcessing | None = None) -> None:
        self._damage_processing = damage_processing or LayerDamageProcessing()

    # {
    #   Responsibility: [resolve: Handle resolve.]
    #   Action: [1: Handle resolve.]
    #   Param: [ball: Input ball. board: Input board. previous_x: Input previous x. previous_y: Input previous y. damage: Input damage.self: Resolves ball collisions and delegates layer damage. ]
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
    #   Responsibility: [_intersects: Handle intersects.]
    #   Action: [1: Handle intersects.]
    #   Param: [ball: Input ball. rect: Input rect.]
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
    #   Responsibility: [_penetration_score: Handle penetration score.]
    #   Action: [1: Handle penetration score.]
    #   Param: [ball: Input ball. rect: Input rect.]
    #   Return: [float]
    # }
    @staticmethod
    def _penetration_score(ball: MutableBall, rect: RectValue) -> float:
        overlap_x = min(ball.x + ball.size, rect.x + rect.width) - max(ball.x, rect.x)
        overlap_y = min(ball.y + ball.size, rect.y + rect.height) - max(ball.y, rect.y)
        return min(overlap_x, overlap_y)

    # {
    #   Responsibility: [_reflection_axes: Handle reflection axes.]
    #   Action: [1: Handle reflection axes.]
    #   Param: [ball: Input ball. rect: Input rect. previous_x: Input previous x. previous_y: Input previous y.]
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
    #   Responsibility: [_separate: Handle separate.]
    #   Action: [1: Handle separate.]
    #   Param: [ball: Input ball. rect: Input rect. previous_x: Input previous x. previous_y: Input previous y. reflect_x: Input reflect x. reflect_y: Input reflect y.]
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
