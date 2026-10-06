"""pygame-specific UI runtime processing."""

from __future__ import annotations

import pygame

from breakout_forge.contracts.image_asset import PreparedImageAsset
from breakout_forge.contracts.game_state import GameState
from breakout_forge.contracts.settings import (
    AppearanceSettings,
    DisplaySettings,
    ImpactFeedbackSettings,
)
from breakout_forge.ui.messenger import UiMessenger
from breakout_forge.ui.processing.event_processing import EventProcessing
from breakout_forge.ui.processing.render_processing import RenderProcessing


# {
#   Responsibility: [RuntimeProcessing: Own pygame initialization, frame timing, event polling, rendering, and shutdown.]
#   Fields: [_messenger: UI-to-Process boundary. _display_settings: Window and frame-rate settings. _appearance_settings: Rendering settings. _event_processing: Input translator. _render_processing: Drawing unit.]
# }
class RuntimeProcessing:
    """Own the pygame loop while delegating event and render work."""

    # {
    #   Responsibility: [__init__: Store the components and settings required by this processing unit.]
    #   Action: [1: Store the components and settings required by this processing unit.]
    #   Param: [self: Processing instance. messenger: Input messenger. display_settings: Input display settings. appearance_settings: Input appearance settings. event_processing: Input event processing. render_processing: Input render processing. prepared_assets: Input prepared assets. stage_name: Input stage name. impact_feedback_settings: Input impact feedback settings.]
    #   Return: [None]
    # }
    def __init__(
        self,
        messenger: UiMessenger,
        display_settings: DisplaySettings,
        appearance_settings: AppearanceSettings,
        event_processing: EventProcessing | None = None,
        render_processing: RenderProcessing | None = None,
        prepared_assets: tuple[PreparedImageAsset, ...] = (),
        stage_name: str = "Breakout Forge",
        impact_feedback_settings: ImpactFeedbackSettings | None = None,
    ) -> None:
        self._messenger = messenger
        self._display_settings = display_settings
        self._appearance_settings = appearance_settings
        self._event_processing = event_processing or EventProcessing()
        self._render_processing = render_processing or RenderProcessing(
            appearance_settings,
            prepared_assets=prepared_assets,
            stage_name=stage_name,
            impact_feedback_settings=impact_feedback_settings,
        )

    # {
    #   Responsibility: [run: Run the pygame game loop until the user exits or returns to stage selection.]
    #   Action: [1: Run the pygame game loop until the user exits or returns to stage selection.]
    #   Param: [self: Processing instance.]
    #   Return: [int]
    # }
    def run(self) -> int:
        pygame.init()
        try:
            screen = pygame.display.set_mode(
                (self._display_settings.width, self._display_settings.height)
            )
            pygame.display.set_caption(self._display_settings.title)
            clock = pygame.time.Clock()
            running = True
            state = GameState.READY

            while running:
                frame_input = self._event_processing.poll(state)
                if frame_input.quit_requested:
                    break
                if frame_input.stage_select_requested:
                    return 1

                delta_seconds = clock.tick(self._display_settings.fps) / 1000.0
                result = self._messenger.update_frame(
                    delta_seconds,
                    start_requested=frame_input.start_requested,
                    restart_requested=frame_input.restart_requested,
                    move_axis=frame_input.move_axis,
                )
                running = result.running
                state = result.state
                self._render_processing.render(screen, result, delta_seconds)

            return 0
        finally:
            pygame.quit()
