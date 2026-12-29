"""Resolve external paths for source and PyInstaller onedir execution."""

from __future__ import annotations

from pathlib import Path
import sys

from breakout_forge.contracts.paths import ExternalPaths


# {
#   Responsibility: [ExternalPathError: Raised when the external data layout cannot be prepared]
#   Fields: []
# }
class ExternalPathError(ValueError):
    """Raised when the external data layout cannot be prepared."""


# {
#   Responsibility: [resolve_base_dir: Locate the application root for source or frozen execution]
#   Action: [1: Use the executable directory when frozen; 2: otherwise resolve the repository root from the package file]
#   Param: [frozen: Optional override for frozen-mode detection. executable: Optional executable path used in frozen mode. package_file: Optional package file used in source mode.]
#   Return: [Path]
# }
def resolve_base_dir(
    *,
    frozen: bool | None = None,
    executable: Path | None = None,
    package_file: Path | None = None,
) -> Path:
    is_frozen = bool(getattr(sys, "frozen", False)) if frozen is None else frozen
    if is_frozen:
        exe = executable or Path(sys.executable)
        return exe.resolve().parent

    source_file = package_file or Path(__file__)
    # src/breakout_forge/data/processing/path_processing.py -> repository root
    return source_file.resolve().parents[4]


# {
#   Responsibility: [resolve_external_paths: Build paths to external application data and optionally create userdata]
#   Action: [1: Resolve the application root; 2: create userdata when requested; 3: return paths for config, assets, stages, mods, and settings]
#   Param: [base_dir: Optional root that overrides automatic application-root detection. create_userdata: Whether to create the userdata directory if it is missing.]
#   Return: [ExternalPaths]
# }
def resolve_external_paths(
    base_dir: Path | None = None,
    *,
    create_userdata: bool = True,
) -> ExternalPaths:
    root = (base_dir or resolve_base_dir()).resolve()
    userdata = root / "userdata"
    if create_userdata:
        try:
            userdata.mkdir(parents=True, exist_ok=True)
        except OSError as exc:
            raise ExternalPathError(f"failed to create userdata directory: {userdata}") from exc

    return ExternalPaths(
        base_dir=root,
        config_dir=root / "config",
        assets_dir=root / "assets",
        stages_dir=root / "stages",
        mods_dir=root / "mods",
        userdata_dir=userdata,
        common_settings=root / "config" / "common.json",
        user_settings=userdata / "settings.json",
    )


# {
#   Responsibility: [require_file: Require a file at a configured path]
#   Action: [1: Check that the path names a file; 2: raise ExternalPathError with its description when missing; 3: return the valid path]
#   Param: [path: File path to validate. description: Human-readable name used in the missing-file error.]
#   Return: [Path]
# }
def require_file(path: Path, description: str) -> Path:
    if not path.is_file():
        raise ExternalPathError(f"{description} not found: {path}")
    return path
