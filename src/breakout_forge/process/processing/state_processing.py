"""Process-layer game state transitions."""

from breakout_forge.contracts.game_state import GameState


# {
#   Responsibility: [StateProcessing: Own the current game state and perform valid state transitions]
#   Fields: [_state: Current game state.]
# }
class StateProcessing:
    """Own the current game state and perform valid state transitions."""

    # {
    #   Responsibility: [__init__: Initialize the game in the ready state]
    #   Action: [1: set the initial state to GameState.READY]
    #   Param: [self: State processor being initialized.]
    #   Return: [None]
    # }
    def __init__(self) -> None:
        self._state = GameState.READY

    # {
    #   Responsibility: [state: Return the current game state]
    #   Action: [1: expose the stored state without changing it]
    #   Param: [self: State processor being queried.]
    #   Return: [GameState]
    # }
    @property
    def state(self) -> GameState:
        return self._state

    # {
    #   Responsibility: [apply_requests: Apply start and restart inputs using the allowed READY-state transition rules.]
    #   Action: [1: return to READY when restart is requested; 2: enter PLAYING only when start is requested from READY; 3: return the resulting state.]
    #   Param: [self: StateProcessing instance holding the current game state. start_requested: Whether to enter PLAYING from READY. restart_requested: Whether to return to READY from any state.]
    #   Return: [GameState]
    # }
    def apply_requests(self, *, start_requested: bool, restart_requested: bool) -> GameState:
        if restart_requested:
            self._state = GameState.READY
        elif start_requested and self._state is GameState.READY:
            self._state = GameState.PLAYING
        return self._state

    # {
    #   Responsibility: [mark_clear: Change PLAYING to CLEAR and leave other states unchanged.]
    #   Action: [1: set CLEAR only when the current state is PLAYING; 2: return the current state.]
    #   Param: [self: StateProcessing instance holding the current game state.]
    #   Return: [GameState]
    # }
    def mark_clear(self) -> GameState:
        if self._state is GameState.PLAYING:
            self._state = GameState.CLEAR
        return self._state

    # {
    #   Responsibility: [mark_game_over: Change PLAYING to GAME_OVER and leave other states unchanged.]
    #   Action: [1: set GAME_OVER only when the current state is PLAYING; 2: return the current state.]
    #   Param: [self: StateProcessing instance holding the current game state.]
    #   Return: [GameState]
    # }
    def mark_game_over(self) -> GameState:
        if self._state is GameState.PLAYING:
            self._state = GameState.GAME_OVER
        return self._state
