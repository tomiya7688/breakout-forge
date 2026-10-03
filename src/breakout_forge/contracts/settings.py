"""Cross-layer contracts for resolved external settings."""

from __future__ import annotations

from dataclasses import dataclass, field


@dataclass(frozen=True, slots=True)
class SizeSettings:
    width: int
    height: int


@dataclass(frozen=True, slots=True)
class GridSettings:
    columns: int
    rows: int


@dataclass(frozen=True, slots=True)
class VectorSettings:
    x: float
    y: float


@dataclass(frozen=True, slots=True)
class DisplaySettings:
    width: int
    height: int
    fps: int
    title: str


@dataclass(frozen=True, slots=True)
class GameplaySettings:
    ball_speed: float
    ball_size: int
    ball_initial_direction: VectorSettings
    paddle_speed: float
    paddle_size: SizeSettings
    paddle_bottom_margin: int
    ball_paddle_gap: int = 4


@dataclass(frozen=True, slots=True)
class StandardStageSettings:
    left_margin: int
    right_margin: int
    top_margin: int
    block_area_height: int
    gap_x: int
    gap_y: int
    block_hp: int
    score_per_layer: int


@dataclass(frozen=True, slots=True)
class AppearanceSettings:
    background_rgb: tuple[int, int, int]
    block_rgb: tuple[int, int, int]
    paddle_rgb: tuple[int, int, int]
    ball_rgb: tuple[int, int, int]
    text_rgb: tuple[int, int, int]
    overlay_font_size: int
    score_font_size: int
    overlay_center_y_ratio: float = 0.68
    hud_margin: int = 12
    hud_padding: int = 10
    hud_font_size: int = 22
    hud_show_state: bool = True
    hud_show_help: bool = True
    hud_start_help_text: str = "SPACE / ENTER : Start"
    hud_move_help_text: str = "A / D or ← / → : Move"
    hud_placement: str = "top"
    result_panel_width: int = 520
    result_panel_height: int = 250
    result_panel_opacity: int = 232
    result_clear_title: str = "STAGE CLEAR"
    result_game_over_title: str = "GAME OVER"
    result_retry_text: str = "R : Retry"
    result_stage_select_text: str = "ESC / B : Stage Select"


@dataclass(frozen=True, slots=True)
class BreakImageSettings:
    split: GridSettings
    load_mode: str
    background_tolerance: int


@dataclass(frozen=True, slots=True)
class PlayfieldSettings:
    width: int
    height: int
    fit: str


@dataclass(frozen=True, slots=True)
class ImpactFeedbackSettings:
    enabled: bool = True
    hit_duration: float = 0.14
    break_duration: float = 0.28
    intensity: float = 0.72
    show_hp: bool = True
    show_layer_reveal: bool = True
    show_cell_destroyed: bool = True


@dataclass(frozen=True, slots=True)
class ResolvedStageSettings:
    display: DisplaySettings
    gameplay: GameplaySettings
    stage_size: GridSettings
    standard_stage: StandardStageSettings
    appearance: AppearanceSettings
    break_image: BreakImageSettings
    playfield: PlayfieldSettings
    impact_feedback: ImpactFeedbackSettings = field(default_factory=ImpactFeedbackSettings)
