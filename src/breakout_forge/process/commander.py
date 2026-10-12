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
    #   Responsibility: [__init__: Handle init.]
    #   Action: [1: Handle init.]
    #   Param: [frame_processing: Input frame processing.self: Dispatches frame requests to Process processing. ]
    #   Return: [None]
    # }
    def __init__(self, frame_processing: FrameProcessing) -> None:
        self._frame_processing = frame_processing

    # {
    #   Responsibility: [update_frame: Handle update frame.]
    #   Action: [1: Handle update frame.]
    #   Param: [request: Input request.self: Dispatches frame requests to Process processing. ]
    #   Return: [FrameResult]
    # }
    def update_frame(self, request: FrameRequest) -> FrameResult:
        return self._frame_processing.execute(request)
