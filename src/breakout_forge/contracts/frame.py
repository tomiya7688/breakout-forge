"""Cross-layer frame contracts.

Contracts contain transport data only and must not depend on pygame or persistence details.
"""

from dataclasses import dataclass

from breakout_forge.contracts.game_state import GameState
from breakout_forge.contracts.gameplay import GameplaySnapshot, ImpactFeedback


# {
#   Responsibility: [
#     FrameRequest: Carry one frame of user input from UI to Process.
#   ]
#   Fields: [
#     delta_seconds: Elapsed time since the preceding frame.
#     start_requested: Whether the player requested a start transition.
#     restart_requested: Whether the player requested a stage restart.
#     move_axis: Horizontal movement input, normalized to the interval -1..1.
#   ]
# }
@dataclass(frozen=True, slots=True)
class FrameRequest:
    """Input passed from the UI layer to the process layer for one frame."""

    delta_seconds: float
    start_requested: bool = False
    restart_requested: bool = False
    move_axis: float = 0.0


# {
#   Responsibility: [
#     FrameResult: Carry the current frame outcome from Process to UI.
#   ]
#   Fields: [
#     running: Whether the application should continue its main loop.
#     state: Current game state after processing the frame.
#     gameplay: Optional framework-neutral snapshot of visible gameplay.
#     impact_feedback: Transient descriptions of block impacts for UI rendering.
#   ]
# }
@dataclass(frozen=True, slots=True)
class FrameResult:
    """Process-layer result returned to the UI layer."""

    running: bool = True
    state: GameState = GameState.READY
    gameplay: GameplaySnapshot | None = None
    impact_feedback: tuple[ImpactFeedback, ...] = ()
