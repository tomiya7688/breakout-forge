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
#   "責務": {
#     "_layer": "画像準備テスト用に、表示可能で1回の攻撃で壊れるレイヤーを作る。"
#   },
#   "処理": [
#     "指定された画像パスを使う。",
#     "標準の衝突・表示フラグを持つStageLayerDefinitionを返す。"
#   ],
#   "引数": {
#     "path": "_layerがレイヤーに設定する画像ファイルのパス。"
#   },
#   "戻り値": ["StageLayerDefinition"]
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
#   "責務": {
#     "test_supported_image_formats_are_decoded": "PNG、JPEG、WEBP形式の元画像を画像アセットとしてデコードする。"
#   },
#   "処理": [
#     "パラメーターで指定した形式を使い、8×4のRGB画像をエンコードする。",
#     "分割数を2×1、読み込みモードをkeep_backgroundにして画像アセットを準備する。",
#     "画像アセットの寸法、有効なタイル、RGBAバッファーのサイズを確認する。"
#   ],
#   "引数": {
#     "tmp_path": "一時ファイルを置くための、pytestが提供する一時ディレクトリ。",
#     "suffix": "エンコードした画像に使う拡張子。",
#     "format_name": "画像のエンコードに使うPillowの形式名。"
#   },
#   "戻り値": []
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
#   "責務": {
#     "test_remove_background_makes_background_only_tiles_inactive": "背景除去が有効な場合、背景だけのタイルを有効タイルに含めない。"
#   },
#   "処理": [
#     "2つ目のタイル内だけに赤い被写体がある白い画像を作る。",
#     "読み込みモードをremove_backgroundにして画像アセットを準備する。",
#     "被写体があるタイルだけが有効であることを確認する。"
#   ],
#   "引数": {
#     "tmp_path": "一時ファイルを置くための、pytestが提供する一時ディレクトリ。"
#   },
#   "戻り値": []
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
#   "責務": {
#     "test_keep_background_keeps_background_tiles_active": "背景除去が無効な場合、背景だけのタイルを有効なままにする。"
#   },
#   "処理": [
#     "8×4の白い画像を作る。",
#     "分割数を2×1、読み込みモードをkeep_backgroundにして画像アセットを準備する。",
#     "両方のタイルが有効であることを確認する。"
#   ],
#   "引数": {
#     "tmp_path": "一時ファイルを置くための、pytestが提供する一時ディレクトリ。"
#   },
#   "戻り値": []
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
#   "責務": {
#     "test_split_cannot_exceed_source_pixel_dimensions": "分割列数または行数が、元画像のピクセル幅または高さを超える場合、その分割を拒否する。"
#   },
#   "処理": [
#     "2×2ピクセルの元画像を作る。",
#     "分割数を3×2に指定する。",
#     "画像準備処理がsplitに言及するImageAssetErrorを送出することを確認する。"
#   ],
#   "引数": {
#     "tmp_path": "一時ファイルを置くための、pytestが提供する一時ディレクトリ。"
#   },
#   "戻り値": []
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
