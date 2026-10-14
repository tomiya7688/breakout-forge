"""Process-layer commander."""

from breakout_forge.contracts.frame import FrameRequest, FrameResult
from breakout_forge.process.processing.frame_processing import FrameProcessing


# {
#   Responsibility: [ProcessCommander: Direct process-layer work without implementing game logic itself]
#   Fields: [_frame_processing: Frame coordinator that executes Process work.]
# }
class ProcessCommander:
    """Direct process-layer work without implementing game logic itself."""

    # {
    #   Responsibility: [__init__: Store the frame processor used to execute frame updates]
    #   Action: [1: retain the supplied FrameProcessing coordinator]
    #   Param: [self: Commander instance being initialized. frame_processing: Coordinator that processes frame requests.]
    #   Return: [None]
    # }
    def __init__(self, frame_processing: FrameProcessing) -> None:
        self._frame_processing = frame_processing

    # {
    #   Responsibility: [update_frame: Dispatch one frame request to the frame processor]
    #   Action: [1: execute the request through FrameProcessing; 2: return the resulting frame state]
    #   Param: [self: Commander dispatching the frame. request: Frame state, elapsed time, and movement controls to process.]
    #   Return: [FrameResult]
    # }
    def update_frame(self, request: FrameRequest) -> FrameResult:
        return self._frame_processing.execute(request)
