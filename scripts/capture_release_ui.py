"""Capture deterministic UI screenshots for formal release review."""

from __future__ import annotations

import argparse
from dataclasses import replace
import json
import os
from pathlib import Path

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")

import pygame

from breakout_forge.contracts.frame import FrameResult
from breakout_forge.contracts.game_state import GameState
from breakout_forge.data.commander import DataCommander
from breakout_forge.data.messenger import DataMessenger
from breakout_forge.data.processing.settings_processing import resolve_runtime_settings
from breakout_forge.process.processing.image_stage_processing import ImageStageProcessing
from breakout_forge.process.processing.layer_damage_processing import LayerDamageProcessing
from breakout_forge.process.processing.paddle_ball_processing import PaddleBallProcessing
from breakout_forge.process.processing.standard_stage_processing import StandardStageProcessing
from breakout_forge.ui.processing.render_processing import RenderProcessing


# {
#   Responsibility: [_standard_runtime: Construct standard-stage settings and gameplay state for a deterministic screenshot.]
#   Action: [1: Construct standard-stage settings and gameplay state for a deterministic screenshot.]
#   Param: [root: Input root.]
#   Return: [Operation result.]
# }
def _standard_runtime(root: Path):
    settings = resolve_runtime_settings(root / "config" / "common.json")
    stage = StandardStageProcessing(
        settings.stage_size,
        settings.standard_stage,
        settings.playfield,
    )
    paddle_ball = PaddleBallProcessing(
        settings.gameplay,
        settings.playfield,
        board=stage.board,
    )
    return settings, stage, paddle_ball


# {
#   Responsibility: [_standard_gameplay: Combine paddle-ball and stage snapshots for rendering.]
#   Action: [1: Combine paddle-ball and stage snapshots for rendering.]
#   Param: [stage: Input stage. paddle_ball: Input paddle ball.]
#   Return: [Operation result.]
# }
def _standard_gameplay(stage, paddle_ball):
    return replace(
        paddle_ball.snapshot(),
        blocks=stage.block_snapshots(),
        score=stage.score,
    )


# {
#   Responsibility: [_image_snapshot: Load an image stage and produce gameplay state, assets, and optional layer reveal.]
#   Action: [1: Load an image stage and produce gameplay state, assets, and optional layer reveal.]
#   Param: [root: Input root. stage_id: Input stage id. break_top: Input break top.]
#   Return: [Operation result.]
# }
def _image_snapshot(root: Path, stage_id: str, *, break_top: bool = False):
    data = DataMessenger(DataCommander())
    stage = data.load_stage(
        root / "config" / "common.json",
        root / "stages" / stage_id / "stage.json",
    )
    layers = tuple(layer for layer in stage.layers if layer.image_path is not None)
    assets = tuple(data.prepare_image(layer, stage.settings.break_image) for layer in layers)
    runtime = ImageStageProcessing(
        stage,
        layers,
        assets,
        stage.settings.playfield,
        stage.settings.standard_stage,
    )

    if break_top:
        cell = next(
            cell for cell in runtime.board.non_empty_cells()
            if len(cell.layers) >= 2
        )
        damage = LayerDamageProcessing()
        while cell.top_visible_layer() is not None and cell.top_visible_layer().asset_id == "top":
            damage.apply(cell)

    paddle_ball = PaddleBallProcessing(
        stage.settings.gameplay,
        stage.settings.playfield,
        board=runtime.board,
    )
    gameplay = replace(
        paddle_ball.snapshot(),
        blocks=runtime.block_snapshots(),
        score=runtime.score,
    )
    return stage.settings, gameplay, assets, stage.name


# {
#   Responsibility: [_capture: Render one release state and save its screenshot metadata.]
#   Action: [1: Render one release state and save its screenshot metadata.]
#   Param: [output: Input output. name: Input name. settings: Input settings. result: Input result. assets: Input assets. stage_name: Input stage name.]
#   Return: [dict[str, object]]
# }
def _capture(
    output: Path,
    name: str,
    settings,
    result: FrameResult,
    assets=(),
    stage_name: str = "Breakout Forge",
) -> dict[str, object]:
    screen = pygame.display.set_mode((settings.display.width, settings.display.height))
    renderer = RenderProcessing(
        settings.appearance,
        prepared_assets=tuple(assets),
        stage_name=stage_name,
    )
    renderer.render(screen, result)
    path = output / f"{name}.png"
    pygame.image.save(screen, path)
    return {
        "name": name,
        "file": path.name,
        "width": settings.display.width,
        "height": settings.display.height,
        "state": result.state.value,
    }


# {
#   Responsibility: [capture_release_ui: Generate the nine deterministic screenshots and their manifest for review.]
#   Action: [1: Generate the nine deterministic screenshots and their manifest for review.]
#   Param: [project_root: Input project root. output: Input output.]
#   Return: [list[dict[str, object]]]
# }
def capture_release_ui(project_root: Path, output: Path) -> list[dict[str, object]]:
    root = project_root.resolve()
    output.mkdir(parents=True, exist_ok=True)
    screenshots: list[dict[str, object]] = []

    pygame.init()
    try:
        settings, standard_stage, paddle_ball = _standard_runtime(root)
        gameplay = _standard_gameplay(standard_stage, paddle_ball)
        screenshots.append(
            _capture(
                output,
                "01-ready",
                settings,
                FrameResult(state=GameState.READY, gameplay=gameplay),
                stage_name="Standard Sample",
            )
        )
        screenshots.append(
            _capture(
                output,
                "02-standard-start",
                settings,
                FrameResult(state=GameState.PLAYING, gameplay=gameplay),
                stage_name="Standard Sample",
            )
        )

        paddle_ball.update(0.12, 0.5)
        playing_gameplay = _standard_gameplay(standard_stage, paddle_ball)
        screenshots.append(
            _capture(
                output,
                "03-standard-playing",
                settings,
                FrameResult(state=GameState.PLAYING, gameplay=playing_gameplay),
                stage_name="Standard Sample",
            )
        )
        screenshots.append(
            _capture(
                output,
                "08-clear",
                settings,
                FrameResult(
                    state=GameState.CLEAR,
                    gameplay=replace(gameplay, blocks=()),
                ),
                stage_name="Standard Sample",
            )
        )
        screenshots.append(
            _capture(
                output,
                "09-game-over",
                settings,
                FrameResult(
                    state=GameState.GAME_OVER,
                    gameplay=replace(gameplay, balls=()),
                ),
                stage_name="Standard Sample",
            )
        )

        image_settings, image_gameplay, image_assets, image_name = _image_snapshot(root, "sample")
        screenshots.append(
            _capture(
                output,
                "04-image-stage",
                image_settings,
                FrameResult(state=GameState.PLAYING, gameplay=image_gameplay),
                image_assets,
                image_name,
            )
        )

        remove_settings, remove_gameplay, remove_assets, remove_name = _image_snapshot(
            root,
            "remove_background_sample",
        )
        screenshots.append(
            _capture(
                output,
                "05-remove-background",
                remove_settings,
                FrameResult(state=GameState.PLAYING, gameplay=remove_gameplay),
                remove_assets,
                remove_name,
            )
        )

        layered_settings, layered_gameplay, layered_assets, layered_name = _image_snapshot(
            root,
            "layered_sample",
        )
        screenshots.append(
            _capture(
                output,
                "06-layered-top",
                layered_settings,
                FrameResult(state=GameState.PLAYING, gameplay=layered_gameplay),
                layered_assets,
                layered_name,
            )
        )

        broken_settings, broken_gameplay, broken_assets, broken_name = _image_snapshot(
            root,
            "layered_sample",
            break_top=True,
        )
        screenshots.append(
            _capture(
                output,
                "07-layered-revealed",
                broken_settings,
                FrameResult(state=GameState.PLAYING, gameplay=broken_gameplay),
                broken_assets,
                broken_name,
            )
        )
    finally:
        pygame.quit()

    manifest = {
        "format_version": 1,
        "screenshots": screenshots,
    }
    (output / "manifest.json").write_text(
        json.dumps(manifest, indent=2) + "\n",
        encoding="utf-8",
    )
    return screenshots


# {
#   Responsibility: [main: Parse command-line arguments and invoke the requested build or release check.]
#   Action: [1: Parse command-line arguments and invoke the requested build or release check.]
#   Param: [[]]
#   Return: [int]
# }
def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--project-root", type=Path, default=Path.cwd())
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    capture_release_ui(args.project_root, args.output)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
