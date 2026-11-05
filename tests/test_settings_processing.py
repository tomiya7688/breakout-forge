from pathlib import Path

import pytest

from breakout_forge.data.processing.settings_processing import (
    SettingsError,
    resolve_common_settings,
    resolve_stage_settings,
)


# {
#   "Responsibility": {
#     "_write": "Write UTF-8 settings text to a fixture path."
#   },
#   "Action": [
#     "write the supplied settings text.",
#     "return the settings file path."
#   ],
#   "Param": {
#     "path": "Destination path for the settings fixture.",
#     "text": "JSON text written to the settings fixture."
#   },
#   "Returns": [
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
#   "Responsibility": {
#     "test_stage_overrides_only_selected_common_values": "Apply a partial stage settings object over common settings while retaining omitted values."
#   },
#   "Action": [
#     "Write common settings and a stage overriding display width to 1280, ball speed to 420, ball size to 16, paddle width to 160, columns to 24, score per layer to 250, block color, image split rows to 18, image load mode, and playfield width to 1000.",
#     "Resolve the common and stage settings.",
#     "Assert overridden values plus inherited display height 600, paddle speed 520, paddle height 18, columns-independent rows 15, image split columns 20, playfield height 600, and contain fit."
#   ],
#   "Param": {
#     "tmp_path": "Pytest-provided isolated directory for this test's temporary files."
#   },
#   "Returns": []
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
#   "Responsibility": {
#     "test_common_settings_are_resolved_without_stage": "Load common settings alone and verify representative display, gameplay, board, appearance, image, and playfield values."
#   },
#   "Action": [
#     "Write the common settings file and resolve it without a stage file.",
#     "Assert display is 800 by 600 at 60 fps; ball size is 14 with positive x and negative y direction; grid is 20 by 15; block area height is 240; overlay font is 36 at center ratio 0.68; image split rows are 15; and playfield width is 800."
#   ],
#   "Param": {
#     "tmp_path": "Pytest-provided isolated directory for this test's temporary files."
#   },
#   "Returns": []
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
#   "Responsibility": {
#     "test_stage_without_settings_uses_common_values": "Resolve a stage with no settings object and confirm common gameplay, grid, and image-loading values remain active."
#   },
#   "Action": [
#     "Write common settings and a stage without overrides.",
#     "Resolve the stage.",
#     "Assert inherited ball speed 360, ball size 14, grid columns 20, and image mode keep_background."
#   ],
#   "Param": {
#     "tmp_path": "Pytest-provided isolated directory for this test's temporary files."
#   },
#   "Returns": []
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
#   "Responsibility": {
#     "test_invalid_tunable_value_is_rejected": "Verify zero common ball speed causes settings resolution to raise SettingsError."
#   },
#   "Action": [
#     "Replace common ball_speed 360.0 with 0 and write a stage without overrides.",
#     "Assert resolving common and stage settings raises SettingsError; this test does not assert the error message."
#   ],
#   "Param": {
#     "tmp_path": "Pytest-provided isolated directory for this test's temporary files."
#   },
#   "Returns": []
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
#   "Responsibility": {
#     "test_zero_initial_ball_direction_is_rejected": "Verify a zero initial ball direction causes common settings resolution to raise SettingsError."
#   },
#   "Action": [
#     "Replace the common initial direction (0.70710678, -0.70710678) with (0, 0).",
#     "Assert resolving common settings raises SettingsError; this test does not assert the error message."
#   ],
#   "Param": {
#     "tmp_path": "Pytest-provided isolated directory for this test's temporary files."
#   },
#   "Returns": []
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
#   "Responsibility": {
#     "test_overlay_center_y_ratio_outside_screen_is_rejected": "Reject an overlay center ratio above the normalized screen range and identify the invalid setting."
#   },
#   "Action": [
#     "Set overlay_center_y_ratio to 1.2 in common settings.",
#     "resolve common settings.",
#     "require a SettingsError naming overlay_center_y_ratio."
#   ],
#   "Param": {
#     "tmp_path": "Pytest-provided isolated directory for this test's temporary files."
#   },
#   "Returns": []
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
