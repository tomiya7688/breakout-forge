from pathlib import Path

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
#     "_stage": "画像ステージ処理のテスト用に、小さな解決済み画像ステージを組み立てる。"
#   },
#   "処理": [
#     "有効な実行時設定と画像レイヤーを1つ作る。",
#     "解決済みステージ定義を返す。"
#   ],
#   "引数": {},
#   "戻り値": ["ResolvedStageDefinition"]
# }
def _stage() -> ResolvedStageDefinition:
    settings = ResolvedStageSettings(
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
        stage_size=GridSettings(columns=9, rows=7),
        standard_stage=StandardStageSettings(
            left_margin=20,
            right_margin=20,
            top_margin=30,
            block_area_height=80,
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
    layer = StageLayerDefinition(
        id="main",
        image_path=Path("main.png"),
        hp=1,
        collidable=True,
        destructible=True,
        visible=True,
    )
    return ResolvedStageDefinition(
        id="image",
        name="Image",
        directory=Path("."),
        settings=settings,
        layers=(layer,),
    )


# {
#   "責務": {
#     "test_image_split_is_independent_from_stage_size": "画像の分割数がステージのグリッドサイズに依存しないことを確認する。"
#   },
#   "処理": [
#     "ステージと異なるグリッドサイズで、有効なタイルが2つある画像アセットを作る。",
#     "そのステージと画像アセットを使って画像ステージ処理を組み立てる。",
#     "ボードが画像の分割数に従い、各タイルが期待する元画像上の矩形を持つことを確認する。"
#   ],
#   "引数": {},
#   "戻り値": []
# }
def test_image_split_is_independent_from_stage_size() -> None:
    stage = _stage()
    layer = stage.layers[0]
    asset = PreparedImageAsset(
        id="main",
        width=8,
        height=4,
        rgba=bytes(8 * 4 * 4),
        active_tiles=frozenset({(0, 0), (1, 0)}),
    )

    runtime = ImageStageProcessing(
        stage,
        (layer,),
        (asset,),
        stage.settings.playfield,
        stage.settings.standard_stage,
    )

    assert stage.settings.stage_size == GridSettings(columns=9, rows=7)
    assert runtime.board.columns == 2
    assert runtime.board.rows == 1

    left = runtime.board.cell_at(0, 0)
    right = runtime.board.cell_at(1, 0)
    assert left.top_layer().source_rect.x == 0
    assert left.top_layer().source_rect.width == 4
    assert right.top_layer().source_rect.x == 4
    assert right.top_layer().source_rect.width == 4


# {
#   "責務": {
#     "test_contain_preserves_source_aspect_ratio": "画像全体が収まるcontain方式で、元画像の縦横比が保たれることを確認する。"
#   },
#   "処理": [
#     "元画像の縦横比が2:1で、2列に分割された画像アセットを作る。",
#     "画像全体が収まるcontain方式で画像ステージ処理を組み立てる。",
#     "両タイルの矩形が元画像の比率を保ち、期待する位置に配置されることを確認する。"
#   ],
#   "引数": {},
#   "戻り値": []
# }
def test_contain_preserves_source_aspect_ratio() -> None:
    stage = _stage()
    layer = stage.layers[0]
    asset = PreparedImageAsset(
        id="main",
        width=8,
        height=4,
        rgba=bytes(8 * 4 * 4),
        active_tiles=frozenset({(0, 0), (1, 0)}),
    )

    runtime = ImageStageProcessing(
        stage,
        (layer,),
        (asset,),
        stage.settings.playfield,
        stage.settings.standard_stage,
    )

    left = runtime.board.cell_at(0, 0).rect
    right = runtime.board.cell_at(1, 0).rect
    assert left.x == 120.0
    assert left.y == 30.0
    assert left.width == 80.0
    assert left.height == 80.0
    assert right.x == 200.0
    assert right.width == 80.0


# {
#   "責務": {
#     "test_destroyed_image_tile_disappears_from_render_snapshot": "破壊された画像タイルが描画スナップショットから消えることを確認する。"
#   },
#   "処理": [
#     "有効な画像タイルが2つある画像ステージ処理を作る。",
#     "描画スナップショットに両タイルが含まれることを確認する。",
#     "最初のタイルにダメージを与え、残ったタイルだけがスナップショットに含まれることを確認する。"
#   ],
#   "引数": {},
#   "戻り値": []
# }
def test_destroyed_image_tile_disappears_from_render_snapshot() -> None:
    stage = _stage()
    layer = stage.layers[0]
    asset = PreparedImageAsset(
        id="main",
        width=8,
        height=4,
        rgba=bytes(8 * 4 * 4),
        active_tiles=frozenset({(0, 0), (1, 0)}),
    )
    runtime = ImageStageProcessing(
        stage,
        (layer,),
        (asset,),
        stage.settings.playfield,
        stage.settings.standard_stage,
    )

    assert len(runtime.block_snapshots()) == 2
    LayerDamageProcessing().apply(runtime.board.cell_at(0, 0))

    snapshots = runtime.block_snapshots()
    assert len(snapshots) == 1
    assert snapshots[0].column == 1
    assert snapshots[0].asset_id == "main"
    assert snapshots[0].source_rect.x == 4


# {
#   "責務": {
#     "test_background_removed_empty_tiles_create_empty_board_cells": "背景除去で空になったタイルに対応するボードセルが空になることを確認する。"
#   },
#   "処理": [
#     "2つ目のタイルだけが有効な画像アセットを作る。",
#     "その画像アセットを使って画像ステージ処理を組み立てる。",
#     "1つ目のボードセルは空で、2つ目は占有され、描画スナップショットにタイルが1つ含まれることを確認する。"
#   ],
#   "引数": {},
#   "戻り値": []
# }
def test_background_removed_empty_tiles_create_empty_board_cells() -> None:
    stage = _stage()
    layer = stage.layers[0]
    asset = PreparedImageAsset(
        id="main",
        width=8,
        height=4,
        rgba=bytes(8 * 4 * 4),
        active_tiles=frozenset({(1, 0)}),
    )

    runtime = ImageStageProcessing(
        stage,
        (layer,),
        (asset,),
        stage.settings.playfield,
        stage.settings.standard_stage,
    )

    assert runtime.board.cell_at(0, 0).empty
    assert not runtime.board.cell_at(1, 0).empty
    assert len(runtime.block_snapshots()) == 1
