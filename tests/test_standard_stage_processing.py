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
#   "責務": {
#     "_stage": "指定されたグリッド、ブロック耐久値、スコアを設定したStandardStageProcessingを返す。"
#   },
#   "処理": [
#     "列数と行数からグリッド設定を作る。",
#     "左右余白20、上余白30、ブロック領域の高さ80、間隔2を固定し、ブロック耐久値とスコアから標準ステージ設定を作る。",
#     "400×300でcontain配置するプレイフィールドを使い、処理器を返す。"
#   ],
#   "引数": {
#     "columns": "ブロック列数（既定値2）。",
#     "rows": "ブロック行数（既定値2）。",
#     "block_hp": "各ブロックの初期耐久値（既定値1）。",
#     "score_per_layer": "レイヤー破壊時に加算する点数（既定値100）。"
#   },
#   "戻り値": ["StandardStageProcessing"]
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
#   "責務": {
#     "test_standard_stage_builds_board_from_stage_size": "グリッド設定に従ってボードの寸法とセル数が決まり、各ブロックの初期耐久値が設定されることを確認する。"
#   },
#   "処理": [
#     "列数3、行数4、各ブロックの耐久値2でステージを作る。",
#     "ボードの寸法、空でないセルが12個あること、および全ブロックの耐久値が2であることを検証する。"
#   ],
#   "引数": {},
#   "戻り値": []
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
#   "責務": {
#     "test_destroyed_layer_adds_score": "ブロックレイヤーを破壊すると設定したスコアが加算されることを確認する。"
#   },
#   "処理": [
#     "レイヤー破壊ごとに250点を加算するステージを作る。",
#     "0列0行でダメージ1、残り耐久値0、layer_destroyedがtrueの衝突結果を登録する。",
#     "ステージのスコアが250点であることを検証する。"
#   ],
#   "引数": {},
#   "戻り値": []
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
#   "責務": {
#     "test_reset_restores_blocks_and_score": "クリア済みステージをリセットするとボードが再構築され、スコアが0に戻ることを確認する。"
#   },
#   "処理": [
#     "1セルのステージを作り、ブロック耐久値を0にして破壊衝突を登録する。",
#     "リセット前にステージがクリア済みでスコアが100点であることを検証する。",
#     "resetを呼び、以前のボードとは異なる再構築済みのボードが返ることを検証する。",
#     "ステージが未クリアに戻り、スコアが0点で、ブロックの耐久値が1に復元されることを検証する。"
#   ],
#   "引数": {},
#   "戻り値": []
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
#   "責務": {
#     "test_frame_clear_and_restart_rebuild_standard_stage": "フレーム実行で標準ステージがクリアされ、再開時にREADY状態で再構築されることを確認する。"
#   },
#   "処理": [
#     "1セルの標準ステージを作り、パドル・ボール処理とフレーム処理に接続する。",
#     "開始要求付きでフレームを実行し、状態がCLEAR、スコアが100点、残存ブロックなしであることを検証する。",
#     "再開要求付きでフレームを実行し、状態がREADY、スコアが0点、ブロックが1個復元されることを検証する。"
#   ],
#   "引数": {},
#   "戻り値": []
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


# {
#   "責務": {
#     "test_standard_stage_clears_when_only_indestructible_blocks_remain": "破壊不能ブロックだけが残っている場合に標準ステージがクリア判定になることを確認する。"
#   },
#   "処理": [
#     "1セルの標準ステージを作成し、その最前面の層を破壊不能にする。",
#     "board.emptyはFalseだがstage.clearedはTrueになることを検証する。"
#   ],
#   "引数": {},
#   "戻り値": []
# }
def test_standard_stage_clears_when_only_indestructible_blocks_remain() -> None:
    stage = _stage(columns=1, rows=1)
    top = stage.board.cell_at(0, 0).top_layer()
    assert top is not None
    top.destructible = False

    assert stage.board.empty is False
    assert stage.cleared is True
