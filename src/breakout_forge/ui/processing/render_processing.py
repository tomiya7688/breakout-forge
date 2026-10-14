"""pygame rendering for the current application state."""

from __future__ import annotations

import pygame

from breakout_forge.contracts.frame import FrameResult
from breakout_forge.contracts.gameplay import ImpactFeedback
from breakout_forge.contracts.game_state import GameState
from breakout_forge.contracts.image_asset import PreparedImageAsset
from breakout_forge.contracts.settings import AppearanceSettings, ImpactFeedbackSettings


# {
#   Responsibility: [RenderProcessing: Draw the playfield, blocks, HUD, feedback effects, and result panels.]
#   Fields: [_appearance: Resolved colors, fonts, and panel layout. _stage_name: Stage label shown in the HUD. _impact_feedback_settings: Impact effect configuration. _active_impacts: Timed hit and destruction effects. _assets: Prepared stage images keyed by asset id. _surfaces: Decoded pygame surfaces by asset id. _tile_cache: Scaled image tiles keyed by asset and source/destination geometry.]
# }
class RenderProcessing:
    """Render process snapshots without owning game-state transitions."""

    # {
    #   Responsibility: [__init__: Store the components and settings required by this processing unit.]
    #   Action: [1: Store the components and settings required by this processing unit.]
    #   Param: [self: Renderer storing resources and transient feedback state. appearance: Visual and HUD settings used for drawing. prepared_assets: Image assets referenced by rendered blocks. stage_name: Stage title displayed in the HUD. impact_feedback_settings: Optional collision-effect duration and intensity settings.]
    #   Return: [None]
    # }
    def __init__(
        self,
        appearance: AppearanceSettings,
        prepared_assets: tuple[PreparedImageAsset, ...] = (),
        stage_name: str = "Breakout Forge",
        impact_feedback_settings: ImpactFeedbackSettings | None = None,
    ) -> None:
        self._appearance = appearance
        self._stage_name = stage_name
        self._impact_feedback_settings = impact_feedback_settings or ImpactFeedbackSettings()
        self._active_impacts: dict[
            tuple[int, int], tuple[ImpactFeedback, float, float]
        ] = {}
        self._assets = {asset.id: asset for asset in prepared_assets}
        self._surfaces: dict[str, pygame.Surface] = {}
        self._tile_cache: dict[
            tuple[str, int, int, int, int, int, int],
            pygame.Surface,
        ] = {}

    # {
    #   Responsibility: [_surface_for: Find the prepared image surface by asset id.]
    #   Action: [1: Find the prepared image surface by asset id.]
    #   Param: [self: Renderer owning the decoded-surface cache. asset_id: ID of the prepared image asset to decode or retrieve.]
    #   Return: [pygame.Surface]
    # }
    def _surface_for(self, asset_id: str) -> pygame.Surface:
        cached = self._surfaces.get(asset_id)
        if cached is not None:
            return cached
        asset = self._assets[asset_id]
        surface = pygame.image.frombytes(
            asset.rgba,
            (asset.width, asset.height),
            "RGBA",
        ).convert_alpha()
        self._surfaces[asset_id] = surface
        return surface

    # {
    #   Responsibility: [_image_tile: Extract and scale one source-image tile for a rendered block.]
    #   Action: [1: Extract and scale one source-image tile for a rendered block.]
    #   Param: [self: Renderer that owns the decoded surfaces and tile cache. asset_id: ID of the prepared image asset. source_rect: Source-image rectangle for the tile. width: Destination tile width in pixels. height: Destination tile height in pixels.]
    #   Return: [pygame.Surface]
    # }
    def _image_tile(
        self,
        asset_id: str,
        source_rect: pygame.Rect,
        width: int,
        height: int,
    ) -> pygame.Surface:
        key = (
            asset_id,
            source_rect.x,
            source_rect.y,
            source_rect.width,
            source_rect.height,
            width,
            height,
        )
        cached = self._tile_cache.get(key)
        if cached is not None:
            return cached

        source = self._surface_for(asset_id)
        tile = source.subsurface(source_rect).copy()
        if tile.get_width() != width or tile.get_height() != height:
            tile = pygame.transform.smoothscale(tile, (width, height))
        self._tile_cache[key] = tile
        return tile

    # {
    #   Responsibility: [_scaled_rect: Scale a logical rectangle to the display surface.]
    #   Action: [1: Scale a logical rectangle to the display surface.]
    #   Param: [x: Logical rectangle left coordinate. y: Logical rectangle top coordinate. width: Logical rectangle width. height: Logical rectangle height. scale_x: Horizontal display scale. scale_y: Vertical display scale. offset_x: Horizontal letterbox offset in pixels. offset_y: Vertical letterbox offset in pixels.]
    #   Return: [pygame.Rect]
    # }
    @staticmethod
    def _scaled_rect(
        x: float,
        y: float,
        width: float,
        height: float,
        scale_x: float,
        scale_y: float,
        offset_x: float = 0.0,
        offset_y: float = 0.0,
    ) -> pygame.Rect:
        left = round(offset_x + x * scale_x)
        top = round(offset_y + y * scale_y)
        right = round(offset_x + (x + width) * scale_x)
        bottom = round(offset_y + (y + height) * scale_y)
        return pygame.Rect(
            left,
            top,
            max(1, right - left),
            max(1, bottom - top),
        )

    # {
    #   Responsibility: [_font: Create the font used to render stage-selection text.]
    #   Action: [1: Create the font used to render stage-selection text.]
    #   Param: [size: Font size in pixels.]
    #   Return: [pygame.font.Font]
    # }
    @staticmethod
    def _font(size: int) -> pygame.font.Font:
        return pygame.font.SysFont("meiryo", size)

    # {
    #   Responsibility: [_fit_text: Shorten rendered text until it fits its maximum pixel width.]
    #   Action: [1: Shorten rendered text until it fits its maximum pixel width.]
    #   Param: [font: Font used to measure the text. value: Text to fit. max_width: Maximum rendered width in pixels.]
    #   Return: [str]
    # }
    @staticmethod
    def _fit_text(font: pygame.font.Font, value: str, max_width: int) -> str:
        if max_width <= 0:
            return ""
        if font.size(value)[0] <= max_width:
            return value
        clipped = value
        while clipped and font.size(f"{clipped}…")[0] > max_width:
            clipped = clipped[:-1]
        return f"{clipped}…" if clipped else "…"

    # {
    #   Responsibility: [_hud_layout: Calculate the HUD panel and text positions for the current display.]
    #   Action: [1: Calculate the HUD panel and text positions for the current display.]
    #   Param: [self: Renderer applying state-specific overlays. screen: Pygame surface receiving the overlay. state: Current game state selecting the overlay text.]
    #   Return: [tuple[pygame.Rect, int, int, int, bool]]
    # }
    def _hud_layout(
        self,
        screen: pygame.Surface,
        state: GameState,
    ) -> tuple[pygame.Rect, int, int, int, bool]:
        height = screen.get_height()
        margin = min(self._appearance.hud_margin, max(0, height // 30))
        padding = min(self._appearance.hud_padding, max(2, height // 60))
        font_size = max(10, min(self._appearance.hud_font_size, max(10, height // 18)))
        help_font_size = max(9, min(font_size - 2, max(9, height // 28)))
        show_help = self._appearance.hud_show_help and state is GameState.READY
        row_gap = max(2, padding // 2)
        content_height = self._font(font_size).get_linesize() + 4
        if show_help:
            content_height += row_gap + self._font(help_font_size).get_linesize() * 2
        band_height = min(
            height,
            margin * 2 + padding * 2 + content_height,
        )
        y = 0 if self._appearance.hud_placement == "top" else height - band_height
        return pygame.Rect(0, y, screen.get_width(), band_height), margin, padding, help_font_size, show_help

    # {
    #   Responsibility: [_render_hud: Draw score, state, and help text on the display.]
    #   Action: [1: Draw score, state, and help text on the display.]
    #   Param: [self: Renderer drawing the result panel. screen: Pygame surface receiving the panel. result: Frame result supplying score and game state. panel: Panel rectangle in logical coordinates. margin: Space between panel content and its bounds. padding: Spacing between text elements. help_font_size: Help-text font size in pixels. show_help: Whether to render the control hint.]
    #   Return: [None]
    # }
    def _render_hud(
        self,
        screen: pygame.Surface,
        result: FrameResult,
        panel: pygame.Rect,
        margin: int,
        padding: int,
        help_font_size: int,
        show_help: bool,
    ) -> None:
        pygame.draw.rect(screen, (24, 28, 38), panel)
        width = panel.width
        font_size = max(
            10,
            min(self._appearance.hud_font_size, max(10, screen.get_height() // 18)),
        )
        font = self._font(font_size)
        score_font = self._font(min(self._appearance.score_font_size, max(12, font_size + 8)))
        state_names = {
            GameState.READY: "READY",
            GameState.PLAYING: "PLAYING",
            GameState.CLEAR: "CLEAR",
            GameState.GAME_OVER: "GAME OVER",
        }
        state_label = state_names[result.state]
        content_left = margin + padding
        content_right = width - margin - padding
        center_x = width // 2
        state_font = self._font(font_size)
        state_surface = state_font.render(state_label, True, self._appearance.text_rgb)
        state_width = state_surface.get_width() + padding * 2
        left_limit = max(0, center_x - state_width // 2 - content_left - padding)
        right_limit = max(0, content_right - (center_x + state_width // 2 + padding))

        stage_text = self._fit_text(font, self._stage_name, left_limit)
        stage_surface = font.render(stage_text, True, self._appearance.text_rgb)
        header_y = panel.y + margin + padding
        screen.blit(stage_surface, (content_left, header_y))

        if self._appearance.hud_show_state:
            pill = pygame.Rect(
                center_x - state_width // 2,
                header_y - max(2, padding // 3),
                state_width,
                state_surface.get_height() + max(4, padding // 2),
            )
            pygame.draw.rect(screen, (65, 105, 150), pill, border_radius=8)
            state_rect = state_surface.get_rect(center=pill.center)
            screen.blit(state_surface, state_rect)

        score = result.gameplay.score if result.gameplay is not None else 0
        score_label = f"SCORE  {score}"
        score_surface = score_font.render(
            self._fit_text(score_font, score_label, right_limit),
            True,
            (255, 225, 150),
        )
        screen.blit(score_surface, (content_right - score_surface.get_width(), header_y))

        if show_help:
            help_font = self._font(help_font_size)
            help_left = content_left
            help_y = header_y + font.get_linesize() + max(2, padding // 2)
            for text in (self._appearance.hud_start_help_text, self._appearance.hud_move_help_text):
                fitted = self._fit_text(help_font, text, width - 2 * (margin + padding))
                screen.blit(help_font.render(fitted, True, (185, 198, 216)), (help_left, help_y))
                help_y += help_font.get_linesize()

    # {
    #   Responsibility: [_advance_impacts: Advance transient impact and destruction feedback timers.]
    #   Action: [1: Advance transient impact and destruction feedback timers.]
    #   Param: [self: Renderer updating feedback animation state. feedback: Impact events from the current frame. delta_seconds: Elapsed frame time in seconds.]
    #   Return: [None]
    # }
    def _advance_impacts(
        self,
        feedback: tuple[ImpactFeedback, ...],
        delta_seconds: float,
    ) -> None:
        if not self._impact_feedback_settings.enabled:
            self._active_impacts.clear()
            return

        self._active_impacts = {
            key: (impact, remaining - delta_seconds, duration)
            for key, (impact, remaining, duration) in self._active_impacts.items()
            if remaining - delta_seconds > 0
        }
        for impact in feedback:
            duration = (
                self._impact_feedback_settings.break_duration
                if impact.layer_destroyed
                else self._impact_feedback_settings.hit_duration
            )
            if duration <= 0 or self._impact_feedback_settings.intensity <= 0:
                continue
            self._active_impacts[(impact.column, impact.row)] = (impact, duration, duration)

    # {
    #   Responsibility: [_render_impacts: Draw active collision and destruction feedback.]
    #   Action: [1: Draw active collision and destruction feedback.]
    #   Param: [self: Renderer drawing the playfield background. screen: Pygame surface receiving the background. scale: Scale from logical playfield coordinates to pixels. offset_x: Horizontal offset in pixels. offset_y: Vertical offset in pixels.]
    #   Return: [None]
    # }
    def _render_impacts(
        self,
        screen: pygame.Surface,
        scale: float,
        offset_x: float,
        offset_y: float,
    ) -> None:
        settings = self._impact_feedback_settings
        if not settings.enabled or settings.intensity <= 0:
            return
        for impact, remaining, duration in self._active_impacts.values():
            rect = self._scaled_rect(
                impact.rect.x,
                impact.rect.y,
                impact.rect.width,
                impact.rect.height,
                scale,
                scale,
                offset_x,
                offset_y,
            )
            progress = max(0.0, min(1.0, remaining / duration))
            if impact.next_layer_revealed:
                color = (80, 225, 255)
                label = "NEXT LAYER" if settings.show_layer_reveal else None
            elif impact.cell_destroyed:
                color = (255, 205, 95)
                label = "BREAK" if settings.show_cell_destroyed else None
            else:
                color = (255, 236, 145)
                label = (
                    f"HP {impact.hp_after}"
                    if settings.show_hp and impact.hp_after is not None
                    else None
                )

            alpha = round(145 * settings.intensity * progress)
            if rect.width > 0 and rect.height > 0:
                flash = pygame.Surface(rect.size, pygame.SRCALPHA)
                flash.fill((*color, alpha))
                screen.blit(flash, rect)
                line_width = max(1, min(4, round(3 * settings.intensity)))
                pygame.draw.rect(screen, color, rect, width=line_width, border_radius=2)

                if label:
                    font_size = max(9, min(16, rect.height // 2))
                    font = self._font(font_size)
                    fitted = self._fit_text(font, label, max(1, rect.width - 4))
                    text = font.render(fitted, True, (18, 22, 30))
                    text.set_alpha(alpha)
                    screen.blit(text, text.get_rect(center=rect.center))

    # {
    #   Responsibility: [render: Draw the current gameplay frame and update transient feedback.]
    #   Action: [1: Draw the current gameplay frame and update transient feedback.]
    #   Param: [self: Renderer drawing one frame. screen: Pygame surface receiving the frame. result: Frame state and gameplay snapshot to render. delta_seconds: Elapsed frame time used for impact feedback.]
    #   Return: [None]
    # }
    def render(
        self,
        screen: pygame.Surface,
        result: FrameResult,
        delta_seconds: float = 0.0,
    ) -> None:
        self._advance_impacts(result.impact_feedback, max(0.0, delta_seconds))
        screen.fill(self._appearance.background_rgb)
        panel, margin, padding, help_font_size, show_help = self._hud_layout(screen, result.state)
        gameplay = result.gameplay
        playfield_rect = screen.get_rect()
        if self._appearance.hud_placement == "top":
            playfield_rect.top = panel.bottom
        else:
            playfield_rect.bottom = panel.top
        playfield_rect.height = max(1, playfield_rect.height)

        if gameplay is not None:
            scale = min(
                playfield_rect.width / gameplay.playfield_width,
                playfield_rect.height / gameplay.playfield_height,
            )
            offset_x = playfield_rect.x + (playfield_rect.width - gameplay.playfield_width * scale) / 2
            offset_y = playfield_rect.y + (playfield_rect.height - gameplay.playfield_height * scale) / 2

            for block in gameplay.blocks:
                rect = block.rect
                dest = self._scaled_rect(
                    rect.x,
                    rect.y,
                    rect.width,
                    rect.height,
                    scale,
                    scale,
                    offset_x,
                    offset_y,
                )
                if (
                    block.asset_id is not None
                    and block.source_rect is not None
                    and block.asset_id in self._assets
                ):
                    source = block.source_rect
                    tile = self._image_tile(
                        block.asset_id,
                        pygame.Rect(source.x, source.y, source.width, source.height),
                        dest.width,
                        dest.height,
                    )
                    screen.blit(tile, dest)
                else:
                    pygame.draw.rect(screen, self._appearance.block_rgb, dest)

            self._render_impacts(screen, scale, offset_x, offset_y)

            paddle = gameplay.paddle
            pygame.draw.rect(
                screen,
                self._appearance.paddle_rgb,
                self._scaled_rect(
                    paddle.x, paddle.y, paddle.width, paddle.height,
                    scale, scale, offset_x, offset_y,
                ),
            )
            for ball in gameplay.balls:
                pygame.draw.ellipse(
                    screen,
                    self._appearance.ball_rgb,
                    self._scaled_rect(
                        ball.x, ball.y, ball.size, ball.size,
                        scale, scale, offset_x, offset_y,
                    ),
                )

        self._render_hud(screen, result, panel, margin, padding, help_font_size, show_help)

        if result.state in {GameState.CLEAR, GameState.GAME_OVER}:
            panel_width = min(
                playfield_rect.width - margin * 2,
                self._appearance.result_panel_width,
            )
            panel_height = min(
                playfield_rect.height - margin * 2,
                self._appearance.result_panel_height,
            )
            panel = pygame.Rect(0, 0, max(1, panel_width), max(1, panel_height))
            panel.center = (
                playfield_rect.centerx,
                playfield_rect.top + round(
                    playfield_rect.height * self._appearance.overlay_center_y_ratio
                ),
            )
            shade = pygame.Surface(panel.size, pygame.SRCALPHA)
            shade.fill((15, 20, 30, self._appearance.result_panel_opacity))
            screen.blit(shade, panel)
            accent = (125, 220, 145) if result.state is GameState.CLEAR else (245, 145, 125)
            pygame.draw.rect(screen, accent, panel, width=3, border_radius=12)

            title_size = min(self._appearance.overlay_font_size, max(18, panel.height // 5))
            title_font = self._font(title_size)
            detail_font = self._font(max(12, min(22, title_size // 2)))
            title = (
                self._appearance.result_clear_title
                if result.state is GameState.CLEAR
                else self._appearance.result_game_over_title
            )
            title_surface = title_font.render(title, True, accent)
            screen.blit(title_surface, title_surface.get_rect(center=(panel.centerx, panel.y + panel.height // 4)))
            score = result.gameplay.score if result.gameplay is not None else 0
            details = (
                self._stage_name,
                f"FINAL SCORE  {score}",
                self._appearance.result_retry_text,
                self._appearance.result_stage_select_text,
            )
            line_y = panel.y + panel.height // 2 - detail_font.get_linesize() // 2
            for index, value in enumerate(details):
                fitted = self._fit_text(detail_font, value, panel.width - 32)
                color = (255, 225, 150) if index == 1 else self._appearance.text_rgb
                text_surface = detail_font.render(fitted, True, color)
                screen.blit(text_surface, text_surface.get_rect(center=(panel.centerx, line_y)))
                line_y += detail_font.get_linesize() + 2

        pygame.display.flip()
