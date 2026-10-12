from breakout_forge.contracts.frame import FrameRequest
from breakout_forge.contracts.game_state import GameState
from breakout_forge.process.processing.frame_processing import FrameProcessing
from breakout_forge.process.processing.state_processing import StateProcessing


# {
#   Responsibility: [test_state_starts_ready_and_enters_playing: Verify initial state and start transition.]
#   Action: [1: Create state processing. 2: Start play and assert both states.]
#   Param: []
#   Return: [None]
# }
def test_state_starts_ready_and_enters_playing() -> None:
    state = StateProcessing()

    assert state.state is GameState.READY
    assert state.apply_requests(start_requested=True, restart_requested=False) is GameState.PLAYING


# {
#   Responsibility: [test_clear_and_restart_flow: Verify clear state can restart to ready.]
#   Action: [1: Start play. 2: Mark clear. 3: Request restart and check ready state.]
#   Param: []
#   Return: [None]
# }
def test_clear_and_restart_flow() -> None:
    state = StateProcessing()
    state.apply_requests(start_requested=True, restart_requested=False)

    assert state.mark_clear() is GameState.CLEAR
    assert state.apply_requests(start_requested=False, restart_requested=True) is GameState.READY


# {
#   Responsibility: [test_game_over_and_restart_flow: Verify game-over state can restart to ready.]
#   Action: [1: Start play. 2: Mark game over. 3: Request restart and check ready state.]
#   Param: []
#   Return: [None]
# }
def test_game_over_and_restart_flow() -> None:
    state = StateProcessing()
    state.apply_requests(start_requested=True, restart_requested=False)

    assert state.mark_game_over() is GameState.GAME_OVER
    assert state.apply_requests(start_requested=False, restart_requested=True) is GameState.READY


# {
#   Responsibility: [test_frame_processing_reports_current_state: Verify frame results expose state transitions.]
#   Action: [1: Process a ready frame. 2: Process a start request. 3: Check returned states.]
#   Param: []
#   Return: [None]
# }
def test_frame_processing_reports_current_state() -> None:
    processing = FrameProcessing()

    ready = processing.execute(FrameRequest(delta_seconds=0.016))
    playing = processing.execute(
        FrameRequest(delta_seconds=0.016, start_requested=True)
    )

    assert ready.state is GameState.READY
    assert playing.state is GameState.PLAYING


# {
#   Responsibility: [test_negative_delta_is_rejected: Verify negative frame duration is rejected.]
#   Action: [1: Execute a frame with negative delta_seconds. 2: Require ValueError.]
#   Param: []
#   Return: [None]
# }
def test_negative_delta_is_rejected() -> None:
    processing = FrameProcessing()

    try:
        processing.execute(FrameRequest(delta_seconds=-0.1))
    except ValueError:
        pass
    else:
        raise AssertionError("negative delta_seconds must be rejected")
