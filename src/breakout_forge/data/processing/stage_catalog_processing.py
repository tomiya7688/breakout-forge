"""Enumerate valid stages as UI-ready, filesystem-independent summaries."""

from __future__ import annotations

from pathlib import Path

from breakout_forge.contracts.stage_summary import StageSummary
from breakout_forge.data.processing.image_processing import ImageAssetError, prepare_image_asset
from breakout_forge.data.processing.settings_processing import SettingsError
from breakout_forge.data.processing.stage_processing import StageLoadError, load_stage_definition


# {
#   Responsibility: [load_stage_summaries: Return valid stage summaries in stage-number order; skip invalid definitions]
#   Action: [1: Return valid stage summaries in stage-number order; skip invalid definitions]
#   Param: [stages_dir: Input used by this operation. common_path: Input used by this operation. user_path: Input used by this operation.]
#   Return: [tuple[StageSummary, ...]]
# }
def load_stage_summaries(
    stages_dir: Path,
    common_path: Path,
    user_path: Path | None = None,
) -> tuple[StageSummary, ...]:
    """Return valid stage summaries in stage-number order; skip invalid definitions."""

    summaries: list[StageSummary] = []
    for stage_path in stages_dir.glob("*/stage.json"):
        try:
            stage = load_stage_definition(common_path, stage_path, user_path)
            if stage.id != stage_path.parent.name:
                continue
            image_layers = tuple(layer for layer in stage.layers if layer.image_path is not None)
            for layer in image_layers:
                prepare_image_asset(layer, stage.settings.break_image)
        except (OSError, StageLoadError, SettingsError, ImageAssetError):
            continue

        if len(image_layers) > 1:
            kind = "layered"
        elif image_layers:
            kind = "image"
        else:
            kind = "standard"
        grid = (
            stage.settings.break_image.split
            if image_layers
            else stage.settings.stage_size
        )
        summaries.append(
            StageSummary(
                id=stage.id,
                name=stage.name,
                stage_number=stage.stage_number,
                kind=kind,
                image_layer_count=len(image_layers),
                columns=grid.columns,
                rows=grid.rows,
            )
        )

    summaries.sort(
        key=lambda stage: (
            stage.stage_number == 0,
            stage.stage_number if stage.stage_number else 0,
            stage.name.casefold(),
            stage.id.casefold(),
        )
    )
    return tuple(summaries)
