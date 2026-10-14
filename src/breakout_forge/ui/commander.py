"""UI-layer commander."""

from breakout_forge.ui.processing.runtime_processing import RuntimeProcessing


# {
#   Responsibility: [UiCommander: Expose the UI run operation to the application composition root.]
#   Fields: [_runtime_processing: Runtime loop controller.]
# }
class UiCommander:
    """Direct UI-layer processing without performing rendering/input work."""

    # {
    #   Responsibility: [__init__: Store the components and settings required by this processing unit.]
    #   Action: [1: Store the components and settings required by this processing unit.]
    #   Param: [self: UiCommander exposing the application run operation. runtime_processing: Pygame loop controller responsible for event polling, rendering, and shutdown.]
    #   Return: [None]
    # }
    def __init__(self, runtime_processing: RuntimeProcessing) -> None:
        self._runtime_processing = runtime_processing

    # {
    #   Responsibility: [run: Run the pygame game loop until the user exits or returns to stage selection.]
    #   Action: [1: Run the pygame game loop until the user exits or returns to stage selection.]
    #   Param: [self: UiCommander exposing the application run operation.]
    #   Return: [int]
    # }
    def run(self) -> int:
        return self._runtime_processing.run()
