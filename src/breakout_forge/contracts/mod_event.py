"""Public framework-neutral MOD event contracts."""

from __future__ import annotations

from dataclasses import dataclass
from enum import StrEnum
from typing import Any


# {
#   Responsibility: [
#     ModEventName: Define stable event names exposed to Python MOD subscribers.
#   ]
#   Fields: [
#     GAME_START: The player begins a game.
#     GAME_UPDATE: A playing frame advances.
#     STAGE_LOADED: A stage becomes active.
#     BALL_HIT_PADDLE: A ball collides with the paddle.
#     BLOCK_HIT: A ball collides with a board cell.
#     LAYER_DESTROYED: A destructible layer is removed.
#     CELL_DESTROYED: A board cell becomes empty.
#     STAGE_CLEARED: The active stage is cleared.
#     GAME_OVER: The active game ends after ball loss.
#   ]
# }
class ModEventName(StrEnum):
    GAME_START = "on_game_start"
    GAME_UPDATE = "on_game_update"
    STAGE_LOADED = "on_stage_loaded"
    BALL_HIT_PADDLE = "on_ball_hit_paddle"
    BLOCK_HIT = "on_block_hit"
    LAYER_DESTROYED = "on_layer_destroyed"
    CELL_DESTROYED = "on_cell_destroyed"
    STAGE_CLEARED = "on_stage_cleared"
    GAME_OVER = "on_game_over"


# {
#   Responsibility: [
#     ModEvent: Carry an event name and its payload to subscribed MOD callbacks.
#   ]
#   Fields: [
#     name: Stable event kind.
#     data: Event-specific values provided by the Process layer.
#   ]
# }
@dataclass(frozen=True, slots=True)
class ModEvent:
    name: ModEventName
    data: dict[str, Any]
