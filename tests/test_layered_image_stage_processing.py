from pathlib import Path

import pytest

from breakout_forge.contracts.image_asset import PreparedImageAsset
from breakout_forge.contracts.settings import (
    AppearanceSettings,
    BreakImageSettings,
    DisplaySettings,
    GameplaySettings,
    GridSettings,
    PlayfieldSettings,
    ResolvedStageSettings,
    SizeSettings,
    StandardStageSettings,
    VectorSettings,
)
from breakout_forge.contracts.stage import ResolvedStageDefinition, StageLayerDefinition
from breakout_forge.process.processing.image_stage_processing import ImageStageProcessing
from breakout_forge.process.processing.layer_damage_processing import LayerDamageProcessing


# {
#   "責務": {
#     "_settings": "画像レイヤーを使うテスト用の有効な実行設定を作成する。"
#   },
#   "処理": [
#     "画像グリッドを2列にし、テスト用プレイフィールドの設定を作る。",
#     "設定値を返す。"
#   ],
#   "引数": {},
#   "戻り値": []
# }
def _settings() -> ResolvedStageSettings:
    return ResolvedStageSettings(
        display=DisplaySettings(width=800, height=600, fps=60, title="Test"),
        gameplay=GameplaySettings(
            ball_speed=360.0,
            ball_size=14,
            ball_initial_direction=VectorSettings(x=1.0, y=-1.0),
            paddle_speed=500.0,
            paddle_size=SizeSettings(width=100, height=18),
            paddle_bottom_margin=30,
            ball_paddle_gap=4,
        ),
        stage_size=GridSettings(columns=10, rows=10),
        standard_stage=StandardStageSettings(
            left_margin=20,
            right_margin=20,
            top_margin=30,
            block_area_height=100,
            gap_x=0,
            gap_y=0,
            block_hp=1,
            score_per_layer=100,
        ),
        appearance=AppearanceSettings(
            background_rgb=(0, 0, 0),
            block_rgb=(1, 1, 1),
            paddle_rgb=(2, 2, 2),
            ball_rgb=(3, 3, 3),
            text_rgb=(4, 4, 4),
            overlay_font_size=36,
            score_font_size=28,
        ),
        break_image=BreakImageSettings(
            split=GridSettings(columns=2, rows=1),
            load_mode="keep_background",
            background_tolerance=16,
        ),
        playfield=PlayfieldSettings(width=400, height=300, fit="contain"),
    )


# {
#   "責務": {
#     "_layer": "識別子と耐久値を指定できる、衝突可能で破壊可能な画像レイヤーを作成する。"
#   },
#   "処理": [
#     "レイヤーIDから画像パスを決める。",
#     "指定された耐久値と既定の表示設定でレイヤーを作成する。"
#   ],
#   "引数": {
#     "layer_id": "一意なレイヤーIDで、対応する画像ファイル名の基部としても使う。",
#     "hp": "レイヤーの初期耐久値。"
#   },
#   "戻り値": [
#     "StageLayerDefinition"
#   ]
# }
def _layer(layer_id: str, hp: int = 1) -> StageLayerDefinition:
    return StageLayerDefinition(
        id=layer_id,
        image_path=Path(f"{layer_id}.png"),
        hp=hp,
        collidable=True,
        destructible=True,
        visible=True,
    )


# {
#   "責務": {
#     "test_layers_are_stacked_bottom_to_top_and_top_is_visible": "レイヤーが下から上へ積まれ、最上段が表示されることを確認する。"
#   },
#   "処理": [
#     "8×4と16×8の対応する画像アセットで下段と上段のレイヤーを作る。",
#     "下段、上段の順にレイヤーを並べて画像ステージ処理を構築する。",
#     "セル内の積層順が保たれ、表示スナップショットと描画スナップショットに最上段が含まれることを検証する。"
#   ],
#   "引数": {},
#   "戻り値": []
# }
def test_layers_are_stacked_bottom_to_top_and_top_is_visible() -> None:
    settings = _settings()
    bottom = _layer("bottom")
    top = _layer("top", hp=2)
    stage = ResolvedStageDefinition(
        id="layered",
        name="Layered",
        directory=Path("."),
        settings=settings,
        layers=(bottom, top),
    )
    bottom_asset = PreparedImageAsset(
        id="bottom",
        width=8,
        height=4,
        rgba=bytes(8 * 4 * 4),
        active_tiles=frozenset({(0, 0), (1, 0)}),
    )
    top_asset = PreparedImageAsset(
        id="top",
        width=16,
        height=8,
        rgba=bytes(16 * 8 * 4),
        active_tiles=frozenset({(0, 0), (1, 0)}),
    )

    runtime = ImageStageProcessing(
        stage,
        (bottom, top),
        (bottom_asset, top_asset),
        settings.playfield,
        settings.standard_stage,
    )

    cell = runtime.board.cell_at(0, 0)
    assert [layer.asset_id for layer in cell.layers] == ["bottom", "top"]
    assert cell.top_visible_layer().asset_id == "top"
    assert runtime.block_snapshots()[0].asset_id == "top"


# {
#   "責務": {
#     "test_hp_top_layer_reveals_lower_layer_only_after_destroyed": "耐久値のある最上段レイヤーが破壊された後にだけ下段レイヤーが現れることを確認する。"
#   },
#   "処理": [
#     "縦横比が一致する画像アセットを使い、下段レイヤーと耐久値2の上段レイヤーを作る。",
#     "1回ダメージを与え、上段レイヤーが表示されたままであることを検証する。",
#     "さらにダメージを与え、セルと描画スナップショットに下段レイヤーが現れることを検証する。"
#   ],
#   "引数": {},
#   "戻り値": []
# }
def test_hp_top_layer_reveals_lower_layer_only_after_destroyed() -> None:
    settings = _settings()
    bottom = _layer("bottom")
    top = _layer("top", hp=2)
    stage = ResolvedStageDefinition(
        id="layered",
        name="Layered",
        directory=Path("."),
        settings=settings,
        layers=(bottom, top),
    )
    assets = (
        PreparedImageAsset(
            id="bottom",
            width=8,
            height=4,
            rgba=bytes(8 * 4 * 4),
            active_tiles=frozenset({(0, 0), (1, 0)}),
        ),
        PreparedImageAsset(
            id="top",
            width=16,
            height=8,
            rgba=bytes(16 * 8 * 4),
            active_tiles=frozenset({(0, 0), (1, 0)}),
        ),
    )
    runtime = ImageStageProcessing(
        stage,
        (bottom, top),
        assets,
        settings.playfield,
        settings.standard_stage,
    )
    cell = runtime.board.cell_at(0, 0)
    damage = LayerDamageProcessing()

    first = damage.apply(cell)
    assert not first.layer_destroyed
    assert cell.top_visible_layer().asset_id == "top"

    second = damage.apply(cell)
    assert second.layer_destroyed
    assert cell.top_visible_layer().asset_id == "bottom"
    snapshot = next(item for item in runtime.block_snapshots() if item.column == 0)
    assert snapshot.asset_id == "bottom"


# {
#   "責務": {
#     "test_empty_top_tile_exposes_lower_from_start": "上段タイルが空の場合、開始時から下段が見えることを確認する。"
#   },
#   "処理": [
#     "両列で有効な下段アセットと、2列目だけで有効な上段アセットを作る。",
#     "画像レイヤーを使うステージ処理を構築する。",
#     "1列目では下段が、2列目では上段が表示されることを検証する。"
#   ],
#   "引数": {},
#   "戻り値": []
# }
def test_empty_top_tile_exposes_lower_from_start() -> None:
    settings = _settings()
    bottom = _layer("bottom")
    top = _layer("top")
    stage = ResolvedStageDefinition(
        id="layered",
        name="Layered",
        directory=Path("."),
        settings=settings,
        layers=(bottom, top),
    )
    runtime = ImageStageProcessing(
        stage,
        (bottom, top),
        (
            PreparedImageAsset(
                id="bottom",
                width=8,
                height=4,
                rgba=bytes(8 * 4 * 4),
                active_tiles=frozenset({(0, 0), (1, 0)}),
            ),
            PreparedImageAsset(
                id="top",
                width=16,
                height=8,
                rgba=bytes(16 * 8 * 4),
                active_tiles=frozenset({(1, 0)}),
            ),
        ),
        settings.playfield,
        settings.standard_stage,
    )

    assert runtime.board.cell_at(0, 0).top_visible_layer().asset_id == "bottom"
    assert runtime.board.cell_at(1, 0).top_visible_layer().asset_id == "top"


# {
#   "責務": {
#     "test_different_resolution_same_aspect_ratio_is_allowed": "解像度が異なっても縦横比が同じなら許可されることを確認する。"
#   },
#   "処理": [
#     "縦横比が2:1で共通する8×4と20×10の下段・上段アセットを作る。",
#     "画像レイヤーを使うステージ処理を構築する。",
#     "各アセットの元画像矩形の幅が、それぞれ4と10であることを検証する。"
#   ],
#   "引数": {},
#   "戻り値": []
# }
def test_different_resolution_same_aspect_ratio_is_allowed() -> None:
    settings = _settings()
    bottom = _layer("bottom")
    top = _layer("top")
    stage = ResolvedStageDefinition(
        id="layered",
        name="Layered",
        directory=Path("."),
        settings=settings,
        layers=(bottom, top),
    )

    runtime = ImageStageProcessing(
        stage,
        (bottom, top),
        (
            PreparedImageAsset(
                id="bottom",
                width=8,
                height=4,
                rgba=bytes(8 * 4 * 4),
                active_tiles=frozenset({(0, 0), (1, 0)}),
            ),
            PreparedImageAsset(
                id="top",
                width=20,
                height=10,
                rgba=bytes(20 * 10 * 4),
                active_tiles=frozenset({(0, 0), (1, 0)}),
            ),
        ),
        settings.playfield,
        settings.standard_stage,
    )

    bottom_source = runtime.board.cell_at(0, 0).layers[0].source_rect
    top_source = runtime.board.cell_at(0, 0).layers[1].source_rect
    assert bottom_source.width == 4
    assert top_source.width == 10


# {
#   "責務": {
#     "test_different_aspect_ratio_is_rejected": "縦横比が異なる画像アセットが拒否されることを確認する。"
#   },
#   "処理": [
#     "縦横比が異なる8×4と8×8のアセットを作る。",
#     "画像レイヤーを使うステージ処理の構築を試みる。",
#     "縦横比に関するメッセージを含むValueErrorが発生することを検証する。"
#   ],
#   "引数": {},
#   "戻り値": []
# }
def test_different_aspect_ratio_is_rejected() -> None:
    settings = _settings()
    bottom = _layer("bottom")
    top = _layer("top")
    stage = ResolvedStageDefinition(
        id="layered",
        name="Layered",
        directory=Path("."),
        settings=settings,
        layers=(bottom, top),
    )

    with pytest.raises(ValueError, match="aspect ratio"):
        ImageStageProcessing(
            stage,
            (bottom, top),
            (
                PreparedImageAsset(
                    id="bottom",
                    width=8,
                    height=4,
                    rgba=bytes(8 * 4 * 4),
                    active_tiles=frozenset({(0, 0), (1, 0)}),
                ),
                PreparedImageAsset(
                    id="top",
                    width=8,
                    height=8,
                    rgba=bytes(8 * 8 * 4),
                    active_tiles=frozenset({(0, 0), (1, 0)}),
                ),
            ),
            settings.playfield,
            settings.standard_stage,
        )


# {
#   "責務": {
#     "test_reset_restores_all_layers_and_hp": "リセットですべてのレイヤーと耐久値が復元されることを確認する。"
#   },
#   "処理": [
#     "下段と耐久値2の上段レイヤーを作り、実行時処理を構築する。",
#     "上段に2回ダメージを与え、下段が表示されることを検証する。",
#     "実行時処理をリセットし、両レイヤー、上段の表示、上段の耐久値が復元されることを検証する。"
#   ],
#   "引数": {},
#   "戻り値": []
# }
def test_reset_restores_all_layers_and_hp() -> None:
    settings = _settings()
    bottom = _layer("bottom")
    top = _layer("top", hp=2)
    stage = ResolvedStageDefinition(
        id="layered",
        name="Layered",
        directory=Path("."),
        settings=settings,
        layers=(bottom, top),
    )
    runtime = ImageStageProcessing(
        stage,
        (bottom, top),
        (
            PreparedImageAsset(
                id="bottom",
                width=8,
                height=4,
                rgba=bytes(8 * 4 * 4),
                active_tiles=frozenset({(0, 0), (1, 0)}),
            ),
            PreparedImageAsset(
                id="top",
                width=16,
                height=8,
                rgba=bytes(16 * 8 * 4),
                active_tiles=frozenset({(0, 0), (1, 0)}),
            ),
        ),
        settings.playfield,
        settings.standard_stage,
    )
    damage = LayerDamageProcessing()
    cell = runtime.board.cell_at(0, 0)
    damage.apply(cell)
    damage.apply(cell)
    assert cell.top_visible_layer().asset_id == "bottom"

    runtime.reset()
    restored = runtime.board.cell_at(0, 0)
    assert [layer.asset_id for layer in restored.layers] == ["bottom", "top"]
    assert restored.top_visible_layer().asset_id == "top"
    assert restored.top_visible_layer().hp == 2
