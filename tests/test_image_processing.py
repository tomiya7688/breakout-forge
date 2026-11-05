from pathlib import Path

from PIL import Image
import pytest

from breakout_forge.contracts.settings import BreakImageSettings, GridSettings
from breakout_forge.contracts.stage import StageLayerDefinition
from breakout_forge.data.processing.image_processing import (
    ImageAssetError,
    prepare_image_asset,
)


# {
#   "Responsibility": {
#     "_layer": "Create a visible, destructible one-hit layer for image preparation tests."
#   },
#   "Action": [
#     "Use the supplied image path.",
#     "Return a StageLayerDefinition with standard collision and visibility flags."
#   ],
#   "Param": {
#     "path": "Image file path assigned to the layer fixture."
#   },
#   "Returns": ["StageLayerDefinition"]
# }
def _layer(path: Path) -> StageLayerDefinition:
    return StageLayerDefinition(
        id="main",
        image_path=path,
        hp=1,
        collidable=True,
        destructible=True,
        visible=True,
    )


# {
#   "Responsibility": {
#     "test_supported_image_formats_are_decoded": "Decode PNG, JPEG, and WEBP source images into image assets."
#   },
#   "Action": [
#     "Encode an 8-by-4 RGB image using the parametrized format.",
#     "Prepare the image asset with a two-by-one split and keep_background mode.",
#     "Verify the asset dimensions, active tiles, and RGBA buffer size."
#   ],
#   "Param": {
#     "tmp_path": "Pytest-provided isolated directory for temporary files.",
#     "suffix": "File extension used for the encoded image.",
#     "format_name": "Pillow format used to encode the image."
#   },
#   "Returns": []
# }
@pytest.mark.parametrize(
    ("suffix", "format_name"),
    [(".png", "PNG"), (".jpg", "JPEG"), (".webp", "WEBP")],
)
def test_supported_image_formats_are_decoded(
    tmp_path: Path,
    suffix: str,
    format_name: str,
) -> None:
    path = tmp_path / f"source{suffix}"
    Image.new("RGB", (8, 4), (120, 80, 40)).save(path, format=format_name)

    asset = prepare_image_asset(
        _layer(path),
        BreakImageSettings(
            split=GridSettings(columns=2, rows=1),
            load_mode="keep_background",
            background_tolerance=16,
        ),
    )

    assert (asset.width, asset.height) == (8, 4)
    assert asset.active_tiles == frozenset({(0, 0), (1, 0)})
    assert len(asset.rgba) == 8 * 4 * 4


# {
#   "Responsibility": {
#     "test_remove_background_makes_background_only_tiles_inactive": "Exclude background-only tiles when background removal is enabled."
#   },
#   "Action": [
#     "Create a white image with a red subject confined to the second tile.",
#     "Prepare the image asset with remove_background mode.",
#     "Verify that only the subject tile is active."
#   ],
#   "Param": {
#     "tmp_path": "Pytest-provided isolated directory for temporary files."
#   },
#   "Returns": []
# }
def test_remove_background_makes_background_only_tiles_inactive(tmp_path: Path) -> None:
    path = tmp_path / "subject.png"
    image = Image.new("RGB", (8, 4), (255, 255, 255))
    for y in range(1, 3):
        for x in range(5, 7):
            image.putpixel((x, y), (220, 20, 20))
    image.save(path)

    asset = prepare_image_asset(
        _layer(path),
        BreakImageSettings(
            split=GridSettings(columns=2, rows=1),
            load_mode="remove_background",
            background_tolerance=8,
        ),
    )

    assert asset.active_tiles == frozenset({(1, 0)})


# {
#   "Responsibility": {
#     "test_keep_background_keeps_background_tiles_active": "Keep background-only tiles active when background removal is disabled."
#   },
#   "Action": [
#     "Create an 8-by-4 white image.",
#     "Prepare the image asset with a two-by-one split and keep_background mode.",
#     "Verify that both tiles are active."
#   ],
#   "Param": {
#     "tmp_path": "Pytest-provided isolated directory for temporary files."
#   },
#   "Returns": []
# }
def test_keep_background_keeps_background_tiles_active(tmp_path: Path) -> None:
    path = tmp_path / "subject.png"
    Image.new("RGB", (8, 4), (255, 255, 255)).save(path)

    asset = prepare_image_asset(
        _layer(path),
        BreakImageSettings(
            split=GridSettings(columns=2, rows=1),
            load_mode="keep_background",
            background_tolerance=8,
        ),
    )

    assert asset.active_tiles == frozenset({(0, 0), (1, 0)})


# {
#   "Responsibility": {
#     "test_split_cannot_exceed_source_pixel_dimensions": "Reject an image split whose grid exceeds the source pixel dimensions."
#   },
#   "Action": [
#     "Create a two-by-two source image.",
#     "Request a three-by-two split.",
#     "Verify that image preparation raises ImageAssetError mentioning the split."
#   ],
#   "Param": {
#     "tmp_path": "Pytest-provided isolated directory for temporary files."
#   },
#   "Returns": []
# }
def test_split_cannot_exceed_source_pixel_dimensions(tmp_path: Path) -> None:
    path = tmp_path / "tiny.png"
    Image.new("RGB", (2, 2), (0, 0, 0)).save(path)

    with pytest.raises(ImageAssetError, match="split"):
        prepare_image_asset(
            _layer(path),
            BreakImageSettings(
                split=GridSettings(columns=3, rows=2),
                load_mode="keep_background",
                background_tolerance=0,
            ),
        )
