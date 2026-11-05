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
#   "Responsibility": {
#     "_settings": "Build valid runtime settings for layered-image tests"
#   },
#   "Action": [
#     "construct settings for a two-column image grid and test playfield.",
#     "return the settings value."
#   ],
#   "Param": {},
#   "Returns": []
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
#   "Responsibility": {
#     "_layer": "Build a collidable, destructible image layer with configurable identity and HP"
#   },
#   "Action": [
#     "derive the image path from the layer ID.",
#     "create the layer with the requested hit points and visible defaults."
#   ],
#   "Param": {
#     "layer_id": "Unique layer id and corresponding image filename stem.",
#     "hp": "Initial hit points for the layer."
#   },
#   "Returns": [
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
#   "Responsibility": {
#     "test_layers_are_stacked_bottom_to_top_and_top_is_visible": "Verify that layers are stacked bottom to top and top is visible."
#   },
#   "Action": [
#     "Create bottom and top layers with matching assets at 8x4 and 16x8.",
#     "Build image-stage processing with the layers ordered bottom then top.",
#     "Assert the cell stack preserves that order and the top layer appears in visibility and render snapshots."
#   ],
#   "Param": {},
#   "Returns": []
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
#   "Responsibility": {
#     "test_hp_top_layer_reveals_lower_layer_only_after_destroyed": "Verify that hp top layer reveals lower layer only after destroyed."
#   },
#   "Action": [
#     "Create a bottom layer and a top layer with two hit points using matching-aspect-ratio assets.",
#     "Apply damage once and assert the top layer remains visible.",
#     "Apply damage again and assert the bottom layer is revealed in the cell and render snapshot."
#   ],
#   "Param": {},
#   "Returns": []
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
#   "Responsibility": {
#     "test_empty_top_tile_exposes_lower_from_start": "Verify that empty top tile exposes lower from start."
#   },
#   "Action": [
#     "Create a bottom asset active in both columns and a top asset active only in the second column.",
#     "Build layered image-stage processing.",
#     "Assert the first column shows bottom and the second shows top."
#   ],
#   "Param": {},
#   "Returns": []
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
#   "Responsibility": {
#     "test_different_resolution_same_aspect_ratio_is_allowed": "Verify that different resolution same aspect ratio is allowed."
#   },
#   "Action": [
#     "Create bottom and top assets at 8x4 and 20x10, which share a 2:1 aspect ratio.",
#     "Build layered image-stage processing.",
#     "Assert their source rectangle widths are 4 and 10, respectively."
#   ],
#   "Param": {},
#   "Returns": []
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
#   "Responsibility": {
#     "test_different_aspect_ratio_is_rejected": "Verify that different aspect ratio is rejected."
#   },
#   "Action": [
#     "Create assets at 8x4 and 8x8 with different aspect ratios.",
#     "Attempt to build layered image-stage processing.",
#     "Assert construction raises ValueError matching aspect ratio."
#   ],
#   "Param": {},
#   "Returns": []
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
#   "Responsibility": {
#     "test_reset_restores_all_layers_and_hp": "Verify that reset restores all layers and hp."
#   },
#   "Action": [
#     "Create bottom and top layers, with two hit points on top, and build the runtime.",
#     "Damage top twice and assert bottom becomes visible.",
#     "Reset the runtime and assert both layers, top visibility, and top hit points are restored."
#   ],
#   "Param": {},
#   "Returns": []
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
