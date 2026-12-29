"""Cross-layer game-state contract."""

from enum import StrEnum


# {
#   Responsibility: [
#     GameState: Name the lifecycle states shared by Process and UI.
#   ]
#   Fields: [
#     READY: The stage is waiting for the player to begin.
#     PLAYING: The ball and paddle are active.
#     CLEAR: All destructible stage content has been cleared.
#     GAME_OVER: No remaining ball can continue the stage.
#   ]
# }
class GameState(StrEnum):
    READY = "ready"
    PLAYING = "playing"
    CLEAR = "clear"
    GAME_OVER = "game_over"
