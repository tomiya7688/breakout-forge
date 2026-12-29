import pytest

from breakout_forge.process.model.board import (
    BlockCell,
    BlockLayer,
    Board,
    RectValue,
    SourceRectValue,
)


# {
#   "責務": {
#     "test_board_create_grid_builds_all_cells": "グリッド生成時にボードの全セルが作られることを確認する。"
#   },
#   "処理": [
#     "原点を0以外に設定し、3列2行のグリッドを作る。",
#     "セルが6個あることを確認し、左上と右下のセル境界を検証する。"
#   ],
#   "引数": {},
#   "戻り値": []
# }
def test_board_create_grid_builds_all_cells() -> None:
    board = Board.create_grid(
        columns=3,
        rows=2,
        origin_x=10.0,
        origin_y=20.0,
        cell_width=30.0,
        cell_height=40.0,
    )

    assert len(board.cells()) == 6
    assert board.cell_at(0, 0).rect == RectValue(10.0, 20.0, 30.0, 40.0)
    assert board.cell_at(2, 1).rect == RectValue(70.0, 60.0, 30.0, 40.0)


# {
#   "責務": {
#     "test_cell_returns_top_alive_layer": "セルが最上段の生存レイヤーを返すことを確認する。"
#   },
#   "処理": [
#     "生存する最下段レイヤー、破壊済みの中段レイヤー、生存する最上段レイヤーを積む。",
#     "最上段レイヤーが返されることを確認する。",
#     "最上段を破壊し、生存する最下段レイヤーが返されることを確認する。"
#   ],
#   "引数": {},
#   "戻り値": []
# }
def test_cell_returns_top_alive_layer() -> None:
    cell = BlockCell(0, 0, RectValue(0, 0, 10, 10))
    bottom = BlockLayer(id="bottom")
    middle = BlockLayer(id="middle", hp=0, max_hp=1)
    top = BlockLayer(id="top", hp=2, max_hp=2)

    cell.push_layer(bottom)
    cell.push_layer(middle)
    cell.push_layer(top)

    assert cell.top_layer() is top

    top.hp = 0
    assert cell.top_layer() is bottom


# {
#   "責務": {
#     "test_collidable_and_visible_layers_are_resolved_independently": "衝突可能レイヤーと表示レイヤーが別々に決定されることを確認する。"
#   },
#   "処理": [
#     "非表示で衝突可能なレイヤーと、表示されていて衝突不可のレイヤーを積む。",
#     "表示判定は表示レイヤーを、衝突判定は衝突可能レイヤーを選ぶことを確認する。"
#   ],
#   "引数": {},
#   "戻り値": []
# }
def test_collidable_and_visible_layers_are_resolved_independently() -> None:
    cell = BlockCell(0, 0, RectValue(0, 0, 10, 10))
    collision_layer = BlockLayer(id="collision", visible=False)
    visual_layer = BlockLayer(id="visual", collidable=False)

    cell.push_layer(collision_layer)
    cell.push_layer(visual_layer)

    assert cell.top_visible_layer() is visual_layer
    assert cell.top_collidable_layer() is collision_layer


# {
#   "責務": {
#     "test_empty_cell_ignores_destroyed_layers": "セルが破壊済みレイヤーを空として扱うことを確認する。"
#   },
#   "処理": [
#     "破壊済みレイヤーだけを含むセルを作る。",
#     "セルが空であることを確認する。"
#   ],
#   "引数": {},
#   "戻り値": []
# }
def test_empty_cell_ignores_destroyed_layers() -> None:
    cell = BlockCell(
        0,
        0,
        RectValue(0, 0, 10, 10),
        layers=[BlockLayer(id="gone", hp=0, max_hp=1)],
    )

    assert cell.empty is True


# {
#   "責務": {
#     "test_layer_supports_asset_reference_and_source_rect_without_pygame": "pygameを読み込まずにレイヤーのアセット参照と元画像矩形を扱えることを確認する。"
#   },
#   "処理": [
#     "アセットID、元画像矩形、タグ、独自メタデータを持つレイヤーを作る。",
#     "pygameをインポートせずにアセット参照、矩形、タグが保持されることを確認する。"
#   ],
#   "引数": {},
#   "戻り値": []
# }
def test_layer_supports_asset_reference_and_source_rect_without_pygame() -> None:
    layer = BlockLayer(
        id="image-piece",
        asset_id="portrait.png",
        source_rect=SourceRectValue(32, 64, 16, 16),
        tags=frozenset({"target", "image"}),
        metadata={"custom": 123},
    )

    assert layer.asset_id == "portrait.png"
    assert layer.source_rect == SourceRectValue(32, 64, 16, 16)
    assert "target" in layer.tags


# {
#   "責務": {
#     "test_board_rejects_incomplete_or_duplicate_grid": "不完全または重複したグリッドをボードが拒否することを確認する。"
#   },
#   "処理": [
#     "セルが1つ欠けた2セルのボードを作る。",
#     "同じセルを2回含むボードを作る。",
#     "どちらの不正なグリッドでもValueErrorが発生することを確認する。"
#   ],
#   "引数": {},
#   "戻り値": []
# }
def test_board_rejects_incomplete_or_duplicate_grid() -> None:
    cell = BlockCell(0, 0, RectValue(0, 0, 10, 10))

    with pytest.raises(ValueError):
        Board(2, 1, [cell])

    with pytest.raises(ValueError):
        Board(2, 1, [cell, cell])


# {
#   "責務": {
#     "test_board_non_empty_cells_tracks_layer_stack": "ボードの非空セルがレイヤーの積層状態を追跡することを確認する。"
#   },
#   "処理": [
#     "ボードを作り、1つのセルに生存するターゲットレイヤーを追加する。",
#     "ボードが空でなく、そのセルを非空セルとして返すことを確認する。",
#     "レイヤーを破壊し、ボードが空になることを確認する。"
#   ],
#   "引数": {},
#   "戻り値": []
# }
def test_board_non_empty_cells_tracks_layer_stack() -> None:
    board = Board.create_grid(
        columns=2,
        rows=1,
        origin_x=0,
        origin_y=0,
        cell_width=10,
        cell_height=10,
    )
    board.cell_at(1, 0).push_layer(BlockLayer(id="target"))

    assert board.empty is False
    assert board.non_empty_cells() == (board.cell_at(1, 0),)

    board.cell_at(1, 0).top_layer().hp = 0  # type: ignore[union-attr]
    assert board.empty is True


# {
#   "責務": {
#     "test_invalid_hp_is_rejected": "不正なhp値が拒否されることを確認する。"
#   },
#   "処理": [
#     "現在のhit pointが最大値を超えるレイヤーを作る。",
#     "レイヤーの生成時にValueErrorが発生することを確認する。"
#   ],
#   "引数": {},
#   "戻り値": []
# }
def test_invalid_hp_is_rejected() -> None:
    with pytest.raises(ValueError):
        BlockLayer(id="bad", hp=2, max_hp=1)


# {
#   "責務": {
#     "test_board_has_destructible_target_ignores_indestructible_and_non_collidable": "破壊不能層や非衝突層だけが残る場合、破壊可能対象なしと判定されることを確認する。"
#   },
#   "処理": [
#     "破壊不能ブロックと非衝突の装飾レイヤーだけを置いたボードではFalseになることを検証する。",
#     "破壊可能な通常ブロックを追加するとTrueになることを検証する。",
#     "通常ブロックの上に破壊不能の蓋を重ねると最前面で到達できないためFalseになることを検証する。"
#   ],
#   "引数": {},
#   "戻り値": []
# }
def test_board_has_destructible_target_ignores_indestructible_and_non_collidable() -> None:
    board = Board.create_grid(
        columns=2,
        rows=1,
        origin_x=0,
        origin_y=0,
        cell_width=10,
        cell_height=10,
    )
    board.cell_at(0, 0).push_layer(BlockLayer(id="wall", destructible=False))
    board.cell_at(1, 0).push_layer(BlockLayer(id="decor", collidable=False, destructible=True))

    assert board.empty is False
    assert board.has_destructible_target is False

    board.cell_at(1, 0).push_layer(BlockLayer(id="target", collidable=True, destructible=True))
    assert board.has_destructible_target is True

    board.cell_at(1, 0).push_layer(BlockLayer(id="cap", collidable=True, destructible=False))
    assert board.has_destructible_target is False
