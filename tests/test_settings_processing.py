from pathlib import Path

import pytest

from breakout_forge.data.processing.settings_processing import (
    SettingsError,
    resolve_common_settings,
    resolve_stage_settings,
)


# {
#   "責務": {
#     "_write": "設定ファイル用パスにUTF-8の設定テキストを書き込む。"
#   },
#   "処理": [
#     "指定された設定テキストを書き込む。",
#     "設定ファイルのパスを返す。"
#   ],
#   "引数": {
#     "path": "設定ファイルの書き込み先。",
#     "text": "設定ファイルに書き込むJSONテキスト。"
#   },
#   "戻り値": [
#     "Path"
#   ]
# }
def _write(path: Path, text: str) -> Path:
    path.write_text(text, encoding="utf-8")
    return path


COMMON = """{
  "format_version": 1,
  "display": {"width": 800, "height": 600, "fps": 60, "title": "Breakout Forge"},
  "gameplay": {
    "ball_speed": 360.0,
    "ball_size": 14,
    "ball_initial_direction": {"x": 0.70710678, "y": -0.70710678},
    "paddle_speed": 520.0,
    "paddle_size": {"width": 120, "height": 18},
    "paddle_bottom_margin": 36,
    "ball_paddle_gap": 4
  },
  "stage_size": {"columns": 20, "rows": 15},
  "standard_stage": {
    "left_margin": 40,
    "right_margin": 40,
    "top_margin": 60,
    "block_area_height": 240,
    "gap_x": 2,
    "gap_y": 2,
    "block_hp": 1,
    "score_per_layer": 100
  },
  "break_image": {
    "split": {"columns": 20, "rows": 15},
    "load_mode": "keep_background"
  },
  "playfield": {"width": 800, "height": 600, "fit": "contain"},
  "appearance": {
    "background_rgb": [16, 18, 24],
    "block_rgb": [110, 170, 230],
    "paddle_rgb": [230, 230, 230],
    "ball_rgb": [230, 230, 230],
    "text_rgb": [230, 230, 230],
    "overlay_font_size": 36,
    "score_font_size": 28
  }
}"""


# {
#   "責務": {
#     "test_stage_overrides_only_selected_common_values": "共通設定の未指定値を引き継ぎながら、ステージ設定で指定項目だけを上書きする。"
#   },
#   "処理": [
#     "共通設定を書き、表示幅1280、ボール速度420、ボールサイズ16、パドル幅160、列数24、レイヤーごとの得点250、ブロック色、画像分割行数18、画像読み込みモード、プレイフィールド幅1000を指定したステージ設定を書く。",
#     "共通設定とステージ設定を解決する。",
#     "上書き値に加え、表示高さ600、パドル速度520、パドル高さ18、列数を上書きしても行数15、画像分割列数20、プレイフィールド高さ600、containのfitが引き継がれることを確認する。"
#   ],
#   "引数": {
#     "tmp_path": "このテストの一時データ用にpytestが提供する一時ディレクトリ。"
#   },
#   "戻り値": []
# }
def test_stage_overrides_only_selected_common_values(tmp_path: Path) -> None:
    common = _write(tmp_path / "common.json", COMMON)
    stage = _write(
        tmp_path / "stage.json",
        """{
          "format_version": 1,
          "id": "test",
          "name": "Test",
          "settings": {
            "display": {"width": 1280},
            "gameplay": {
              "ball_speed": 420.0,
              "ball_size": 16,
              "paddle_size": {"width": 160}
            },
            "stage_size": {"columns": 24},
            "standard_stage": {"score_per_layer": 250},
            "appearance": {"block_rgb": [1, 2, 3]},
            "break_image": {
              "split": {"rows": 18},
              "load_mode": "remove_background"
            },
            "playfield": {"width": 1000}
          }
        }""",
    )

    resolved = resolve_stage_settings(common, stage)

    assert resolved.display.width == 1280
    assert resolved.display.height == 600
    assert resolved.gameplay.ball_speed == 420.0
    assert resolved.gameplay.ball_size == 16
    assert resolved.gameplay.paddle_speed == 520.0
    assert resolved.gameplay.paddle_size.width == 160
    assert resolved.gameplay.paddle_size.height == 18
    assert resolved.gameplay.paddle_bottom_margin == 36
    assert resolved.gameplay.ball_paddle_gap == 4
    assert resolved.stage_size.columns == 24
    assert resolved.stage_size.rows == 15
    assert resolved.standard_stage.score_per_layer == 250
    assert resolved.standard_stage.block_hp == 1
    assert resolved.appearance.block_rgb == (1, 2, 3)
    assert resolved.break_image.split.columns == 20
    assert resolved.break_image.split.rows == 18
    assert resolved.break_image.load_mode == "remove_background"
    assert resolved.playfield.width == 1000
    assert resolved.playfield.height == 600
    assert resolved.playfield.fit == "contain"


# {
#   "責務": {
#     "test_common_settings_are_resolved_without_stage": "ステージを指定せずに共通設定を読み込み、表示・ゲーム進行・ボード・外観・画像・プレイフィールドの代表値を確認する。"
#   },
#   "処理": [
#     "共通設定ファイルを書き込み、ステージファイルを指定せずに設定を解決する。",
#     "表示サイズが800×600で60fps、ボールサイズが14で方向のxが正・yが負、グリッドが20×15、ブロック領域の高さが240、オーバーレイ文字サイズが36で中央比率が0.68、画像分割行数が15、プレイフィールド幅が800であることを確認する。"
#   ],
#   "引数": {
#     "tmp_path": "このテストの一時データ用にpytestが提供する一時ディレクトリ。"
#   },
#   "戻り値": []
# }
def test_common_settings_are_resolved_without_stage(tmp_path: Path) -> None:
    resolved = resolve_common_settings(_write(tmp_path / "common.json", COMMON))

    assert resolved.display.width == 800
    assert resolved.display.height == 600
    assert resolved.display.fps == 60
    assert resolved.display.title == "Breakout Forge"
    assert resolved.gameplay.ball_size == 14
    assert resolved.gameplay.ball_initial_direction.x > 0
    assert resolved.gameplay.ball_initial_direction.y < 0
    assert resolved.stage_size.columns == 20
    assert resolved.standard_stage.block_area_height == 240
    assert resolved.appearance.overlay_font_size == 36
    assert resolved.appearance.overlay_center_y_ratio == 0.68
    assert resolved.break_image.split.rows == 15
    assert resolved.playfield.width == 800


# {
#   "責務": {
#     "test_stage_without_settings_uses_common_values": "settingsオブジェクトがないステージを解決し、共通設定のゲーム進行・グリッド・画像読み込み値が使われることを確認する。"
#   },
#   "処理": [
#     "共通設定と、上書き項目のないステージを作成する。",
#     "ステージ設定を解決する。",
#     "ボール速度360、ボールサイズ14、グリッド列数20、画像モードkeep_backgroundが引き継がれることを確認する。"
#   ],
#   "引数": {
#     "tmp_path": "このテストの一時データ用にpytestが提供する一時ディレクトリ。"
#   },
#   "戻り値": []
# }
def test_stage_without_settings_uses_common_values(tmp_path: Path) -> None:
    common = _write(tmp_path / "common.json", COMMON)
    stage = _write(
        tmp_path / "stage.json",
        '{"format_version": 1, "id": "test", "name": "Test"}',
    )

    resolved = resolve_stage_settings(common, stage)

    assert resolved.gameplay.ball_speed == 360.0
    assert resolved.gameplay.ball_size == 14
    assert resolved.stage_size.columns == 20
    assert resolved.break_image.load_mode == "keep_background"


# {
#   "責務": {
#     "test_invalid_tunable_value_is_rejected": "共通設定のボール速度が0の場合、設定解決がSettingsErrorを送出することを確認する。"
#   },
#   "処理": [
#     "共通設定のball_speed 360.0を0に置き換え、上書き項目のないステージを書く。",
#     "共通設定とステージ設定の解決時にSettingsErrorが発生することを確認する。このテストではエラーメッセージを検証しない。"
#   ],
#   "引数": {
#     "tmp_path": "このテストの一時データ用にpytestが提供する一時ディレクトリ。"
#   },
#   "戻り値": []
# }
def test_invalid_tunable_value_is_rejected(tmp_path: Path) -> None:
    common = _write(
        tmp_path / "common.json",
        COMMON.replace('"ball_speed": 360.0', '"ball_speed": 0'),
    )
    stage = _write(
        tmp_path / "stage.json",
        '{"format_version": 1, "id": "test", "name": "Test"}',
    )

    with pytest.raises(SettingsError):
        resolve_stage_settings(common, stage)


# {
#   "責務": {
#     "test_zero_initial_ball_direction_is_rejected": "ボールの初期方向がゼロの場合、共通設定の解決がSettingsErrorを送出することを確認する。"
#   },
#   "処理": [
#     "共通設定の初期方向(0.70710678, -0.70710678)を(0, 0)に置き換える。",
#     "共通設定の解決時にSettingsErrorが発生することを確認する。このテストではエラーメッセージを検証しない。"
#   ],
#   "引数": {
#     "tmp_path": "このテストの一時データ用にpytestが提供する一時ディレクトリ。"
#   },
#   "戻り値": []
# }
def test_zero_initial_ball_direction_is_rejected(tmp_path: Path) -> None:
    common = _write(
        tmp_path / "common.json",
        COMMON.replace(
            '"ball_initial_direction": {"x": 0.70710678, "y": -0.70710678}',
            '"ball_initial_direction": {"x": 0, "y": 0}',
        ),
    )

    with pytest.raises(SettingsError):
        resolve_common_settings(common)


# {
#   "責務": {
#     "test_overlay_center_y_ratio_outside_screen_is_rejected": "画面の正規化範囲を超えるオーバーレイ中央比率を拒否し、不正な設定項目を示す。"
#   },
#   "処理": [
#     "共通設定のoverlay_center_y_ratioを1.2にする。",
#     "共通設定を解決する。",
#     "overlay_center_y_ratioを示すSettingsErrorが発生することを確認する。"
#   ],
#   "引数": {
#     "tmp_path": "このテストの一時データ用にpytestが提供する一時ディレクトリ。"
#   },
#   "戻り値": []
# }
def test_overlay_center_y_ratio_outside_screen_is_rejected(tmp_path: Path) -> None:
    common = _write(
        tmp_path / "common.json",
        COMMON.replace(
            '"score_font_size": 28',
            '"score_font_size": 28, "overlay_center_y_ratio": 1.2',
        ),
    )

    with pytest.raises(SettingsError, match="overlay_center_y_ratio"):
        resolve_common_settings(common)
