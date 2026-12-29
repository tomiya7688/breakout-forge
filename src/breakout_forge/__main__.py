"""Breakout Forge executable entry point."""

from __future__ import annotations

import argparse
import json
from pathlib import Path

from breakout_forge import __version__
from breakout_forge.app import create_application
from breakout_forge.data.commander import DataCommander
from breakout_forge.data.messenger import DataMessenger
from breakout_forge.modding.api import ModApi
from breakout_forge.data.processing.path_processing import (
    require_file,
    resolve_external_paths,
)
from breakout_forge.ui.processing.stage_selection import select_stage


# {
#   Responsibility: [_smoke_test: Check that required external distribution folders and settings exist without starting pygame.]
#   Action: [1: Check that required external distribution folders and settings exist without starting pygame.]
#   Param: [[]]
#   Return: [int]
# }
def _smoke_test() -> int:
    """Validate the frozen/source external-data layout without opening pygame."""

    paths = resolve_external_paths()
    require_file(paths.common_settings, "common settings")
    if not paths.stages_dir.is_dir():
        raise RuntimeError(f"stages directory not found: {paths.stages_dir}")
    if not paths.mods_dir.is_dir():
        raise RuntimeError(f"mods directory not found: {paths.mods_dir}")
    if not paths.assets_dir.is_dir():
        raise RuntimeError(f"assets directory not found: {paths.assets_dir}")
    if not paths.userdata_dir.is_dir():
        raise RuntimeError(f"userdata directory not found: {paths.userdata_dir}")
    return 0


# {
#   Responsibility: [_stage_argument: Convert a stage id to its conventional JSON path while preserving explicit paths.]
#   Action: [1: Convert a stage id to its conventional JSON path while preserving explicit paths.]
#   Param: [value: User-supplied stage ID or explicit stage JSON path.]
#   Return: [Path]
# }
def _stage_argument(value: str) -> Path:
    candidate = Path(value)
    if candidate.suffix.lower() == ".json" or "/" in value or "\\" in value:
        return candidate
    return Path("stages") / value / "stage.json"


# {
#   Responsibility: [_validate_stage: Load a stage and decode each referenced image without starting pygame.]
#   Action: [1: Load a stage and decode each referenced image without starting pygame.]
#   Param: [stage_path: Stage ID or explicit stage JSON path to validate.]
#   Return: [int]
# }
def _validate_stage(stage_path: Path) -> int:
    """Load a stage and all referenced images without opening pygame."""

    data = DataMessenger(DataCommander())
    paths = data.resolve_paths()
    stage_file = paths.resolve(stage_path)
    data.require_file(paths.common_settings, "common settings")
    data.require_file(stage_file, "stage definition")

    stage = data.load_stage(
        paths.common_settings,
        stage_file,
        paths.user_settings,
    )
    for layer in stage.layers:
        if layer.image_path is not None:
            data.prepare_image(layer, stage.settings.break_image)
    return 0


# {
#   Responsibility: [_release_probe: Validate release samples and write machine-readable diagnostics.]
#   Action: [1: Validate release samples and write machine-readable diagnostics.]
#   Param: [output_path: JSON file path that receives release-probe diagnostics.]
#   Return: [int]
# }
def _release_probe(output_path: Path) -> int:
    """Write machine-readable release diagnostics for a built executable."""

    paths = resolve_external_paths()
    _smoke_test()
    stages = (
        "standard_sample",
        "sample",
        "remove_background_sample",
        "layered_sample",
    )
    for stage_id in stages:
        _validate_stage(_stage_argument(stage_id))

    data = DataMessenger(DataCommander())
    loaded_mods = data.load_mods(paths.mods_dir, ModApi())

    payload = {
        "version": __version__,
        "base_dir": str(paths.base_dir),
        "smoke_test": "ok",
        "validated_stages": list(stages),
        "loaded_mods": [mod.id for mod in loaded_mods],
        "userdata_exists": paths.userdata_dir.is_dir(),
    }
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
    return 0


# {
#   Responsibility: [main: Parse command-line options and route to validation, stage selection, or gameplay.]
#   Action: [1: Parse command-line options and route to validation, stage selection, or gameplay.]
#   Param: [argv: Optional command-line tokens; when omitted, argparse reads the process arguments.]
#   Return: [int]
# }
def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="BreakoutForge")
    parser.add_argument(
        "--stage",
        type=_stage_argument,
        help="Stage id (for stages/<id>/stage.json) or a stage.json path.",
    )
    parser.add_argument(
        "--validate-stage",
        type=_stage_argument,
        help="Load and validate one stage without opening pygame.",
    )
    parser.add_argument(
        "--smoke-test",
        action="store_true",
        help="Validate the external distribution layout without opening pygame.",
    )
    parser.add_argument(
        "--version",
        action="version",
        version=f"%(prog)s {__version__}",
    )
    parser.add_argument(
        "--release-probe",
        type=Path,
        help="Write machine-readable release diagnostics without opening pygame.",
    )
    args = parser.parse_args(argv)

    if args.smoke_test:
        return _smoke_test()
    if args.release_probe is not None:
        return _release_probe(args.release_probe)
    if args.validate_stage is not None:
        return _validate_stage(args.validate_stage)
    if args.stage is not None:
        return create_application(stage_path=args.stage).run()

    data = DataMessenger(DataCommander())
    paths = data.resolve_paths()
    while True:
        stages = data.list_stage_summaries(
            paths.stages_dir,
            paths.common_settings,
            paths.user_settings,
        )
        selected_stage_id = select_stage(stages)
        if selected_stage_id is None:
            return 0
        stage_path = paths.stage_json(selected_stage_id)
        if create_application(stage_path=stage_path).run() != 1:
            return 0


if __name__ == "__main__":
    raise SystemExit(main())
