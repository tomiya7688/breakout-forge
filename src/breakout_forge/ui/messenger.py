"""UI-layer messaging boundary."""

from breakout_forge.contracts.frame import FrameRequest, FrameResult
from breakout_forge.process.messenger import ProcessMessenger


# {
#   Responsibility: [UiMessenger: Translate UI frame inputs into process-layer frame requests.]
#   Fields: [_process_messenger: Process-layer request boundary.]
# }
class UiMessenger:
    """Forward UI-originated requests to the process layer."""

    # {
    #   Responsibility: [__init__: Store the components and settings required by this processing unit.]
    #   Action: [1: Store the components and settings required by this processing unit.]
    #   Param: [self: Processing instance. process_messenger: Input process messenger.]
    #   Return: [None]
    # }
    def __init__(self, process_messenger: ProcessMessenger) -> None:
        self._process_messenger = process_messenger

    # {
    #   Responsibility: [update_frame: Forward frame timing and user controls to Process and return its result.]
    #   Action: [1: Forward frame timing and user controls to Process and return its result.]
    #   Param: [self: Processing instance. delta_seconds: Input delta seconds. start_requested: Input start requested. restart_requested: Input restart requested. move_axis: Input move axis.]
    #   Return: [FrameResult]
    # }
    def update_frame(
        self,
        delta_seconds: float,
        *,
        start_requested: bool = False,
        restart_requested: bool = False,
        move_axis: float = 0.0,
    ) -> FrameResult:
        return self._process_messenger.update_frame(
            FrameRequest(
                delta_seconds=delta_seconds,
                start_requested=start_requested,
                restart_requested=restart_requested,
                move_axis=move_axis,
            )
        )
