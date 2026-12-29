"""pygame event polling and UI input translation."""

from dataclasses import dataclass

import pygame

from breakout_forge.contracts.game_state import GameState


# {
#   Responsibility: [UiFrameInput: Represent quit, gameplay, stage-selection, and movement input for one frame.]
#   Fields: [quit_requested: Whether the window should close. start_requested: Whether gameplay should start. restart_requested: Whether the stage should restart. stage_select_requested: Whether to return to the stage selector. move_axis: Normalized paddle movement input.]
# }
@dataclass(frozen=True, slots=True)
class UiFrameInput:
    quit_requested: bool = False
    start_requested: bool = False
    restart_requested: bool = False
    stage_select_requested: bool = False
    move_axis: float = 0.0


# {
#   Responsibility: [EventProcessing: Translate pygame events and keyboard state into framework-neutral input.]
#   Fields: [[]]
# }
class EventProcessing:
    """Translate pygame events into framework-neutral frame requests."""

    # {
    #   Responsibility: [poll: Read pygame events and return one frame of UI input.]
    #   Action: [1: Read pygame events and return one frame of UI input.]
    #   Param: [self: EventProcessing translator converting pygame input to frame input. state: Current game state used to decide whether the stage-select key is active.]
    #   Return: [UiFrameInput]
    # }
    def poll(self, state: GameState = GameState.READY) -> UiFrameInput:
        quit_requested = False
        start_requested = False
        restart_requested = False
        stage_select_requested = False

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                quit_requested = True
            elif event.type == pygame.KEYDOWN:
                if event.key in (pygame.K_SPACE, pygame.K_RETURN):
                    start_requested = True
                elif event.key == pygame.K_r:
                    restart_requested = True
                elif event.key in (pygame.K_ESCAPE, pygame.K_b) and state in {
                    GameState.CLEAR,
                    GameState.GAME_OVER,
                }:
                    stage_select_requested = True

        keys = pygame.key.get_pressed()
        left = bool(keys[pygame.K_LEFT] or keys[pygame.K_a])
        right = bool(keys[pygame.K_RIGHT] or keys[pygame.K_d])
        move_axis = float(right) - float(left)

        return UiFrameInput(
            quit_requested=quit_requested,
            start_requested=start_requested,
            restart_requested=restart_requested,
            stage_select_requested=stage_select_requested,
            move_axis=move_axis,
        )
