"""Load, merge, validate, and convert external gameplay settings."""

from __future__ import annotations

from copy import deepcopy
import json
from pathlib import Path
from typing import Any

from breakout_forge.contracts.settings import (
    AppearanceSettings,
    BreakImageSettings,
    DisplaySettings,
    GameplaySettings,
    GridSettings,
    ImpactFeedbackSettings,
    PlayfieldSettings,
    ResolvedStageSettings,
    SizeSettings,
    StandardStageSettings,
    VectorSettings,
)


# {
#   Responsibility: [SettingsError: Raised when external settings cannot be resolved safely]
#   Fields: []
# }
class SettingsError(ValueError):
    """Raised when external settings cannot be resolved safely."""


# {
#   Responsibility: [_read_json: Read a settings JSON object from UTF-8 disk content]
#   Action: [1: read and parse the file; 2: require an object root; 3: raise SettingsError for I/O, JSON, or root-type failures]
#   Param: [path: Settings JSON file to read.]
#   Return: [dict[str, Any]]
# }
def _read_json(path: Path) -> dict[str, Any]:
    try:
        raw = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise SettingsError(f"failed to read settings: {path}") from exc
    if not isinstance(raw, dict):
        raise SettingsError(f"settings root must be an object: {path}")
    return raw


# {
#   Responsibility: [_recursive_merge: Apply nested override values to a copy of the base settings]
#   Action: [1: deep-copy the base mapping; 2: recursively merge keys whose values are both objects; 3: deep-copy replacement values]
#   Param: [base: Base settings mapping. override: Settings values that take precedence.]
#   Return: [dict[str, Any]]
# }
def _recursive_merge(base: dict[str, Any], override: dict[str, Any]) -> dict[str, Any]:
    merged = deepcopy(base)
    for key, value in override.items():
        if isinstance(value, dict) and isinstance(merged.get(key), dict):
            merged[key] = _recursive_merge(merged[key], value)
        else:
            merged[key] = deepcopy(value)
    return merged


# {
#   Responsibility: [_positive_number: Validate and convert a strictly positive numeric setting]
#   Action: [1: reject booleans, non-numbers, and values not greater than zero; 2: return the value as a float]
#   Param: [value: Candidate numeric value. name: Setting path used in validation errors.]
#   Return: [float]
# }
def _positive_number(value: Any, name: str) -> float:
    if isinstance(value, bool) or not isinstance(value, (int, float)) or value <= 0:
        raise SettingsError(f"{name} must be a positive number")
    return float(value)


# {
#   Responsibility: [_number: Validate and convert a numeric setting]
#   Action: [1: reject booleans and non-numbers; 2: return the value as a float]
#   Param: [value: Candidate numeric value. name: Setting path used in validation errors.]
#   Return: [float]
# }
def _number(value: Any, name: str) -> float:
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise SettingsError(f"{name} must be a number")
    return float(value)


# {
#   Responsibility: [_non_negative_number: Validate a numeric setting that may be zero but not negative]
#   Action: [1: convert and validate the value with _number; 2: reject values below zero; 3: return the validated float]
#   Param: [value: Candidate numeric value. name: Setting path used in validation errors.]
#   Return: [float]
# }
def _non_negative_number(value: Any, name: str) -> float:
    result = _number(value, name)
    if result < 0:
        raise SettingsError(f"{name} must be non-negative")
    return result


# {
#   Responsibility: [_positive_int: Validate an integer setting greater than zero]
#   Action: [1: reject booleans, non-integers, and values below one; 2: return the validated integer]
#   Param: [value: Candidate integer value. name: Setting path used in validation errors.]
#   Return: [int]
# }
def _positive_int(value: Any, name: str) -> int:
    if isinstance(value, bool) or not isinstance(value, int) or value <= 0:
        raise SettingsError(f"{name} must be a positive integer")
    return value


# {
#   Responsibility: [_non_negative_int: Validate an integer setting that may be zero but not negative]
#   Action: [1: reject booleans, non-integers, and negative values; 2: return the validated integer]
#   Param: [value: Candidate integer value. name: Setting path used in validation errors.]
#   Return: [int]
# }
def _bounce_angle(value: Any) -> float:
    """パドル反射の最大角度（度、0以上85以下）を検証する。0は角度変化なしの単純反射。"""

    if isinstance(value, bool) or not isinstance(value, (int, float)) or not 0 <= value <= 85:
        raise SettingsError("gameplay.paddle_max_bounce_angle must be between 0 and 85")
    return float(value)


def _non_negative_int(value: Any, name: str) -> int:
    if isinstance(value, bool) or not isinstance(value, int) or value < 0:
        raise SettingsError(f"{name} must be a non-negative integer")
    return value


# {
#   Responsibility: [_boolean: Require a boolean value for a settings field]
#   Action: [1: reject values that are not booleans; 2: return the supplied boolean]
#   Param: [value: Candidate field value. name: Setting path used in validation errors.]
#   Return: [bool]
# }
def _boolean(value: Any, name: str) -> bool:
    if not isinstance(value, bool):
        raise SettingsError(f"{name} must be boolean")
    return value


# {
#   Responsibility: [_non_empty_string: Require a non-blank string for a settings field]
#   Action: [1: reject non-strings and strings containing only whitespace; 2: return the original string]
#   Param: [value: Candidate field value. name: Setting path used in validation errors.]
#   Return: [str]
# }
def _non_empty_string(value: Any, name: str) -> str:
    if not isinstance(value, str) or not value.strip():
        raise SettingsError(f"{name} must be a non-empty string")
    return value


# {
#   Responsibility: [_byte_int: Validate an integer channel or opacity value from 0 through 255]
#   Action: [1: reject booleans, non-integers, and values outside the byte range; 2: return the validated integer]
#   Param: [value: Candidate integer value. name: Setting path used in validation errors.]
#   Return: [int]
# }
def _byte_int(value: Any, name: str) -> int:
    if isinstance(value, bool) or not isinstance(value, int) or not 0 <= value <= 255:
        raise SettingsError(f"{name} must be an integer from 0 to 255")
    return value


# {
#   Responsibility: [_rgb: Validate a three-channel RGB array with byte-valued channels]
#   Action: [1: require a list of exactly three integers; 2: reject booleans or channels outside 0..255; 3: return the channels as an RGB tuple]
#   Param: [value: Candidate RGB array. name: Setting path used in validation errors.]
#   Return: [tuple[int, int, int]]
# }
def _rgb(value: Any, name: str) -> tuple[int, int, int]:
    if (
        not isinstance(value, list)
        or len(value) != 3
        or any(
            isinstance(item, bool) or not isinstance(item, int) or item < 0 or item > 255
            for item in value
        )
    ):
        raise SettingsError(f"{name} must be an RGB array with values 0..255")
    return value[0], value[1], value[2]


# {
#   Responsibility: [_require_mapping: Get a required nested settings object]
#   Action: [1: read the named child from the parent; 2: require that child to be a dictionary; 3: return the child mapping]
#   Param: [parent: Settings object containing the child. key: Required child key.]
#   Return: [dict[str, Any]]
# }
def _require_mapping(parent: dict[str, Any], key: str) -> dict[str, Any]:
    value = parent.get(key)
    if not isinstance(value, dict):
        raise SettingsError(f"{key} must be an object")
    return value


# {
#   Responsibility: [_validate_format_version: Require settings JSON to use the supported format version]
#   Action: [1: read format_version; 2: raise SettingsError unless its value is 1]
#   Param: [raw: Parsed settings object. source_name: Description of the settings source for errors.]
#   Return: [None]
# }
def _validate_format_version(raw: dict[str, Any], source_name: str) -> None:
    if raw.get("format_version") != 1:
        raise SettingsError(f"unsupported format_version in {source_name}")


# {
#   Responsibility: [_convert_resolved_settings: Validate merged settings and construct typed runtime settings values]
#   Action: [1: require nested settings objects; 2: validate display, gameplay, appearance, stage, image, playfield, and feedback values; 3: build ResolvedStageSettings]
#   Param: [merged: Settings mapping after applying source-specific overrides.]
#   Return: [ResolvedStageSettings]
# }
def _convert_resolved_settings(merged: dict[str, Any]) -> ResolvedStageSettings:
    display = _require_mapping(merged, "display")
    gameplay = _require_mapping(merged, "gameplay")
    paddle_size = _require_mapping(gameplay, "paddle_size")
    ball_direction = _require_mapping(gameplay, "ball_initial_direction")
    stage_size = _require_mapping(merged, "stage_size")
    standard_stage = _require_mapping(merged, "standard_stage")
    appearance = _require_mapping(merged, "appearance")
    impact_feedback_value = merged.get("feedback", {})
    if not isinstance(impact_feedback_value, dict):
        raise SettingsError("feedback must be an object")
    impact_feedback = impact_feedback_value
    hud_value = appearance.get("hud", {})
    if not isinstance(hud_value, dict):
        raise SettingsError("appearance.hud must be an object")
    hud = hud_value
    break_image = _require_mapping(merged, "break_image")
    break_image_split = _require_mapping(break_image, "split")
    playfield = _require_mapping(merged, "playfield")

    title = display.get("title")
    if not isinstance(title, str) or not title.strip():
        raise SettingsError("display.title must be a non-empty string")

    fit = playfield.get("fit")
    if fit not in {"contain", "cover", "stretch"}:
        raise SettingsError("playfield.fit must be contain, cover, or stretch")

    load_mode = break_image.get("load_mode")
    if load_mode not in {"keep_background", "remove_background"}:
        raise SettingsError("break_image.load_mode must be keep_background or remove_background")

    direction_x = _number(ball_direction.get("x"), "gameplay.ball_initial_direction.x")
    direction_y = _number(ball_direction.get("y"), "gameplay.ball_initial_direction.y")
    overlay_center_y_ratio = _number(
        appearance.get("overlay_center_y_ratio", 0.68),
        "appearance.overlay_center_y_ratio",
    )
    if not 0.0 <= overlay_center_y_ratio <= 1.0:
        raise SettingsError("appearance.overlay_center_y_ratio must be between 0 and 1")
    if direction_x == 0 and direction_y == 0:
        raise SettingsError("gameplay.ball_initial_direction must not be zero")
    feedback_intensity = _number(impact_feedback.get("intensity", 0.72), "feedback.intensity")
    if not 0.0 <= feedback_intensity <= 1.0:
        raise SettingsError("feedback.intensity must be between 0 and 1")
    hud_placement = hud.get("placement", "top")
    if not isinstance(hud_placement, str) or hud_placement not in {"top", "bottom"}:
        raise SettingsError("appearance.hud.placement must be top or bottom")

    return ResolvedStageSettings(
        display=DisplaySettings(
            width=_positive_int(display.get("width"), "display.width"),
            height=_positive_int(display.get("height"), "display.height"),
            fps=_positive_int(display.get("fps"), "display.fps"),
            title=title,
        ),
        gameplay=GameplaySettings(
            ball_speed=_positive_number(gameplay.get("ball_speed"), "gameplay.ball_speed"),
            ball_size=_positive_int(gameplay.get("ball_size"), "gameplay.ball_size"),
            ball_initial_direction=VectorSettings(x=direction_x, y=direction_y),
            paddle_speed=_positive_number(gameplay.get("paddle_speed"), "gameplay.paddle_speed"),
            paddle_size=SizeSettings(
                width=_positive_int(paddle_size.get("width"), "gameplay.paddle_size.width"),
                height=_positive_int(paddle_size.get("height"), "gameplay.paddle_size.height"),
            ),
            paddle_bottom_margin=_positive_int(
                gameplay.get("paddle_bottom_margin"), "gameplay.paddle_bottom_margin"
            ),
            ball_paddle_gap=_non_negative_int(
                gameplay.get("ball_paddle_gap"), "gameplay.ball_paddle_gap"
            ),
            paddle_max_bounce_angle=_bounce_angle(gameplay.get("paddle_max_bounce_angle", 60.0)),
            ball_speed_increment=_non_negative_number(
                gameplay.get("ball_speed_increment", 0.0), "gameplay.ball_speed_increment"
            ),
            ball_max_speed=(
                None
                if gameplay.get("ball_max_speed") is None
                else _positive_number(gameplay.get("ball_max_speed"), "gameplay.ball_max_speed")
            ),
        ),
        stage_size=GridSettings(
            columns=_positive_int(stage_size.get("columns"), "stage_size.columns"),
            rows=_positive_int(stage_size.get("rows"), "stage_size.rows"),
        ),
        standard_stage=StandardStageSettings(
            left_margin=_non_negative_int(
                standard_stage.get("left_margin"), "standard_stage.left_margin"
            ),
            right_margin=_non_negative_int(
                standard_stage.get("right_margin"), "standard_stage.right_margin"
            ),
            top_margin=_non_negative_int(
                standard_stage.get("top_margin"), "standard_stage.top_margin"
            ),
            block_area_height=_positive_int(
                standard_stage.get("block_area_height"), "standard_stage.block_area_height"
            ),
            gap_x=_non_negative_int(standard_stage.get("gap_x"), "standard_stage.gap_x"),
            gap_y=_non_negative_int(standard_stage.get("gap_y"), "standard_stage.gap_y"),
            block_hp=_positive_int(standard_stage.get("block_hp"), "standard_stage.block_hp"),
            score_per_layer=_non_negative_int(
                standard_stage.get("score_per_layer"), "standard_stage.score_per_layer"
            ),
        ),
        appearance=AppearanceSettings(
            background_rgb=_rgb(appearance.get("background_rgb"), "appearance.background_rgb"),
            block_rgb=_rgb(appearance.get("block_rgb"), "appearance.block_rgb"),
            paddle_rgb=_rgb(appearance.get("paddle_rgb"), "appearance.paddle_rgb"),
            ball_rgb=_rgb(appearance.get("ball_rgb"), "appearance.ball_rgb"),
            text_rgb=_rgb(appearance.get("text_rgb"), "appearance.text_rgb"),
            overlay_font_size=_positive_int(
                appearance.get("overlay_font_size"), "appearance.overlay_font_size"
            ),
            score_font_size=_positive_int(
                appearance.get("score_font_size"), "appearance.score_font_size"
            ),
            overlay_center_y_ratio=overlay_center_y_ratio,
            hud_margin=_non_negative_int(hud.get("margin", 12), "appearance.hud.margin"),
            hud_padding=_non_negative_int(hud.get("padding", 10), "appearance.hud.padding"),
            hud_font_size=_positive_int(hud.get("font_size", 22), "appearance.hud.font_size"),
            hud_show_state=_boolean(hud.get("show_state", True), "appearance.hud.show_state"),
            hud_show_help=_boolean(hud.get("show_help", True), "appearance.hud.show_help"),
            hud_start_help_text=_non_empty_string(
                hud.get("start_help_text", "SPACE / ENTER : Start"),
                "appearance.hud.start_help_text",
            ),
            hud_move_help_text=_non_empty_string(
                hud.get("move_help_text", "A / D or ← / → : Move"), "appearance.hud.move_help_text"
            ),
            hud_placement=hud_placement,
            result_panel_width=_positive_int(
                appearance.get("result_panel_width", 520),
                "appearance.result_panel_width",
            ),
            result_panel_height=_positive_int(
                appearance.get("result_panel_height", 250),
                "appearance.result_panel_height",
            ),
            result_panel_opacity=_byte_int(
                appearance.get("result_panel_opacity", 232),
                "appearance.result_panel_opacity",
            ),
            result_clear_title=_non_empty_string(
                appearance.get("result_clear_title", "STAGE CLEAR"),
                "appearance.result_clear_title",
            ),
            result_game_over_title=_non_empty_string(
                appearance.get("result_game_over_title", "GAME OVER"),
                "appearance.result_game_over_title",
            ),
            result_retry_text=_non_empty_string(
                appearance.get("result_retry_text", "R : Retry"),
                "appearance.result_retry_text",
            ),
            result_stage_select_text=_non_empty_string(
                appearance.get("result_stage_select_text", "ESC / B : Stage Select"),
                "appearance.result_stage_select_text",
            ),
        ),
        break_image=BreakImageSettings(
            split=GridSettings(
                columns=_positive_int(
                    break_image_split.get("columns"), "break_image.split.columns"
                ),
                rows=_positive_int(break_image_split.get("rows"), "break_image.split.rows"),
            ),
            load_mode=load_mode,
            background_tolerance=_byte_int(
                break_image.get("background_tolerance", 16), "break_image.background_tolerance"
            ),
        ),
        playfield=PlayfieldSettings(
            width=_positive_int(playfield.get("width"), "playfield.width"),
            height=_positive_int(playfield.get("height"), "playfield.height"),
            fit=fit,
        ),
        impact_feedback=ImpactFeedbackSettings(
            enabled=_boolean(impact_feedback.get("enabled", True), "feedback.enabled"),
            hit_duration=_non_negative_number(
                impact_feedback.get("hit_duration", 0.14), "feedback.hit_duration"
            ),
            break_duration=_non_negative_number(
                impact_feedback.get("break_duration", 0.28), "feedback.break_duration"
            ),
            intensity=feedback_intensity,
            show_hp=_boolean(impact_feedback.get("show_hp", True), "feedback.show_hp"),
            show_layer_reveal=_boolean(
                impact_feedback.get("show_layer_reveal", True), "feedback.show_layer_reveal"
            ),
            show_cell_destroyed=_boolean(
                impact_feedback.get("show_cell_destroyed", True), "feedback.show_cell_destroyed"
            ),
        ),
    )


# {
#   Responsibility: [resolve_common_settings: Load and convert the shared application settings]
#   Action: [1: read the common settings file; 2: validate its format version; 3: convert its values to typed runtime settings]
#   Param: [common_path: Path to shared settings JSON.]
#   Return: [ResolvedStageSettings]
# }
def resolve_common_settings(common_path: Path) -> ResolvedStageSettings:
    common = _read_json(common_path)
    _validate_format_version(common, "common settings")
    return _convert_resolved_settings(common)


# {
#   Responsibility: [resolve_stage_settings: Load shared settings and override them with one stage settings object]
#   Action: [1: read common and stage JSON; 2: validate both format versions and the stage settings object; 3: merge stage values over common values; 4: convert the merged result]
#   Param: [common_path: Path to shared settings JSON. stage_path: Path to the stage JSON containing settings overrides.]
#   Return: [ResolvedStageSettings]
# }
def resolve_stage_settings(common_path: Path, stage_path: Path) -> ResolvedStageSettings:
    common = _read_json(common_path)
    stage = _read_json(stage_path)
    _validate_format_version(common, "common settings")
    _validate_format_version(stage, "stage settings")
    stage_settings = stage.get("settings", {})
    if not isinstance(stage_settings, dict):
        raise SettingsError("stage.settings must be an object")
    return _convert_resolved_settings(_recursive_merge(common, stage_settings))


# {
#   Responsibility: [resolve_user_settings: Load shared settings with optional user settings overrides]
#   Action: [1: read and validate common settings; 2: return common values when the user file is missing; 3: otherwise validate and merge user values; 4: convert the result]
#   Param: [common_path: Path to shared settings JSON. user_path: Optional path to user settings JSON.]
#   Return: [ResolvedStageSettings]
# }
def resolve_user_settings(
    common_path: Path,
    user_path: Path | None,
) -> ResolvedStageSettings:
    common = _read_json(common_path)
    _validate_format_version(common, "common settings")
    if user_path is None or not user_path.exists():
        return _convert_resolved_settings(common)

    user = _read_json(user_path)
    _validate_format_version(user, "user settings")
    user_settings = user.get("settings", {})
    if not isinstance(user_settings, dict):
        raise SettingsError("user.settings must be an object")
    return _convert_resolved_settings(_recursive_merge(common, user_settings))


# {
#   Responsibility: [resolve_runtime_settings: Resolve settings in common, user, then stage override order]
#   Action: [1: read and validate common settings; 2: merge an existing user settings file when supplied; 3: merge stage settings when supplied; 4: convert the final mapping]
#   Param: [common_path: Path to shared settings JSON. user_path: Optional path to user settings JSON. stage_path: Optional path to stage JSON.]
#   Return: [ResolvedStageSettings]
# }
def resolve_runtime_settings(
    common_path: Path,
    *,
    user_path: Path | None = None,
    stage_path: Path | None = None,
) -> ResolvedStageSettings:
    common = _read_json(common_path)
    _validate_format_version(common, "common settings")
    merged = common

    if user_path is not None and user_path.exists():
        user = _read_json(user_path)
        _validate_format_version(user, "user settings")
        user_settings = user.get("settings", {})
        if not isinstance(user_settings, dict):
            raise SettingsError("user.settings must be an object")
        merged = _recursive_merge(merged, user_settings)

    if stage_path is not None:
        stage = _read_json(stage_path)
        _validate_format_version(stage, "stage settings")
        stage_settings = stage.get("settings", {})
        if not isinstance(stage_settings, dict):
            raise SettingsError("stage.settings must be an object")
        merged = _recursive_merge(merged, stage_settings)

    return _convert_resolved_settings(merged)
