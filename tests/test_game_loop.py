from breakout_forge.contracts.frame import FrameRequest
from breakout_forge.contracts.game_state import GameState
from breakout_forge.process.processing.frame_processing import FrameProcessing
from breakout_forge.process.processing.state_processing import StateProcessing


# {
#   "Responsibility": {
#     "test_state_starts_ready_and_enters_playing": "Verify the initial state and start transition."
#   },
#   "Action": [
#     "Create state processing.",
#     "Assert the initial state is READY.",
#     "Request start and assert the state becomes PLAYING."
#   ],
#   "Param": {},
#   "Returns": []
# }
def test_state_starts_ready_and_enters_playing() -> None:
    state = StateProcessing()

    assert state.state is GameState.READY
    assert state.apply_requests(start_requested=True, restart_requested=False) is GameState.PLAYING


# {
#   "Responsibility": {
#     "test_clear_and_restart_flow": "Verify a cleared game can restart to READY."
#   },
#   "Action": [
#     "Start play.",
#     "Mark the game clear and assert the CLEAR state.",
#     "Request restart and assert the state returns to READY."
#   ],
#   "Param": {},
#   "Returns": []
# }
def test_clear_and_restart_flow() -> None:
    state = StateProcessing()
    state.apply_requests(start_requested=True, restart_requested=False)

    assert state.mark_clear() is GameState.CLEAR
    assert state.apply_requests(start_requested=False, restart_requested=True) is GameState.READY


# {
#   "Responsibility": {
#     "test_game_over_and_restart_flow": "Verify a game-over state can restart to READY."
#   },
#   "Action": [
#     "Start play.",
#     "Mark game over and assert the GAME_OVER state.",
#     "Request restart and assert the state returns to READY."
#   ],
#   "Param": {},
#   "Returns": []
# }
def test_game_over_and_restart_flow() -> None:
    state = StateProcessing()
    state.apply_requests(start_requested=True, restart_requested=False)

    assert state.mark_game_over() is GameState.GAME_OVER
    assert state.apply_requests(start_requested=False, restart_requested=True) is GameState.READY


# {
#   "Responsibility": {
#     "test_frame_processing_reports_current_state": "Verify frame results expose state transitions."
#   },
#   "Action": [
#     "Process a frame without a start request.",
#     "Process a frame with a start request.",
#     "Assert the returned states are READY and PLAYING, respectively."
#   ],
#   "Param": {},
#   "Returns": []
# }
def test_frame_processing_reports_current_state() -> None:
    processing = FrameProcessing()

    ready = processing.execute(FrameRequest(delta_seconds=0.016))
    playing = processing.execute(FrameRequest(delta_seconds=0.016, start_requested=True))

    assert ready.state is GameState.READY
    assert playing.state is GameState.PLAYING


# {
#   "Responsibility": {
#     "test_negative_delta_is_rejected": "Verify a negative frame duration is rejected."
#   },
#   "Action": [
#     "Execute a frame with a negative delta_seconds value.",
#     "Require the execution to raise ValueError.",
#     "Fail if the negative duration is accepted."
#   ],
#   "Param": {},
#   "Returns": []
# }
def test_negative_delta_is_rejected() -> None:
    processing = FrameProcessing()

    try:
        processing.execute(FrameRequest(delta_seconds=-0.1))
    except ValueError:
        pass
    else:
        raise AssertionError("negative delta_seconds must be rejected")
