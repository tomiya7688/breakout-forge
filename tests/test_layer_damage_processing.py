import pytest

from breakout_forge.process.model.board import BlockCell, BlockLayer, RectValue
from breakout_forge.process.processing.layer_damage_processing import LayerDamageProcessing


# {
#   "責務": {
#     "_cell": "レイヤーダメージテスト用に、変更可能なボードセルを作る。"
#   },
#   "処理": [
#     "テストで使うセル状態を作る。",
#     "ダメージ処理用にセルを返す。"
#   ],
#   "引数": {
#     "*layers": "セルに下から上の順で配置するレイヤー。"
#   },
#   "戻り値": [
#     "BlockCell"
#   ]
# }
def _cell(*layers: BlockLayer) -> BlockCell:
    return BlockCell(
        column=2,
        row=3,
        rect=RectValue(x=0, y=0, width=10, height=10),
        layers=list(layers),
    )


# {
#   "責務": {
#     "test_hp_two_layer_requires_two_hits": "hpが2のレイヤーを破壊するには2回の攻撃が必要なことを確認する。"
#   },
#   "処理": [
#     "hpが2のレイヤーを持つセルを作る。",
#     "2回ダメージを適用する。",
#     "1回目でhpが1となり、2回目でレイヤーが破壊されてセルが空になることを確認する。"
#   ],
#   "引数": {},
#   "戻り値": []
# }
def test_hp_two_layer_requires_two_hits() -> None:
    cell = _cell(BlockLayer(id="armor", hp=2, max_hp=2))
    processing = LayerDamageProcessing()

    first = processing.apply(cell)
    second = processing.apply(cell)

    assert first.hp_before == 2
    assert first.hp_after == 1
    assert first.layer_destroyed is False
    assert second.hp_before == 1
    assert second.hp_after == 0
    assert second.layer_destroyed is True
    assert cell.empty is True


# {
#   "責務": {
#     "test_destroying_top_layer_exposes_lower_layer": "最上段レイヤーを破壊すると下段レイヤーが現れることを確認する。"
#   },
#   "処理": [
#     "1つのセルにbackground、main、armorの各レイヤーを積む。",
#     "最上段レイヤーに1回ダメージを与える。",
#     "armorが破壊され、mainが最上段レイヤーになることを確認する。"
#   ],
#   "引数": {},
#   "戻り値": []
# }
def test_destroying_top_layer_exposes_lower_layer() -> None:
    cell = _cell(
        BlockLayer(id="background"),
        BlockLayer(id="main"),
        BlockLayer(id="armor"),
    )
    processing = LayerDamageProcessing()

    result = processing.apply(cell)

    assert result.target_layer_id == "armor"
    assert result.layer_destroyed is True
    assert result.next_layer_id == "main"
    assert cell.top_layer().id == "main"


# {
#   "責務": {
#     "test_destroying_last_layer_makes_cell_empty": "最後のレイヤーを破壊するとセルが空になることを確認する。"
#   },
#   "処理": [
#     "レイヤーを1つ持つセルを作り、ダメージを与える。",
#     "結果がセルを空と報告し、次のレイヤーがないことを確認する。"
#   ],
#   "引数": {},
#   "戻り値": []
# }
def test_destroying_last_layer_makes_cell_empty() -> None:
    cell = _cell(BlockLayer(id="only"))

    result = LayerDamageProcessing().apply(cell)

    assert result.cell_empty is True
    assert result.next_layer_id is None
    assert cell.empty is True


# {
#   "責務": {
#     "test_indestructible_top_layer_blocks_damage_to_lower_layers": "破壊不能な最上段レイヤーが下段へのダメージを防ぐことを確認する。"
#   },
#   "処理": [
#     "破壊不能なshieldの下に破壊可能なレイヤーを積む。",
#     "5ポイントのダメージを適用する。",
#     "ダメージが無視され、両レイヤーのhpが変わらないことを確認する。"
#   ],
#   "引数": {},
#   "戻り値": []
# }
def test_indestructible_top_layer_blocks_damage_to_lower_layers() -> None:
    lower = BlockLayer(id="lower", hp=1, max_hp=1)
    shield = BlockLayer(id="shield", hp=1, max_hp=1, destructible=False)
    cell = _cell(lower, shield)

    result = LayerDamageProcessing().apply(cell, damage=5)

    assert result.ignored_reason == "indestructible"
    assert result.damage_applied == 0
    assert shield.hp == 1
    assert lower.hp == 1
    assert result.next_layer_id == "shield"


# {
#   "責務": {
#     "test_non_collidable_top_layer_does_not_hide_collidable_target": "衝突不可の最上段レイヤーが衝突可能な対象を隠さないことを確認する。"
#   },
#   "処理": [
#     "衝突可能な対象の上に衝突不可の装飾レイヤーを置く。",
#     "セルにダメージを適用する。",
#     "装飾レイヤーを残したまま対象レイヤーが破壊されることを確認する。"
#   ],
#   "引数": {},
#   "戻り値": []
# }
def test_non_collidable_top_layer_does_not_hide_collidable_target() -> None:
    target = BlockLayer(id="target", hp=1, max_hp=1)
    decoration = BlockLayer(id="decoration", collidable=False, destructible=False)
    cell = _cell(target, decoration)

    result = LayerDamageProcessing().apply(cell)

    assert result.target_layer_id == "target"
    assert result.layer_destroyed is True
    assert cell.top_layer().id == "decoration"
    assert result.cell_empty is False
    assert result.next_layer_id is None


# {
#   "責務": {
#     "test_excess_damage_does_not_spill_into_next_layer": "余剰ダメージが次のレイヤーに引き継がれないことを確認する。"
#   },
#   "処理": [
#     "1回で壊れる上段レイヤーを、3回の攻撃に耐える下段レイヤーの上に積む。",
#     "99ポイントのダメージを適用する。",
#     "ダメージは1ポイントだけ適用され、下段レイヤーが変化しないことを確認する。"
#   ],
#   "引数": {},
#   "戻り値": []
# }
def test_excess_damage_does_not_spill_into_next_layer() -> None:
    lower = BlockLayer(id="lower", hp=3, max_hp=3)
    upper = BlockLayer(id="upper", hp=1, max_hp=1)
    cell = _cell(lower, upper)

    result = LayerDamageProcessing().apply(cell, damage=99)

    assert result.damage_applied == 1
    assert upper.hp == 0
    assert lower.hp == 3
    assert result.next_layer_id == "lower"


# {
#   "責務": {
#     "test_empty_or_non_collidable_cell_returns_ignored_result": "空または衝突可能レイヤーのないセルで、ダメージが無視された結果が返ることを確認する。"
#   },
#   "処理": [
#     "衝突不可のレイヤーだけを持つセルを作る。",
#     "ダメージを適用する。",
#     "対象レイヤーが選ばれず、衝突可能なレイヤーがないと結果が示すことを確認する。"
#   ],
#   "引数": {},
#   "戻り値": []
# }
def test_empty_or_non_collidable_cell_returns_ignored_result() -> None:
    cell = _cell(BlockLayer(id="background", collidable=False))

    result = LayerDamageProcessing().apply(cell)

    assert result.target_layer_id is None
    assert result.damage_applied == 0
    assert result.ignored_reason == "no_collidable_layer"
    assert result.cell_empty is False


# {
#   "責務": {
#     "test_damage_must_be_positive_integer": "ダメージが正の整数でなければならないことを確認する。"
#   },
#   "処理": [
#     "パラメーターで指定した各不正ダメージ値について、対象セルを作る。",
#     "0、負数、小数、真偽値のダメージを適用するとValueErrorが発生することを確認する。"
#   ],
#   "引数": {
#     "damage": "対象レイヤーに与える正のhpダメージ量。"
#   },
#   "戻り値": []
# }
@pytest.mark.parametrize("damage", [0, -1, 1.5, True])
def test_damage_must_be_positive_integer(damage: object) -> None:
    cell = _cell(BlockLayer(id="target"))

    with pytest.raises(ValueError):
        LayerDamageProcessing().apply(cell, damage)  # type: ignore[arg-type]
