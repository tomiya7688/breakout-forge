"""Pygame stage selection screen shown when no stage is specified."""

from __future__ import annotations

from pathlib import Path

import pygame

from breakout_forge.data.commander import DataCommander
from breakout_forge.data.messenger import DataMessenger


def select_stage(stages_dir: Path) -> Path | None:
    """Return the selected stage definition, or None when the screen is closed."""

    data = DataMessenger(DataCommander())
    paths = data.resolve_paths()
    stages: list[tuple[int, str, Path]] = []
    for stage_file in stages_dir.glob("*/stage.json"):
        try:
            stage = data.load_stage(paths.common_settings, stage_file, paths.user_settings)
        except (OSError, ValueError):
            continue
        stages.append((stage.stage_number, stage.name, stage_file))
    stages.sort(key=lambda item: (item[0] == 0, item[0] if item[0] else 0, item[1].casefold()))

    pygame.init()
    screen = pygame.display.set_mode((900, 640))
    pygame.display.set_caption("Breakout Forge - ステージ選択")
    clock = pygame.time.Clock()
    title_font = pygame.font.Font(None, 48)
    font = pygame.font.Font(None, 30)
    small_font = pygame.font.Font(None, 22)
    selected = 0
    result: Path | None = None
    running = True
    while running:
        for event in pygame.event.get():
            if event.type == pygame.QUIT or (event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE):
                running = False
            elif event.type == pygame.KEYDOWN and stages:
                if event.key in (pygame.K_DOWN, pygame.K_s):
                    selected = (selected + 1) % len(stages)
                elif event.key in (pygame.K_UP, pygame.K_w):
                    selected = (selected - 1) % len(stages)
                elif event.key in (pygame.K_RETURN, pygame.K_SPACE):
                    result = stages[selected][2]
                    running = False
            elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                first_y = 170
                index = (event.pos[1] - first_y) // 58
                if 0 <= index < len(stages):
                    selected = index
                    result = stages[selected][2]
                    running = False

        screen.fill((18, 22, 32))
        screen.blit(title_font.render("ステージを選択", True, (245, 247, 250)), (48, 42))
        screen.blit(small_font.render("↑↓ または W/S で選択、Enter で決定、Esc で終了", True, (170, 180, 195)), (50, 105))
        if not stages:
            screen.blit(font.render("stages フォルダに有効なステージがありません", True, (240, 190, 120)), (50, 180))
        for index, (number, name, _path) in enumerate(stages):
            rect = pygame.Rect(42, 158 + index * 58, 816, 48)
            active = index == selected
            pygame.draw.rect(screen, (54, 81, 120) if active else (33, 40, 54), rect, border_radius=8)
            label = f"ステージ {number}" if number > 0 else "番号未設定"
            screen.blit(font.render(label, True, (255, 220, 130)), (58, rect.y + 10))
            screen.blit(font.render(name, True, (245, 247, 250)), (230, rect.y + 10))
        pygame.display.flip()
        clock.tick(30)
    pygame.quit()
    return result
