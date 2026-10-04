from breakout_forge.app import create_application
from breakout_forge.contracts.frame import FrameRequest
from breakout_forge.process.processing.frame_processing import FrameProcessing
from breakout_forge.ui.commander import UiCommander


# {
#   Responsibility: [
#     test_frame_processing_accepts_non_negative_delta: Verify that a non-negative frame duration is accepted.
#   ]
#   Action: [
#     1: Execute frame processing with a positive time delta.
#     2: Assert that the frame result keeps the application running.
#   ]
#   Param: []
#   Return: []
# }
def test_frame_processing_accepts_non_negative_delta() -> None:
    result = FrameProcessing().execute(FrameRequest(delta_seconds=1 / 60))
    assert result.running is True


# {
#   Responsibility: [
#     test_frame_processing_rejects_negative_delta: Verify that a negative frame duration is rejected.
#   ]
#   Action: [
#     1: Execute frame processing with a negative time delta.
#     2: Assert that a ValueError describes the non-negative requirement.
#     3: Fail the test if processing accepts the invalid request.
#   ]
#   Param: []
#   Return: []
# }
def test_frame_processing_rejects_negative_delta() -> None:
    try:
        FrameProcessing().execute(FrameRequest(delta_seconds=-0.1))
    except ValueError as exc:
        assert "non-negative" in str(exc)
    else:
        raise AssertionError("negative delta_seconds must be rejected")


# {
#   Responsibility: [
#     test_application_composition_returns_ui_commander: Verify that application wiring returns the UI entry object.
#   ]
#   Action: [
#     1: Construct the application with default stage configuration.
#     2: Assert that its public result is a UiCommander.
#   ]
#   Param: []
#   Return: []
# }
def test_application_composition_returns_ui_commander() -> None:
    app = create_application()
    assert isinstance(app, UiCommander)
