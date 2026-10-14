"""Pure process-layer work for one frame."""

from dataclasses import replace

from breakout_forge.contracts.frame import FrameRequest, FrameResult
from breakout_forge.contracts.gameplay import ImpactFeedback
from breakout_forge.contracts.game_state import GameState
from breakout_forge.contracts.mod_event import ModEvent, ModEventName
from breakout_forge.modding.api import ModApi
from breakout_forge.process.processing.paddle_ball_processing import PaddleBallProcessing
from breakout_forge.process.processing.stage_runtime import StageRuntime
from breakout_forge.process.processing.state_processing import StateProcessing


# {
#   Responsibility: [FrameProcessing: Coordinate process-layer work for one frame]
#   Fields: [_state_processing: Game-state transition handler. _paddle_ball_processing: Paddle and ball movement handler. _stage_processing: Active stage runtime. _mod_api: Optional event publisher for MOD subscribers.]
# }
class FrameProcessing:
    """Coordinate process-layer work for one frame."""

    # {
    #   Responsibility: [__init__: Store frame handlers and create a default game-state processor when needed]
    #   Action: [1: retain the supplied state processor or create one; 2: store optional gameplay, stage, and MOD handlers]
    #   Param: [self: Frame coordinator being initialized. state_processing: Optional game-state transition handler. paddle_ball_processing: Optional paddle and ball update handler. stage_processing: Optional active stage runtime. mod_api: Optional MOD event publisher.]
    #   Return: [None]
    # }
    def __init__(
        self,
        state_processing: StateProcessing | None = None,
        paddle_ball_processing: PaddleBallProcessing | None = None,
        stage_processing: StageRuntime | None = None,
        mod_api: ModApi | None = None,
    ) -> None:
        self._state_processing = state_processing or StateProcessing()
        self._paddle_ball_processing = paddle_ball_processing
        self._stage_processing = stage_processing
        self._mod_api = mod_api

    # {
    #   Responsibility: [state_processing: Expose the state-transition handler owned by the frame coordinator.]
    #   Action: [1: return the owned StateProcessing instance.]
    #   Param: [self: FrameProcessing coordinator for the current frame.]
    #   Return: [StateProcessing]
    # }
    @property
    def state_processing(self) -> StateProcessing:
        return self._state_processing

    # {
    #   Responsibility: [emit_stage_loaded: Publish a STAGE_LOADED event with stage identity and display name.]
    #   Action: [1: create the stage ID and name payload; 2: pass it to the shared MOD event publisher.]
    #   Param: [self: FrameProcessing coordinator for the current frame. stage_id: Identifier of the stage that has finished loading. stage_name: Display name of the loaded stage.]
    #   Return: [None]
    # }
    def emit_stage_loaded(self, stage_id: str, stage_name: str) -> None:
        self._emit(
            ModEventName.STAGE_LOADED,
            {"stage_id": stage_id, "stage_name": stage_name},
        )

    # {
    #   Responsibility: [_emit: Publish a MOD event when event handling is configured]
    #   Action: [1: skip publication when no MOD API is present; 2: create and publish the named event with its data]
    #   Param: [self: Frame coordinator publishing the event. name: Event name to publish. data: Event payload fields.]
    #   Return: [None]
    # }
    def _emit(self, name: ModEventName, data: dict[str, object]) -> None:
        if self._mod_api is not None:
            self._mod_api.emit(ModEvent(name=name, data=data))

    # {
    #   Responsibility: [_emit_collision_events: Publish block-hit, layer-destroyed, and cell-destroyed events from the latest collisions.]
    #   Action: [1: emit BLOCK_HIT for each block collision; 2: emit LAYER_DESTROYED for a destroyed layer; 3: emit CELL_DESTROYED when the destroyed layer leaves its cell empty.]
    #   Param: [self: FrameProcessing coordinator for the current frame.]
    #   Return: [None]
    # }
    def _emit_collision_events(self) -> None:
        if self._paddle_ball_processing is None:
            return
        for collision in self._paddle_ball_processing.last_board_collisions:
            damage = collision.damage
            self._emit(
                ModEventName.BLOCK_HIT,
                {
                    "column": collision.column,
                    "row": collision.row,
                    "reflected_x": collision.reflected_x,
                    "reflected_y": collision.reflected_y,
                    "layer_id": damage.target_layer_id if damage else None,
                },
            )
            if damage is None:
                continue
            if damage.layer_destroyed:
                self._emit(
                    ModEventName.LAYER_DESTROYED,
                    {
                        "column": damage.column,
                        "row": damage.row,
                        "layer_id": damage.target_layer_id,
                        "next_layer_id": damage.next_layer_id,
                    },
                )
            if damage.layer_destroyed and damage.cell_empty:
                self._emit(
                    ModEventName.CELL_DESTROYED,
                    {
                        "column": damage.column,
                        "row": damage.row,
                        "layer_id": damage.target_layer_id,
                    },
                )

    # {
    #   Responsibility: [execute: Apply inputs and gameplay updates for one frame and return the frame result]
    #   Action: [1: reject negative frame duration; 2: apply start or restart requests and emit transitions; 3: update gameplay while playing and publish collision events; 4: update stage completion or game-over state; 5: return state, gameplay, and impact feedback]
    #   Param: [self: Frame coordinator executing the update. request: Start/restart flags, elapsed frame time in seconds, and normalized paddle movement direction.]
    #   Return: [FrameResult]
    # }
    def execute(self, request: FrameRequest) -> FrameResult:
        if request.delta_seconds < 0:
            raise ValueError("delta_seconds must be non-negative")

        previous_state = self._state_processing.state
        state = self._state_processing.apply_requests(
            start_requested=request.start_requested,
            restart_requested=request.restart_requested,
        )
        if previous_state is GameState.READY and state is GameState.PLAYING:
            self._emit(ModEventName.GAME_START, {})

        impact_feedback: tuple[ImpactFeedback, ...] = ()
        if self._paddle_ball_processing is not None:
            returning_to_ready = (
                request.restart_requested
                or (previous_state is not GameState.READY and state is GameState.READY)
            )
            if returning_to_ready:
                if self._stage_processing is not None:
                    board = self._stage_processing.reset()
                    self._paddle_ball_processing.set_board(board)
                self._paddle_ball_processing.reset()

            if state is GameState.PLAYING:
                all_balls_lost = self._paddle_ball_processing.update(
                    request.delta_seconds,
                    request.move_axis,
                )
                self._emit(
                    ModEventName.GAME_UPDATE,
                    {"delta_seconds": request.delta_seconds},
                )
                for _ in range(self._paddle_ball_processing.last_paddle_hits):
                    self._emit(ModEventName.BALL_HIT_PADDLE, {})
                self._emit_collision_events()
                impact_feedback = tuple(
                    ImpactFeedback(
                        column=collision.column,
                        row=collision.row,
                        rect=collision.rect,
                        hp_before=collision.damage.hp_before if collision.damage else None,
                        hp_after=collision.damage.hp_after if collision.damage else None,
                        damage_applied=(
                            collision.damage.damage_applied if collision.damage else 0
                        ),
                        layer_destroyed=(
                            collision.damage.layer_destroyed if collision.damage else False
                        ),
                        next_layer_revealed=(
                            collision.damage.layer_destroyed
                            and not collision.damage.cell_empty
                            if collision.damage
                            else False
                        ),
                        cell_destroyed=(
                            collision.damage.layer_destroyed and collision.damage.cell_empty
                            if collision.damage
                            else False
                        ),
                    )
                    for collision in self._paddle_ball_processing.last_board_collisions
                    if collision.collided
                    and collision.column is not None
                    and collision.row is not None
                    and collision.rect is not None
                )

                if self._stage_processing is not None:
                    self._stage_processing.register_collisions(
                        self._paddle_ball_processing.last_board_collisions
                    )
                    if self._stage_processing.cleared:
                        state = self._state_processing.mark_clear()
                        self._emit(
                            ModEventName.STAGE_CLEARED,
                            {"score": self._stage_processing.score},
                        )
                    elif all_balls_lost:
                        state = self._state_processing.mark_game_over()
                        self._emit(
                            ModEventName.GAME_OVER,
                            {"score": self._stage_processing.score},
                        )
                elif all_balls_lost:
                    state = self._state_processing.mark_game_over()
                    self._emit(ModEventName.GAME_OVER, {})

            gameplay = self._paddle_ball_processing.snapshot()
            if self._stage_processing is not None:
                gameplay = replace(
                    gameplay,
                    blocks=self._stage_processing.block_snapshots(),
                    score=self._stage_processing.score,
                )
        else:
            gameplay = None

        return FrameResult(
            running=True,
            state=state,
            gameplay=gameplay,
            impact_feedback=impact_feedback,
        )
