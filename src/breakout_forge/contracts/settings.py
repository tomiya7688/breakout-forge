"""Cross-layer contracts for resolved external settings."""

from __future__ import annotations

from dataclasses import dataclass, field


# {
#   Responsibility: [
#     SizeSettings: Describe an object size in integer dimensions.
#   ]
#   Fields: [
#     width: Horizontal size in pixels or logical units.
#     height: Vertical size in pixels or logical units.
#   ]
# }
@dataclass(frozen=True, slots=True)
class SizeSettings:
    width: int
    height: int


# {
#   Responsibility: [
#     GridSettings: Describe the column and row count of a logical grid.
#   ]
#   Fields: [
#     columns: Number of columns in the grid.
#     rows: Number of rows in the grid.
#   ]
# }
@dataclass(frozen=True, slots=True)
class GridSettings:
    columns: int
    rows: int


# {
#   Responsibility: [
#     VectorSettings: Describe a two-dimensional direction or position vector.
#   ]
#   Fields: [
#     x: Horizontal component.
#     y: Vertical component.
#   ]
# }
@dataclass(frozen=True, slots=True)
class VectorSettings:
    x: float
    y: float


# {
#   Responsibility: [
#     DisplaySettings: Carry resolved window dimensions, frame rate, and title.
#   ]
#   Fields: [
#     width: Window width in pixels.
#     height: Window height in pixels.
#     fps: Target frame rate.
#     title: Window caption text.
#   ]
# }
@dataclass(frozen=True, slots=True)
class DisplaySettings:
    width: int
    height: int
    fps: int
    title: str


# {
#   Responsibility: [
#     GameplaySettings: Carry resolved ball and paddle motion parameters.
#   ]
#   Fields: [
#     ball_speed: Ball movement speed in playfield units per second.
#     ball_size: Ball diameter in pixels or logical units.
#     ball_initial_direction: Direction vector assigned when launching a ball.
#     paddle_speed: Paddle horizontal speed in playfield units per second.
#     paddle_size: Paddle dimensions.
#     paddle_bottom_margin: Distance from paddle to playfield bottom.
#     ball_paddle_gap: Gap between a ready ball and its paddle.
#   ]
# }
@dataclass(frozen=True, slots=True)
class GameplaySettings:
    ball_speed: float
    ball_size: int
    ball_initial_direction: VectorSettings
    paddle_speed: float
    paddle_size: SizeSettings
    paddle_bottom_margin: int
    ball_paddle_gap: int = 4
    paddle_max_bounce_angle: float = 60.0
    ball_speed_increment: float = 0.0
    ball_max_speed: float | None = None


# {
#   Responsibility: [
#     StandardStageSettings: Carry layout, collision, and scoring values for standard blocks.
#   ]
#   Fields: [
#     left_margin: Space reserved along the left playfield edge.
#     right_margin: Space reserved along the right playfield edge.
#     top_margin: Space reserved above the block area.
#     block_area_height: Height available to lay out standard blocks.
#     gap_x: Horizontal gap between adjacent blocks.
#     gap_y: Vertical gap between adjacent blocks.
#     block_hp: Initial hit points for standard blocks.
#     score_per_layer: Points awarded when one layer is destroyed.
#   ]
# }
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


# {
#   Responsibility: [
#     AppearanceSettings: Carry colors, layout, and text choices used by the renderer.
#   ]
#   Fields: [
#     background_rgb: Background color as an RGB tuple.
#     block_rgb: Fallback color for blocks without image assets.
#     paddle_rgb: Paddle color.
#     ball_rgb: Ball color.
#     text_rgb: General UI text color.
#     overlay_font_size: Base font size for result headings.
#     score_font_size: Base font size for score text.
#     overlay_center_y_ratio: Vertical placement ratio for result panels.
#     hud_margin: Outer HUD spacing.
#     hud_padding: Spacing inside the HUD band.
#     hud_font_size: Base HUD font size.
#     hud_show_state: Whether to display the READY / PLAYING badge.
#     hud_show_help: Whether to display READY-state input help.
#     hud_start_help_text: Text describing the start input.
#     hud_move_help_text: Text describing paddle movement input.
#     hud_placement: HUD position at the top or bottom of the window.
#     result_panel_width: Maximum width of a CLEAR / GAME OVER panel.
#     result_panel_height: Maximum height of a CLEAR / GAME OVER panel.
#     result_panel_opacity: Alpha value used for the result panel background.
#     result_clear_title: Heading shown after clearing a stage.
#     result_game_over_title: Heading shown after losing all balls.
#     result_retry_text: Result-screen text describing the retry key.
#     result_stage_select_text: Result-screen text describing stage selection keys.
#   ]
# }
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


# {
#   Responsibility: [
#     BreakImageSettings: Carry image-tile partition and background-removal options.
#   ]
#   Fields: [
#     split: Number of logical columns and rows used to divide the image.
#     load_mode: Whether to retain or remove connected background pixels.
#     background_tolerance: Maximum channel difference accepted during background removal.
#   ]
# }
@dataclass(frozen=True, slots=True)
class BreakImageSettings:
    split: GridSettings
    load_mode: str
    background_tolerance: int


# {
#   Responsibility: [
#     PlayfieldSettings: Describe the logical game area and image fitting policy.
#   ]
#   Fields: [
#     width: Logical playfield width.
#     height: Logical playfield height.
#     fit: Policy for fitting image stages into their target area.
#   ]
# }
@dataclass(frozen=True, slots=True)
class PlayfieldSettings:
    width: int
    height: int
    fit: str


# {
#   Responsibility: [
#     ImpactFeedbackSettings: Configure transient rendering of block-hit outcomes.
#   ]
#   Fields: [
#     enabled: Whether impact feedback is rendered.
#     hit_duration: Display duration for a non-breaking hit, in seconds.
#     break_duration: Display duration for a layer-breaking hit, in seconds.
#     intensity: Overall visual strength from zero to one.
#     show_hp: Whether remaining HP is displayed after a hit.
#     show_layer_reveal: Whether newly exposed layers are labelled.
#     show_cell_destroyed: Whether fully cleared cells are labelled.
#   ]
# }
@dataclass(frozen=True, slots=True)
class ImpactFeedbackSettings:
    enabled: bool = True
    hit_duration: float = 0.14
    break_duration: float = 0.28
    intensity: float = 0.72
    show_hp: bool = True
    show_layer_reveal: bool = True
    show_cell_destroyed: bool = True


# {
#   Responsibility: [
#     ResolvedStageSettings: Group all effective settings used by one stage runtime.
#   ]
#   Fields: [
#     display: Window configuration.
#     gameplay: Ball and paddle motion parameters.
#     stage_size: Standard board grid dimensions.
#     standard_stage: Standard block layout and scoring parameters.
#     appearance: Renderer colors, layout, and display text.
#     break_image: Image splitting and background-removal options.
#     playfield: Logical playfield dimensions and image fit policy.
#     impact_feedback: Optional transient block-hit display settings.
#   ]
# }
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
