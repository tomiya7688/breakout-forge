"""Resolved external-data paths shared by the composition root."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path


# {
#   Responsibility: [
#     ExternalPaths: Group resolved paths for the application's editable data.
#   ]
#   Fields: [
#     base_dir: Root directory for external application data.
#     config_dir: Directory containing shared configuration.
#     assets_dir: Directory containing shared media assets.
#     stages_dir: Directory containing stage definitions and images.
#     mods_dir: Directory containing user-provided MODs.
#     userdata_dir: Directory containing per-user settings and state.
#     common_settings: Path to shared default settings.
#     user_settings: Path to optional user overrides.
#   ]
# }
@dataclass(frozen=True, slots=True)
class ExternalPaths:
    base_dir: Path
    config_dir: Path
    assets_dir: Path
    stages_dir: Path
    mods_dir: Path
    userdata_dir: Path
    common_settings: Path
    user_settings: Path

    # {
    #   Responsibility: [
    #     ExternalPaths.resolve: Resolve a path absolutely or relative to base_dir.
    #   ]
    #   Action: [
    #     1: Return absolute input paths as resolved paths.
    #     2: Resolve relative input paths against the external data root.
    #   ]
    #   Param: [
    #     self: ExternalPaths instance providing the base directory.
    #     path: Absolute path or path relative to the external data root.
    #   ]
    #   Return: [
    #     path: Resolved absolute filesystem path.
    #   ]
    # }

    def resolve(self, path: Path) -> Path:
        return path.resolve() if path.is_absolute() else (self.base_dir / path).resolve()

    # {
    #   Responsibility: [
    #     ExternalPaths.stage_json: Locate the JSON definition for a stage identifier.
    #   ]
    #   Action: [
    #     1: Join the stage root, identifier directory, and stage.json filename.
    #   ]
    #   Param: [
    #     self: ExternalPaths instance providing the stage directory.
    #     stage_id: Identifier naming a directory beneath the stage root.
    #   ]
    #   Return: [
    #     path: Path to the stage definition file.
    #   ]
    # }

    def stage_json(self, stage_id: str) -> Path:
        return self.stages_dir / stage_id / "stage.json"
