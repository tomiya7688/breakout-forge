from pathlib import Path

import pytest

from breakout_forge.data.processing.path_processing import (
    ExternalPathError,
    require_file,
    resolve_base_dir,
    resolve_external_paths,
)


# {
#   "責務": {
#     "test_source_base_dir_is_derived_from_package_location": "ソース実行時にパッケージファイルの位置からリポジトリルートが解決されることを確認する。"
#   },
#   "処理": [
#     "tmp_path/project/src/breakout_forge/data/processing/path_processing.pyに仮のパッケージパスを作る。",
#     "ソース実行時の基準ディレクトリを解決する。",
#     "tmp_path/projectに解決されることを確認する。"
#   ],
#   "引数": {
#     "tmp_path": "このテストの一時データ用にpytestが提供する一時ディレクトリ。"
#   },
#   "戻り値": []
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
#   "責務": {
#     "test_frozen_base_dir_is_executable_parent": "凍結実行時の基準ディレクトリが実行ファイルの親ディレクトリになることを確認する。"
#   },
#   "処理": [
#     "dist/BreakoutForge内に実行ファイルのパスを作る。",
#     "凍結実行時の基準ディレクトリを解決する。",
#     "実行ファイルの親ディレクトリに解決されることを確認する。"
#   ],
#   "引数": {
#     "tmp_path": "このテストの一時データ用にpytestが提供する一時ディレクトリ。"
#   },
#   "戻り値": []
# }
def test_frozen_base_dir_is_executable_parent(tmp_path: Path) -> None:
    executable = tmp_path / "dist" / "BreakoutForge" / "breakout-forge.exe"

    resolved = resolve_base_dir(frozen=True, executable=executable)

    assert resolved == executable.resolve().parent


# {
#   "責務": {
#     "test_external_paths_use_one_shared_base_and_create_userdata": "外部パスが共通の基準ディレクトリを使い、userdataを作成することを確認する。"
#   },
#   "処理": [
#     "tmp_path/gameを基準に外部パスを解決する。",
#     "config、assets、stages、mods、userdata、共通設定、ユーザー設定がすべて同じ基準ディレクトリに属することを確認する。",
#     "userdataディレクトリが作成されることを確認する。"
#   ],
#   "引数": {
#     "tmp_path": "このテストの一時データ用にpytestが提供する一時ディレクトリ。"
#   },
#   "戻り値": []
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
#   "責務": {
#     "test_stage_json_path_is_rooted_in_external_stages_dir": "ステージJSONのパスが外部stagesディレクトリを基準にすることを確認する。"
#   },
#   "処理": [
#     "tmp_pathを基準に外部パスを解決する。",
#     "sampleのステージJSONパスを取得する。",
#     "解決した基準ディレクトリ配下のstages/sample/stage.jsonになることを確認する。"
#   ],
#   "引数": {
#     "tmp_path": "このテストの一時データ用にpytestが提供する一時ディレクトリ。"
#   },
#   "戻り値": []
# }
def test_stage_json_path_is_rooted_in_external_stages_dir(tmp_path: Path) -> None:
    paths = resolve_external_paths(tmp_path)

    assert paths.stage_json("sample") == tmp_path.resolve() / "stages" / "sample" / "stage.json"


# {
#   "責務": {
#     "test_require_file_has_clear_missing_file_error": "require_fileがファイル不在を明確なエラーで通知することを確認する。"
#   },
#   "処理": [
#     "存在しないconfig/common.jsonのパスとcommon settingsのラベルを渡す。",
#     "require_fileが「common settings not found」を含むメッセージのExternalPathErrorを送出することを確認する。"
#   ],
#   "引数": {
#     "tmp_path": "このテストの一時データ用にpytestが提供する一時ディレクトリ。"
#   },
#   "戻り値": []
# }
def test_require_file_has_clear_missing_file_error(tmp_path: Path) -> None:
    missing = tmp_path / "config" / "common.json"

    with pytest.raises(ExternalPathError, match="common settings not found"):
        require_file(missing, "common settings")


# {
#   "責務": {
#     "test_explicit_relative_path_is_anchored_to_external_base": "明示した相対パスが外部基準ディレクトリを起点に解決されることを確認する。"
#   },
#   "処理": [
#     "tmp_path/gameを基準に外部パスを解決する。",
#     "相対パスstages/sample/stage.jsonを解決する。",
#     "結果が外部基準ディレクトリ配下になることを確認する。"
#   ],
#   "引数": {
#     "tmp_path": "このテストの一時データ用にpytestが提供する一時ディレクトリ。"
#   },
#   "戻り値": []
# }
def test_explicit_relative_path_is_anchored_to_external_base(tmp_path: Path) -> None:
    paths = resolve_external_paths(tmp_path / "game")

    resolved = paths.resolve(Path("stages/sample/stage.json"))

    assert resolved == (tmp_path / "game" / "stages" / "sample" / "stage.json").resolve()
