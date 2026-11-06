from breakout_forge.contracts.settings import (
    GameplaySettings,
    PlayfieldSettings,
    SizeSettings,
    VectorSettings,
)
from breakout_forge.process.model.board import BlockLayer, Board
from breakout_forge.process.processing.paddle_ball_processing import PaddleBallProcessing


# {
#   "責務": {
#     "_processing": "標準のテスト設定でパドルとボールの処理器を作成する。"
#   },
#   "処理": [
#     "固定のゲームプレイ設定とプレイフィールド設定を作成する。",
#     "指定されている場合はボードを渡す。",
#     "処理器を返す。"
#   ],
#   "引数": {
#     "board": "衝突を扱う場合に使用する省略可能なボード。"
#   },
#   "戻り値": ["PaddleBallProcessing"]
# }
def _processing(board: Board | None = None) -> PaddleBallProcessing:
    return PaddleBallProcessing(
        GameplaySettings(
            ball_speed=100.0,
            ball_size=10,
            ball_initial_direction=VectorSettings(x=1.0, y=-1.0),
            paddle_speed=200.0,
            paddle_size=SizeSettings(width=80, height=10),
            paddle_bottom_margin=20,
        ),
        PlayfieldSettings(width=400, height=300, fit="contain"),
        board=board,
    )


# {
#   "責務": {
#     "test_paddle_moves_and_is_clamped_to_playfield": "パドルが移動し、プレイフィールド内に制限されることを確認する。"
#   },
#   "処理": [
#     "ボードなしでパドルとボールの処理器を作成する。",
#     "長い更新時間を指定してパドルを右へ移動させる。",
#     "パドルがプレイフィールドの境界で止まることを検証する。"
#   ],
#   "引数": {},
#   "戻り値": []
# }
def test_paddle_moves_and_is_clamped_to_playfield() -> None:
    processing = _processing()

    processing.update(10.0, move_axis=1.0)
    snapshot = processing.snapshot()

    assert snapshot.paddle.x == 320.0


# {
#   "責務": {
#     "test_ball_moves_while_playing_update_runs": "更新処理中にボールが移動することを確認する。"
#   },
#   "処理": [
#     "初期状態のボールスナップショットを取得する。",
#     "パドルを動かさずに更新処理を実行する。",
#     "ボールの位置が変化したことを検証する。"
#   ],
#   "引数": {},
#   "戻り値": []
# }
def test_ball_moves_while_playing_update_runs() -> None:
    processing = _processing()
    before = processing.snapshot().balls[0]

    processing.update(0.1, move_axis=0.0)
    after = processing.snapshot().balls[0]

    assert (after.x, after.y) != (before.x, before.y)


# {
#   "責務": {
#     "test_reset_restores_ball_and_paddle": "リセットでボールとパドルが初期状態に戻ることを確認する。"
#   },
#   "処理": [
#     "初期状態のスナップショットを取得する。",
#     "処理器を更新してパドルとボールを動かす。",
#     "処理器をリセットし、スナップショットが初期状態と一致することを検証する。"
#   ],
#   "引数": {},
#   "戻り値": []
# }
def test_reset_restores_ball_and_paddle() -> None:
    processing = _processing()
    initial = processing.snapshot()
    processing.update(0.5, move_axis=-1.0)

    processing.reset()

    assert processing.snapshot() == initial


# {
#   "責務": {
#     "test_update_routes_ball_collision_damage_to_board": "更新処理でボールの衝突ダメージがボードへ渡されることを確認する。"
#   },
#   "処理": [
#     "耐久値2のターゲットレイヤーを持つ1セルのボードを作成する。",
#     "ボールがターゲットに衝突するよう更新処理を実行する。",
#     "ターゲットの耐久値が1減り、衝突結果にセルとレイヤーが記録されることを検証する。"
#   ],
#   "引数": {},
#   "戻り値": []
# }
def test_update_routes_ball_collision_damage_to_board() -> None:
    board = Board.create_grid(
        columns=1,
        rows=1,
        origin_x=200.0,
        origin_y=240.0,
        cell_width=30.0,
        cell_height=10.0,
    )
    layer = BlockLayer(id="target", hp=2, max_hp=2)
    board.cell_at(0, 0).push_layer(layer)
    processing = _processing(board)

    processing.update(0.1, move_axis=0.0)

    assert layer.hp == 1
    assert len(processing.last_board_collisions) == 1
    collision = processing.last_board_collisions[0]
    assert collision.column == 0
    assert collision.row == 0
    assert collision.damage is not None
    assert collision.damage.target_layer_id == "target"
