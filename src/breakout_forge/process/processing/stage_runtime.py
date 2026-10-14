"""Common Process-stage runtime protocol."""

from __future__ import annotations

from typing import Protocol

from breakout_forge.contracts.gameplay import BlockSnapshot
from breakout_forge.process.model.board import Board
from breakout_forge.process.processing.collision import BoardCollisionResult


# {
#   Responsibility: [StageRuntime: Define the board, score, reset, collision, completion, and snapshot operations required by a stage runtime.]
#   Fields: [[]]
# }
class StageRuntime(Protocol):
    # {
    #   Responsibility: [board: Expose the board currently used by the stage runtime]
    #   Action: [1: return the active stage board]
    #   Param: [self: Stage runtime queried for its board.]
    #   Return: [Board]
    # }
    @property
    def board(self) -> Board: ...

    # {
    #   Responsibility: [score: Expose the score accumulated in the current stage]
    #   Action: [1: return the active stage score]
    #   Param: [self: Stage runtime queried for its score.]
    #   Return: [int]
    # }
    @property
    def score(self) -> int: ...

    # {
    #   Responsibility: [reset: Restore the stage board to its initial state]
    #   Action: [1: reset stage data; 2: return the restored board for gameplay]
    #   Param: [self: Stage runtime being reset.]
    #   Return: [Board]
    # }
    def reset(self) -> Board: ...

    # {
    #   Responsibility: [register_collisions: Receive collision results produced during the latest frame]
    #   Action: [1: accept the immutable collision collection for stage-specific scoring or event handling]
    #   Param: [self: Stage runtime receiving the frame results. collisions: Block collision outcomes from the latest frame.]
    #   Return: [None]
    # }
    def register_collisions(self, collisions: tuple[BoardCollisionResult, ...]) -> None: ...

    # {
    #   Responsibility: [cleared: Report whether the active stage has no remaining targets]
    #   Action: [1: check the stage completion condition; 2: return whether it is satisfied]
    #   Param: [self: Stage runtime queried for completion.]
    #   Return: [bool]
    # }
    @property
    def cleared(self) -> bool: ...

    # {
    #   Responsibility: [block_snapshots: Expose occupied blocks as render-ready snapshots]
    #   Action: [1: return the current block snapshot collection]
    #   Param: [self: Stage runtime queried for render data.]
    #   Return: [tuple[BlockSnapshot, ...]]
    # }
    def block_snapshots(self) -> tuple[BlockSnapshot, ...]: ...
