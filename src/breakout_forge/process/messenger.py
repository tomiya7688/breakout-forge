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
    #   Responsibility: [__init__: Handle init.]
    #   Action: [1: Handle init.]
    #   Param: [commander: Input commander.self: Forwards frame requests across the UI boundary. ]
    #   Return: [None]
    # }
    def __init__(self, commander: ProcessCommander) -> None:
        self._commander = commander

    # {
    #   Responsibility: [update_frame: Handle update frame.]
    #   Action: [1: Handle update frame.]
    #   Param: [request: Input request.self: Forwards frame requests across the UI boundary. ]
    #   Return: [FrameResult]
    # }
    def update_frame(self, request: FrameRequest) -> FrameResult:
        return self._commander.update_frame(request)
