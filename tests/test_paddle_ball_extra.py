from dataclasses import replace

from tests.test_paddle_ball_processing import _processing

from breakout_forge.process.model.board import BlockLayer, Board
from breakout_forge.process.processing.paddle_ball_processing import PaddleBallProcessing


def _drop_on_right_edge(processing: PaddleBallProcessing) -> None:
    paddle = processing.snapshot().paddle
    ball = processing._balls[0]
    ball.x = paddle.x + paddle.width - ball.size
    ball.y = paddle.y - ball.size - 1.0
    ball.vx = 0.0
    ball.vy = 100.0
    processing.update(0.02, move_axis=0.0)


# {
#   "責務": {
#     "test_paddle_edge_hit_changes_angle_and_keeps_speed": "パドル端に当たると角度が変わり、速さが保たれることを確認する。"
#   },
#   "処理": ["右端へ落として反射させ、右上向きかつ速さ不変を検証する。"],
#   "引数": {},
#   "戻り値": []
# }
def test_paddle_edge_hit_changes_angle_and_keeps_speed() -> None:
    processing = _processing()
    _drop_on_right_edge(processing)
    ball = processing._balls[0]

    assert ball.vx > 50.0
    assert ball.vy < 0.0
    assert abs((ball.vx**2 + ball.vy**2) ** 0.5 - 100.0) < 1e-6


# {
#   "責務": {
#     "test_zero_bounce_angle_keeps_plain_reflection": "最大角度0の設定では単純な上向き反射になることを確認する。"
#   },
#   "処理": ["最大角度0で右端へ落とし、横速度が変わらないことを検証する。"],
#   "引数": {},
#   "戻り値": []
# }
def test_zero_bounce_angle_keeps_plain_reflection() -> None:
    processing = _processing()
    processing._settings = replace(processing._settings, paddle_max_bounce_angle=0.0)
    _drop_on_right_edge(processing)
    ball = processing._balls[0]

    assert ball.vx == 0.0
    assert ball.vy == -100.0


# {
#   "責務": {
#     "test_fast_ball_does_not_tunnel_through_paddle": "1フレームの移動距離が大きい高速ボールでもパドルをすり抜けずに反射することを確認する。"
#   },
#   "処理": [
#     "パドルの上方から1フレームでパドル下端を越える速度で真下へ落とす。",
#     "ボールが落下扱いにならず、パドルに当たって上向きに反射することを検証する。"
#   ],
#   "引数": {},
#   "戻り値": []
# }
def test_fast_ball_does_not_tunnel_through_paddle() -> None:
    processing = _processing()
    paddle = processing.snapshot().paddle
    ball = processing._balls[0]
    ball.x = paddle.x + (paddle.width - ball.size) / 2.0
    ball.y = paddle.y - ball.size - 20.0
    ball.vx = 0.0
    ball.vy = 2000.0

    all_lost = processing.update(0.05, move_axis=0.0)

    assert all_lost is False
    assert processing.last_paddle_hits == 1
    assert processing._balls[0].vy < 0.0


# {
#   "責務": {
#     "test_fast_ball_does_not_tunnel_through_thin_block": "高速ボールでも薄いブロックをすり抜けずに衝突・破壊することを確認する。"
#   },
#   "処理": [
#     "薄い1セルのブロックの下から1フレームで貫通する速度で真上へ飛ばす。",
#     "衝突が1回記録され、ブロックが破壊され、ボールが下向きに反射することを検証する。"
#   ],
#   "引数": {},
#   "戻り値": []
# }
def test_fast_ball_does_not_tunnel_through_thin_block() -> None:
    board = Board.create_grid(
        columns=1,
        rows=1,
        origin_x=150.0,
        origin_y=100.0,
        cell_width=100.0,
        cell_height=8.0,
    )
    board.cell_at(0, 0).push_layer(BlockLayer(id="thin"))
    processing = _processing(board=board)
    ball = processing._balls[0]
    ball.x = 195.0
    ball.y = 140.0
    ball.vx = 0.0
    ball.vy = -2000.0

    processing.update(0.05, move_axis=0.0)

    assert len(processing.last_board_collisions) == 1
    assert board.cell_at(0, 0).empty is True
    assert processing._balls[0].vy > 0.0


# {
#   "責務": {
#     "test_ball_accelerates_on_block_hit_up_to_max_speed": "ブロック衝突時に増分だけ加速し、上限速度を超えないことを確認する。"
#   },
#   "処理": [
#     "増分25、上限140でブロックへ2回衝突させる。",
#     "1回目は速さ125、2回目は上限の140で止まることを検証する。"
#   ],
#   "引数": {},
#   "戻り値": []
# }
def test_ball_accelerates_on_block_hit_up_to_max_speed() -> None:
    board = Board.create_grid(
        columns=1,
        rows=1,
        origin_x=150.0,
        origin_y=100.0,
        cell_width=100.0,
        cell_height=20.0,
    )
    board.cell_at(0, 0).push_layer(BlockLayer(id="hard", hp=3, max_hp=3))
    processing = _processing(board=board)
    processing._settings = replace(
        processing._settings,
        ball_speed_increment=25.0,
        ball_max_speed=140.0,
    )

    ball = processing._balls[0]
    ball.x = 195.0
    ball.y = 125.0
    ball.vx = 0.0
    ball.vy = -100.0
    processing.update(0.1, move_axis=0.0)
    assert abs((ball.vx**2 + ball.vy**2) ** 0.5 - 125.0) < 1e-6

    ball.x = 195.0
    ball.y = 125.0
    ball.vx = 0.0
    ball.vy = -125.0
    processing.update(0.1, move_axis=0.0)
    assert abs((ball.vx**2 + ball.vy**2) ** 0.5 - 140.0) < 1e-6


# {
#   "責務": {
#     "test_ball_speed_unchanged_when_increment_is_zero": "増分0の既定設定ではブロック衝突後も速さが変わらないことを確認する。"
#   },
#   "処理": [
#     "既定設定でブロックへ衝突させ、速さ100のまま変わらないことを検証する。"
#   ],
#   "引数": {},
#   "戻り値": []
# }
def test_ball_speed_unchanged_when_increment_is_zero() -> None:
    board = Board.create_grid(
        columns=1,
        rows=1,
        origin_x=150.0,
        origin_y=100.0,
        cell_width=100.0,
        cell_height=20.0,
    )
    board.cell_at(0, 0).push_layer(BlockLayer(id="normal"))
    processing = _processing(board=board)
    ball = processing._balls[0]
    ball.x = 195.0
    ball.y = 125.0
    ball.vx = 0.0
    ball.vy = -100.0

    processing.update(0.1, move_axis=0.0)
    assert abs((ball.vx**2 + ball.vy**2) ** 0.5 - 100.0) < 1e-6
