"""Process-layer game state transitions."""

from breakout_forge.contracts.game_state import GameState


# {
#   Responsibility: [StateProcessing: Own the current game state and perform valid state transitions]
#   Fields: [_state: Current game state.]
# }
class StateProcessing:
    """Own the current game state and perform valid state transitions."""

    # {
    #   Responsibility: [__init__: Handle init.]
    #   Action: [1: Handle init.]
    #   Param: [self: Processing instance.]
    #   Return: [None]
    # }
    def __init__(self) -> None:
        self._state = GameState.READY

    # {
    #   Responsibility: [state: Handle state.]
    #   Action: [1: Handle state.]
    #   Param: [self: Processing instance.]
    #   Return: [GameState]
    # }
    @property
    def state(self) -> GameState:
        return self._state

    # {
    #   Responsibility: [apply_requests: Handle apply requests.]
    #   Action: [1: Handle apply requests.]
    #   Param: [self: Processing instance. start_requested: Input start requested. restart_requested: Input restart requested.]
    #   Return: [GameState]
    # }
    def apply_requests(self, *, start_requested: bool, restart_requested: bool) -> GameState:
        if restart_requested:
            self._state = GameState.READY
        elif start_requested and self._state is GameState.READY:
            self._state = GameState.PLAYING
        return self._state

    # {
    #   Responsibility: [mark_clear: Handle mark clear.]
    #   Action: [1: Handle mark clear.]
    #   Param: [self: Processing instance.]
    #   Return: [GameState]
    # }
    def mark_clear(self) -> GameState:
        if self._state is GameState.PLAYING:
            self._state = GameState.CLEAR
        return self._state

    # {
    #   Responsibility: [mark_game_over: Handle mark game over.]
    #   Action: [1: Handle mark game over.]
    #   Param: [self: Processing instance.]
    #   Return: [GameState]
    # }
    def mark_game_over(self) -> GameState:
        if self._state is GameState.PLAYING:
            self._state = GameState.GAME_OVER
        return self._state
