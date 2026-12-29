from breakout_forge.contracts.frame import FrameRequest
from breakout_forge.contracts.game_state import GameState
from breakout_forge.contracts.layer_damage import LayerDamageResult
from breakout_forge.contracts.settings import (
    GameplaySettings,
    GridSettings,
    PlayfieldSettings,
    SizeSettings,
    StandardStageSettings,
    VectorSettings,
)
from breakout_forge.process.processing.collision import BoardCollisionResult
from breakout_forge.process.processing.frame_processing import FrameProcessing
from breakout_forge.process.processing.paddle_ball_processing import PaddleBallProcessing
from breakout_forge.process.processing.standard_stage_processing import StandardStageProcessing


# {
#   "Responsibility": {
#     "_stage": "Return StandardStageProcessing configured with the requested grid, block HP, and score."
#   },
#   "Action": [
#     "Build grid settings from columns and rows.",
#     "Build standard-stage settings from block HP and score using fixed left/right margins of 20, top margin 30, area height 80, and gaps of 2.",
#     "Return the processor using a 400-by-300 contain-fit playfield."
#   ],
#   "Param": {
#     "columns": "Number of block columns (default 2).",
#     "rows": "Number of block rows (default 2).",
#     "block_hp": "Initial hit points per block (default 1).",
#     "score_per_layer": "Points per destroyed layer (default 100)."
#   },
#   "Returns": ["StandardStageProcessing"]
# }
def _stage(
    *,
    columns: int = 2,
    rows: int = 2,
    block_hp: int = 1,
    score_per_layer: int = 100,
) -> StandardStageProcessing:
    return StandardStageProcessing(
        GridSettings(columns=columns, rows=rows),
        StandardStageSettings(
            left_margin=20,
            right_margin=20,
            top_margin=30,
            block_area_height=80,
            gap_x=2,
            gap_y=2,
            block_hp=block_hp,
            score_per_layer=score_per_layer,
        ),
        PlayfieldSettings(width=400, height=300, fit="contain"),
    )


# {
#   "Responsibility": {
#     "test_standard_stage_builds_board_from_stage_size": "Verify that grid settings determine board dimensions, cell count, and each block's initial HP."
#   },
#   "Action": [
#     "Create a stage with three columns, four rows, and two HP per block.",
#     "Assert the board dimensions, twelve non-empty cells, and two HP on every block."
#   ],
#   "Param": {},
#   "Returns": []
# }
def test_standard_stage_builds_board_from_stage_size() -> None:
    stage = _stage(columns=3, rows=4, block_hp=2)

    assert stage.board.columns == 3
    assert stage.board.rows == 4
    assert len(stage.board.non_empty_cells()) == 12
    assert all(
        cell.top_layer() is not None and cell.top_layer().hp == 2 for cell in stage.board.cells()
    )


# {
#   "Responsibility": {
#     "test_destroyed_layer_adds_score": "Verify that destroying a block layer awards the configured score."
#   },
#   "Action": [
#     "Create a stage configured to award 250 points per destroyed layer.",
#     "Register a collision result for column zero and row zero with one damage applied, zero HP remaining, and layer_destroyed true.",
#     "Assert that the stage score is 250."
#   ],
#   "Param": {},
#   "Returns": []
# }
def test_destroyed_layer_adds_score() -> None:
    stage = _stage(score_per_layer=250)

    stage.register_collisions(
        (
            BoardCollisionResult(
                collided=True,
                column=0,
                row=0,
                damage=LayerDamageResult(
                    column=0,
                    row=0,
                    target_layer_id="standard-0-0",
                    damage_requested=1,
                    damage_applied=1,
                    hp_before=1,
                    hp_after=0,
                    layer_destroyed=True,
                    cell_empty=True,
                    next_layer_id=None,
                ),
            ),
        )
    )

    assert stage.score == 250


# {
#   "Responsibility": {
#     "test_reset_restores_blocks_and_score": "Verify that resetting a cleared stage rebuilds its board and resets its score to zero."
#   },
#   "Action": [
#     "Create a one-cell stage, set its block HP to zero, and register its destruction collision.",
#     "Assert that the stage is cleared and has 100 points before reset.",
#     "Call reset and assert it returns the rebuilt stage board, which is not the old board object.",
#     "Assert that the stage is no longer cleared, its score is zero, and the restored block has one HP."
#   ],
#   "Param": {},
#   "Returns": []
# }
def test_reset_restores_blocks_and_score() -> None:
    stage = _stage(columns=1, rows=1)
    cell = stage.board.cell_at(0, 0)
    cell.top_layer().hp = 0
    stage.register_collisions(
        (
            BoardCollisionResult(
                collided=True,
                column=0,
                row=0,
                damage=LayerDamageResult(
                    column=0,
                    row=0,
                    target_layer_id="standard-0-0",
                    damage_requested=1,
                    damage_applied=1,
                    hp_before=1,
                    hp_after=0,
                    layer_destroyed=True,
                    cell_empty=True,
                    next_layer_id=None,
                ),
            ),
        )
    )
    assert stage.cleared
    assert stage.score == 100

    old_board = stage.board
    new_board = stage.reset()

    assert new_board is stage.board
    assert new_board is not old_board
    assert not stage.cleared
    assert stage.score == 0
    assert stage.board.cell_at(0, 0).top_layer().hp == 1


# {
#   "Responsibility": {
#     "test_frame_clear_and_restart_rebuild_standard_stage": "Verify that a frame execution clears the standard stage and restart rebuilds it in READY state."
#   },
#   "Action": [
#     "Create a one-cell standard stage and connect it to paddle-ball and frame processing.",
#     "Execute a frame with start requested; assert CLEAR state, 100 points, and no remaining blocks.",
#     "Execute a frame with restart requested; assert READY state, zero points, and one restored block."
#   ],
#   "Param": {},
#   "Returns": []
# }
def test_frame_clear_and_restart_rebuild_standard_stage() -> None:
    playfield = PlayfieldSettings(width=400, height=300, fit="contain")
    stage = StandardStageProcessing(
        GridSettings(columns=1, rows=1),
        StandardStageSettings(
            left_margin=190,
            right_margin=180,
            top_margin=220,
            block_area_height=20,
            gap_x=1,
            gap_y=1,
            block_hp=1,
            score_per_layer=100,
        ),
        playfield,
    )
    paddle_ball = PaddleBallProcessing(
        GameplaySettings(
            ball_speed=100.0,
            ball_size=10,
            ball_initial_direction=VectorSettings(x=1.0, y=-1.0),
            paddle_speed=200.0,
            paddle_size=SizeSettings(width=80, height=10),
            paddle_bottom_margin=20,
        ),
        playfield,
        board=stage.board,
    )
    frame = FrameProcessing(
        paddle_ball_processing=paddle_ball,
        stage_processing=stage,
    )

    result = frame.execute(FrameRequest(delta_seconds=0.25, start_requested=True))

    assert result.state is GameState.CLEAR
    assert result.gameplay is not None
    assert result.gameplay.score == 100
    assert result.gameplay.blocks == ()

    restarted = frame.execute(FrameRequest(delta_seconds=0.0, restart_requested=True))

    assert restarted.state is GameState.READY
    assert restarted.gameplay is not None
    assert restarted.gameplay.score == 0
    assert len(restarted.gameplay.blocks) == 1
