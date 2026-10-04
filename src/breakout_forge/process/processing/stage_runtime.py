"""Common Process-stage runtime protocol."""

from __future__ import annotations

from typing import Protocol

from breakout_forge.contracts.gameplay import BlockSnapshot
from breakout_forge.process.model.board import Board
from breakout_forge.process.processing.collision import BoardCollisionResult


# {
#   Responsibility: [StageRuntime: Handle Stage Runtime.]
#   Fields: [[]]
# }
class StageRuntime(Protocol):
    # {
    #   Responsibility: [board: Handle board.]
    #   Action: [1: Handle board.]
    #   Param: [self: Processing instance.]
    #   Return: [Board]
    # }
    @property
    def board(self) -> Board: ...

    # {
    #   Responsibility: [score: Handle score.]
    #   Action: [1: Handle score.]
    #   Param: [self: Processing instance.]
    #   Return: [int]
    # }
    @property
    def score(self) -> int: ...

    # {
    #   Responsibility: [reset: Handle reset.]
    #   Action: [1: Handle reset.]
    #   Param: [self: Processing instance.]
    #   Return: [Board]
    # }
    def reset(self) -> Board: ...

    # {
    #   Responsibility: [register_collisions: Handle register collisions.]
    #   Action: [1: Handle register collisions.]
    #   Param: [self: Processing instance. collisions: Input collisions.]
    #   Return: [None]
    # }
    def register_collisions(self, collisions: tuple[BoardCollisionResult, ...]) -> None: ...

    # {
    #   Responsibility: [cleared: Handle cleared.]
    #   Action: [1: Handle cleared.]
    #   Param: [self: Processing instance.]
    #   Return: [bool]
    # }
    @property
    def cleared(self) -> bool: ...

    # {
    #   Responsibility: [block_snapshots: Handle block snapshots.]
    #   Action: [1: Handle block snapshots.]
    #   Param: [self: Processing instance.]
    #   Return: [tuple[BlockSnapshot, ...]]
    # }
    def block_snapshots(self) -> tuple[BlockSnapshot, ...]: ...
