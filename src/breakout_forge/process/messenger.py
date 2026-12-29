"""Process-layer messaging boundary."""

from breakout_forge.contracts.frame import FrameRequest, FrameResult
from breakout_forge.process.commander import ProcessCommander


# {
#   Responsibility: [ProcessMessenger: Carry requests across the UI/Process boundary]
#   Fields: [_commander: Process commander receiving frame requests.]
# }
class ProcessMessenger:
    """Carry requests across the UI/Process boundary."""

    # {
    #   Responsibility: [__init__: Store the commander that receives UI frame requests]
    #   Action: [1: retain the supplied ProcessCommander for subsequent forwarding]
    #   Param: [self: Messenger instance being initialized. commander: ProcessCommander that handles frame requests.]
    #   Return: [None]
    # }
    def __init__(self, commander: ProcessCommander) -> None:
        self._commander = commander

    # {
    #   Responsibility: [update_frame: Forward a UI frame request to the Process commander]
    #   Action: [1: pass the request to the commander; 2: return the resulting frame state]
    #   Param: [self: Messenger forwarding the request. request: Frame state, elapsed time, and movement controls to forward.]
    #   Return: [FrameResult]
    # }
    def update_frame(self, request: FrameRequest) -> FrameResult:
        return self._commander.update_frame(request)
