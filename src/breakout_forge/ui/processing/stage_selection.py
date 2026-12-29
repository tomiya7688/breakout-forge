"""Pygame title and stage-selection screen shown when no stage is specified."""

from __future__ import annotations

import pygame

from breakout_forge.contracts.stage_summary import StageSummary


# {
#   Responsibility: [_font: Create the font used to render stage-selection text.]
#   Action: [1: Create the font used to render stage-selection text.]
#   Param: [size: Font size in pixels.]
#   Return: [pygame.font.Font]
# }
def _font(size: int) -> pygame.font.Font:
    return pygame.font.SysFont("meiryo", size)


# {
#   Responsibility: [_fit_text: Shorten rendered text until it fits its maximum pixel width.]
#   Action: [1: Shorten rendered text until it fits its maximum pixel width.]
#   Param: [font: Pygame font used to measure rendered text. value: Text to display. width: Maximum rendered width in pixels.]
#   Return: [str]
# }
def _fit_text(font: pygame.font.Font, value: str, width: int) -> str:
    if font.size(value)[0] <= width:
        return value
    clipped = value
    while clipped and font.size(f"{clipped}…")[0] > width:
        clipped = clipped[:-1]
    return f"{clipped}…" if clipped else "…"


# {
#   Responsibility: [select_stage: Show the title and stage-selection screen and return the chosen stage id.]
#   Action: [1: Show the title and stage-selection screen and return the chosen stage id.]
#   Param: [stages: Valid stage summaries displayed as selectable rows.]
#   Return: [str | None]
# }
def select_stage(stages: tuple[StageSummary, ...]) -> str | None:
    """Return the selected stage id, or None when the user quits the title screen."""

    pygame.init()
    screen = pygame.display.set_mode((960, 700))
    pygame.display.set_caption("Breakout Forge")
    clock = pygame.time.Clock()
    title_font = _font(52)
    heading_font = _font(32)
    font = _font(27)
    small_font = _font(22)
    selected = 0
    result: str | None = None
    running = True

    list_rect = pygame.Rect(46, 160, 540, 430)
    start_rect = pygame.Rect(650, 516, 250, 58)
    quit_rect = pygame.Rect(650, 590, 250, 48)
    row_height = 58
    visible_rows = 7

    while running:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    running = False
                elif event.key in (pygame.K_UP, pygame.K_w) and stages:
                    selected = (selected - 1) % len(stages)
                elif event.key in (pygame.K_DOWN, pygame.K_s) and stages:
                    selected = (selected + 1) % len(stages)
                elif event.key in (pygame.K_RETURN, pygame.K_SPACE) and stages:
                    result = stages[selected].id
                    running = False
                elif event.key == pygame.K_q:
                    running = False
            elif event.type == pygame.MOUSEWHEEL and stages:
                selected = max(0, min(len(stages) - 1, selected - event.y))
            elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                if quit_rect.collidepoint(event.pos):
                    running = False
                elif start_rect.collidepoint(event.pos) and stages:
                    result = stages[selected].id
                    running = False
                elif list_rect.collidepoint(event.pos) and stages:
                    row = (event.pos[1] - list_rect.y) // row_height
                    offset = min(max(0, len(stages) - visible_rows), max(0, selected - visible_rows + 1))
                    index = offset + row
                    if index < len(stages):
                        selected = index

        screen.fill((18, 22, 32))
        screen.blit(title_font.render("BREAKOUT FORGE", True, (245, 247, 250)), (46, 36))
        screen.blit(heading_font.render("プレイするステージを選択", True, (195, 210, 230)), (48, 105))
        screen.blit(small_font.render("↑↓ / W S で選択   Enter で開始   Esc / Q で終了", True, (150, 165, 185)), (48, 137))
        pygame.draw.rect(screen, (27, 33, 46), list_rect, border_radius=10)

        if not stages:
            screen.blit(font.render("利用可能なステージがありません", True, (240, 190, 120)), (70, 190))
        else:
            offset = min(max(0, len(stages) - visible_rows), max(0, selected - visible_rows + 1))
            for index in range(offset, min(len(stages), offset + visible_rows)):
                stage = stages[index]
                rect = pygame.Rect(list_rect.x + 10, list_rect.y + 10 + (index - offset) * row_height, list_rect.width - 20, 48)
                active = index == selected
                pygame.draw.rect(screen, (54, 81, 120) if active else (37, 44, 58), rect, border_radius=8)
                order = f"{stage.stage_number}." if stage.stage_number else "—"
                screen.blit(font.render(order, True, (255, 220, 130)), (rect.x + 12, rect.y + 11))
                name = _fit_text(font, stage.name, rect.width - 85)
                screen.blit(font.render(name, True, (245, 247, 250)), (rect.x + 68, rect.y + 11))

            chosen = stages[selected]
            kind_names = {"standard": "標準ブロック", "image": "画像ステージ", "layered": "画像レイヤーステージ"}
            pygame.draw.rect(screen, (27, 33, 46), pygame.Rect(620, 160, 294, 330), border_radius=10)
            screen.blit(heading_font.render("ステージ情報", True, (245, 247, 250)), (646, 184))
            detail_name = _fit_text(font, chosen.name, 245)
            screen.blit(font.render(detail_name, True, (255, 220, 130)), (646, 238))
            details = [
                f"種類: {kind_names.get(chosen.kind, chosen.kind)}",
                f"分割: {chosen.columns} × {chosen.rows}",
            ]
            if chosen.image_layer_count:
                details.append(f"画像レイヤー: {chosen.image_layer_count}")
            for index, line in enumerate(details):
                screen.blit(small_font.render(line, True, (185, 198, 216)), (646, 286 + index * 34))

        pygame.draw.rect(screen, (70, 130, 190) if stages else (65, 70, 80), start_rect, border_radius=10)
        screen.blit(heading_font.render("スタート", True, (255, 255, 255)), (start_rect.x + 82, start_rect.y + 13))
        pygame.draw.rect(screen, (49, 55, 68), quit_rect, border_radius=9)
        screen.blit(font.render("終了", True, (210, 218, 230)), (quit_rect.x + 105, quit_rect.y + 11))
        pygame.display.flip()
        clock.tick(30)
    pygame.quit()
    return result
