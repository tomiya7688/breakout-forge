from breakout_forge.app import create_application
from breakout_forge.contracts.frame import FrameRequest
from breakout_forge.process.processing.frame_processing import FrameProcessing
from breakout_forge.ui.commander import UiCommander


# {
#   "Responsibility": {
#     "test_frame_processing_accepts_non_negative_delta": "Verify that frame processing accepts a request with a positive delta."
#   },
#   "Action": [
#     "Execute frame processing with delta_seconds set to 1/60.",
#     "Assert that the result keeps the application running."
#   ],
#   "Param": {},
#   "Returns": []
# }
def test_frame_processing_accepts_non_negative_delta() -> None:
    result = FrameProcessing().execute(FrameRequest(delta_seconds=1 / 60))
    assert result.running is True


# {
#   "Responsibility": {
#     "test_frame_processing_rejects_negative_delta": "Verify that frame processing rejects a request with a negative delta."
#   },
#   "Action": [
#     "Execute frame processing with delta_seconds set to -0.1.",
#     "Assert that a ValueError mentions the non-negative requirement.",
#     "Fail if frame processing accepts the negative delta."
#   ],
#   "Param": {},
#   "Returns": []
# }
def test_frame_processing_rejects_negative_delta() -> None:
    try:
        FrameProcessing().execute(FrameRequest(delta_seconds=-0.1))
    except ValueError as exc:
        assert "non-negative" in str(exc)
    else:
        raise AssertionError("negative delta_seconds must be rejected")


# {
#   "Responsibility": {
#     "test_application_composition_returns_ui_commander": "Verify that application creation returns a UiCommander."
#   },
#   "Action": [
#     "Create the application with its default configuration.",
#     "Assert that the returned object is a UiCommander."
#   ],
#   "Param": {},
#   "Returns": []
# }
def test_application_composition_returns_ui_commander() -> None:
    app = create_application()
    assert isinstance(app, UiCommander)
