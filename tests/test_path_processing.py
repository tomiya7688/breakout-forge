from pathlib import Path

import pytest

from breakout_forge.data.processing.path_processing import (
    ExternalPathError,
    require_file,
    resolve_base_dir,
    resolve_external_paths,
)


# {
#   "Responsibility": {
#     "test_source_base_dir_is_derived_from_package_location": "Verify source-mode root resolution walks from the package file to the repository root."
#   },
#   "Action": [
#     "Create a synthetic package path at tmp_path/project/src/breakout_forge/data/processing/path_processing.py.",
#     "Resolve the source-mode base directory.",
#     "Assert it resolves to tmp_path/project."
#   ],
#   "Param": {
#     "tmp_path": "Pytest-provided isolated directory for this test's temporary files."
#   },
#   "Returns": []
# }
def test_source_base_dir_is_derived_from_package_location(tmp_path: Path) -> None:
    package_file = (
        tmp_path
        / "project"
        / "src"
        / "breakout_forge"
        / "data"
        / "processing"
        / "path_processing.py"
    )

    resolved = resolve_base_dir(frozen=False, package_file=package_file)

    assert resolved == (tmp_path / "project").resolve()


# {
#   "Responsibility": {
#     "test_frozen_base_dir_is_executable_parent": "Verify that frozen base dir is executable parent."
#   },
#   "Action": [
#     "Create an executable path under dist/BreakoutForge.",
#     "Resolve the frozen base directory.",
#     "Assert it is the resolved executable parent directory."
#   ],
#   "Param": {
#     "tmp_path": "Pytest-provided isolated directory for this test's temporary files."
#   },
#   "Returns": []
# }
def test_frozen_base_dir_is_executable_parent(tmp_path: Path) -> None:
    executable = tmp_path / "dist" / "BreakoutForge" / "breakout-forge.exe"

    resolved = resolve_base_dir(frozen=True, executable=executable)

    assert resolved == executable.resolve().parent


# {
#   "Responsibility": {
#     "test_external_paths_use_one_shared_base_and_create_userdata": "Verify that external paths use one shared base and create userdata."
#   },
#   "Action": [
#     "Resolve external paths using tmp_path/game as the base.",
#     "Assert config, assets, stages, mods, userdata, common settings, and user settings all share that base.",
#     "Assert the userdata directory is created."
#   ],
#   "Param": {
#     "tmp_path": "Pytest-provided isolated directory for this test's temporary files."
#   },
#   "Returns": []
# }
def test_external_paths_use_one_shared_base_and_create_userdata(tmp_path: Path) -> None:
    paths = resolve_external_paths(tmp_path / "game")

    assert paths.base_dir == (tmp_path / "game").resolve()
    assert paths.config_dir == paths.base_dir / "config"
    assert paths.assets_dir == paths.base_dir / "assets"
    assert paths.stages_dir == paths.base_dir / "stages"
    assert paths.mods_dir == paths.base_dir / "mods"
    assert paths.userdata_dir == paths.base_dir / "userdata"
    assert paths.common_settings == paths.config_dir / "common.json"
    assert paths.user_settings == paths.userdata_dir / "settings.json"
    assert paths.userdata_dir.is_dir()


# {
#   "Responsibility": {
#     "test_stage_json_path_is_rooted_in_external_stages_dir": "Verify that stage json path is rooted in external stages dir."
#   },
#   "Action": [
#     "Resolve external paths rooted at tmp_path.",
#     "Request the stage JSON path for sample.",
#     "Assert the path is stages/sample/stage.json beneath the resolved base."
#   ],
#   "Param": {
#     "tmp_path": "Pytest-provided isolated directory for this test's temporary files."
#   },
#   "Returns": []
# }
def test_stage_json_path_is_rooted_in_external_stages_dir(tmp_path: Path) -> None:
    paths = resolve_external_paths(tmp_path)

    assert paths.stage_json("sample") == tmp_path.resolve() / "stages" / "sample" / "stage.json"


# {
#   "Responsibility": {
#     "test_require_file_has_clear_missing_file_error": "Verify that require file has clear missing file error."
#   },
#   "Action": [
#     "Pass a nonexistent config/common.json path with the label common settings.",
#     "Assert require_file raises ExternalPathError matching common settings not found."
#   ],
#   "Param": {
#     "tmp_path": "Pytest-provided isolated directory for this test's temporary files."
#   },
#   "Returns": []
# }
def test_require_file_has_clear_missing_file_error(tmp_path: Path) -> None:
    missing = tmp_path / "config" / "common.json"

    with pytest.raises(ExternalPathError, match="common settings not found"):
        require_file(missing, "common settings")


# {
#   "Responsibility": {
#     "test_explicit_relative_path_is_anchored_to_external_base": "Verify that explicit relative path is anchored to external base."
#   },
#   "Action": [
#     "Resolve external paths rooted at tmp_path/game.",
#     "Resolve the relative path stages/sample/stage.json.",
#     "Assert the result is anchored under the external base directory."
#   ],
#   "Param": {
#     "tmp_path": "Pytest-provided isolated directory for this test's temporary files."
#   },
#   "Returns": []
# }
def test_explicit_relative_path_is_anchored_to_external_base(tmp_path: Path) -> None:
    paths = resolve_external_paths(tmp_path / "game")

    resolved = paths.resolve(Path("stages/sample/stage.json"))

    assert resolved == (tmp_path / "game" / "stages" / "sample" / "stage.json").resolve()
