from dataclasses import replace

from tests.test_paddle_ball_processing import _processing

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
