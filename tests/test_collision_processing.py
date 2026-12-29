from dataclasses import dataclass

from breakout_forge.process.model.board import BlockLayer, Board
from breakout_forge.process.processing.collision import BoardCollisionProcessing


# {
#   "責務": {
#     "Ball": "衝突テスト用の位置・速度・サイズを変更可能な状態で保持する。"
#   },
#   "フィールド": {
#     "x": "プレイフィールド座標での現在の左端位置。",
#     "y": "プレイフィールド座標での現在の上端位置。",
#     "vx": "水平方向の速度。",
#     "vy": "垂直方向の速度。",
#     "size": "ボールの直径。"
#   }
# }
@dataclass
class Ball:
    x: float
    y: float
    vx: float
    vy: float
    size: float


# {
#   "責務": {
#     "_single_cell_board": "指定されたテストレイヤーを含む1×1のボードを作る。"
#   },
#   "処理": [
#     "(0, 0)にセルを作る。",
#     "指定された各レイヤーを追加する。",
#     "ボードを返す。"
#   ],
#   "引数": {
#     "*layers": "ボードセルに下から上の順で追加するレイヤー。"
#   },
#   "戻り値": [
#     "Board"
#   ]
# }
def _single_cell_board(*layers: BlockLayer) -> Board:
    board = Board.create_grid(
        columns=1,
        rows=1,
        origin_x=100.0,
        origin_y=100.0,
        cell_width=40.0,
        cell_height=20.0,
    )
    cell = board.cell_at(0, 0)
    for layer in layers:
        cell.push_layer(layer)
    return board


# {
#   "責務": {
#     "test_vertical_collision_reflects_and_damages_top_layer": "垂直衝突でボールが反射し、最上段レイヤーにダメージを与えることを確認する。"
#   },
#   "処理": [
#     "2回の攻撃に耐えるレイヤーを持つ1セルのボードを作り、ボールをセル上端に衝突させる。",
#     "衝突前のボール位置を使って衝突を解決する。",
#     "垂直速度が反転し、レイヤーのhpが1減り、ダメージ対象が最上段レイヤーと特定されることを確認する。"
#   ],
#   "引数": {},
#   "戻り値": []
# }
def test_vertical_collision_reflects_and_damages_top_layer() -> None:
    layer = BlockLayer(id="top", hp=2, max_hp=2)
    board = _single_cell_board(layer)
    ball = Ball(x=110.0, y=92.0, vx=0.0, vy=100.0, size=10.0)

    result = BoardCollisionProcessing().resolve(
        ball,
        board,
        previous_x=110.0,
        previous_y=88.0,
    )

    assert result.collided
    assert result.reflected_y
    assert not result.reflected_x
    assert ball.vy == -100.0
    assert layer.hp == 1
    assert result.damage is not None
    assert result.damage.target_layer_id == "top"


# {
#   "責務": {
#     "test_horizontal_collision_reflects_x": "水平衝突でx方向の速度が反転することを確認する。"
#   },
#   "処理": [
#     "1セルのボードの左端にボールを衝突させる。",
#     "衝突前の位置を使って衝突を解決する。",
#     "水平方向の速度が反転し、1回の攻撃で壊れるレイヤーが破壊されることを確認する。"
#   ],
#   "引数": {},
#   "戻り値": []
# }
def test_horizontal_collision_reflects_x() -> None:
    layer = BlockLayer(id="block")
    board = _single_cell_board(layer)
    ball = Ball(x=95.0, y=105.0, vx=100.0, vy=0.0, size=10.0)

    result = BoardCollisionProcessing().resolve(
        ball,
        board,
        previous_x=88.0,
        previous_y=105.0,
    )

    assert result.collided
    assert result.reflected_x
    assert not result.reflected_y
    assert ball.vx == -100.0
    assert layer.hp == 0


# {
#   "責務": {
#     "test_destroyed_top_layer_exposes_lower_layer_for_next_collision": "最上段レイヤーの破壊後、次の衝突で下のレイヤーが対象になることを確認する。"
#   },
#   "処理": [
#     "ボードセルに下段と上段のレイヤーを積む。",
#     "1回目の衝突を解決し、上段レイヤーが破壊されることを確認する。",
#     "2回目の衝突を解決し、新たに現れた下段レイヤーにダメージが入ることを確認する。"
#   ],
#   "引数": {},
#   "戻り値": []
# }
def test_destroyed_top_layer_exposes_lower_layer_for_next_collision() -> None:
    lower = BlockLayer(id="lower")
    upper = BlockLayer(id="upper")
    board = _single_cell_board(lower, upper)
    processing = BoardCollisionProcessing()

    first_ball = Ball(x=110.0, y=92.0, vx=0.0, vy=100.0, size=10.0)
    first = processing.resolve(
        first_ball,
        board,
        previous_x=110.0,
        previous_y=88.0,
    )
    assert first.damage is not None
    assert first.damage.target_layer_id == "upper"
    assert upper.hp == 0
    assert board.cell_at(0, 0).top_collidable_layer() is lower

    second_ball = Ball(x=110.0, y=92.0, vx=0.0, vy=100.0, size=10.0)
    second = processing.resolve(
        second_ball,
        board,
        previous_x=110.0,
        previous_y=88.0,
    )
    assert second.damage is not None
    assert second.damage.target_layer_id == "lower"
    assert lower.hp == 0
    assert board.cell_at(0, 0).empty


# {
#   "責務": {
#     "test_non_collidable_layer_is_skipped": "衝突不可のレイヤーが衝突判定の対象外になることを確認する。"
#   },
#   "処理": [
#     "衝突不可のレイヤーだけを含むセルに向けてボールを動かす。",
#     "衝突を解決する。",
#     "衝突が発生せず、レイヤーとボール速度が変化しないことを確認する。"
#   ],
#   "引数": {},
#   "戻り値": []
# }
def test_non_collidable_layer_is_skipped() -> None:
    decorative = BlockLayer(id="decorative", collidable=False)
    board = _single_cell_board(decorative)
    ball = Ball(x=110.0, y=92.0, vx=0.0, vy=100.0, size=10.0)

    result = BoardCollisionProcessing().resolve(
        ball,
        board,
        previous_x=110.0,
        previous_y=88.0,
    )

    assert not result.collided
    assert decorative.hp == 1
    assert ball.vy == 100.0


# {
#   "責務": {
#     "test_only_one_cell_is_damaged_when_ball_overlaps_multiple_cells": "ボールが複数セルに重なっても1セルだけがダメージを受けることを確認する。"
#   },
#   "処理": [
#     "1回の攻撃で壊れるレイヤーを持つ隣接セルを2つ作り、境界をまたぐ位置にボールを置く。",
#     "衝突を解決する。",
#     "2つのレイヤーのうち、ちょうど1つだけが破壊されることを確認する。"
#   ],
#   "引数": {},
#   "戻り値": []
# }
def test_only_one_cell_is_damaged_when_ball_overlaps_multiple_cells() -> None:
    board = Board.create_grid(
        columns=2,
        rows=1,
        origin_x=100.0,
        origin_y=100.0,
        cell_width=20.0,
        cell_height=20.0,
    )
    left = BlockLayer(id="left")
    right = BlockLayer(id="right")
    board.cell_at(0, 0).push_layer(left)
    board.cell_at(1, 0).push_layer(right)
    ball = Ball(x=115.0, y=95.0, vx=0.0, vy=100.0, size=10.0)

    result = BoardCollisionProcessing().resolve(
        ball,
        board,
        previous_x=115.0,
        previous_y=90.0,
    )

    assert result.collided
    destroyed = [layer.id for layer in (left, right) if layer.hp == 0]
    assert len(destroyed) == 1


# {
#   "責務": {
#     "test_no_overlap_returns_no_collision": "重なりがない場合に衝突なしが返ることを確認する。"
#   },
#   "処理": [
#     "(100, 100)から始まるボードセルから離れた(0, 0)にボールを置く。",
#     "衝突を解決する。",
#     "collidedがfalseで、ブロックのhpが1のままであることを確認する。"
#   ],
#   "引数": {},
#   "戻り値": []
# }
def test_no_overlap_returns_no_collision() -> None:
    layer = BlockLayer(id="block")
    board = _single_cell_board(layer)
    ball = Ball(x=0.0, y=0.0, vx=10.0, vy=10.0, size=10.0)

    result = BoardCollisionProcessing().resolve(
        ball,
        board,
        previous_x=0.0,
        previous_y=0.0,
    )

    assert not result.collided
    assert layer.hp == 1
