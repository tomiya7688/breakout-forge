from pathlib import Path

from scripts.prepare_dist import prepare_distribution


# {
#   "責務": {
#     "test_prepare_distribution_copies_external_dirs_and_creates_userdata": "配布物の準備で必要な外部コンテンツが複製され、userdataが作成されることを確認する。"
#   },
#   "処理": [
#     "マーカーファイルを含むソースディレクトリを作り、README、ライセンス、サードパーティ通知、ユーザーガイドを追加する。",
#     "一時プロジェクトディレクトリから配布物を準備する。",
#     "マーカーファイルと文書が同じ内容で複製され、userdataディレクトリが存在することを確認する。"
#   ],
#   "引数": {
#     "tmp_path": "プロジェクトと配布物を分けて置くための、pytestが提供する一時ディレクトリ。"
#   },
#   "戻り値": []
# }
def test_prepare_distribution_copies_external_dirs_and_creates_userdata(tmp_path: Path) -> None:
    project = tmp_path / "project"
    dist = tmp_path / "dist" / "BreakoutForge"

    for name in ("config", "assets", "stages", "mods", "third_party_licenses"):
        directory = project / name
        directory.mkdir(parents=True, exist_ok=True)
        (directory / "marker.txt").write_text(name, encoding="utf-8")
    (project / "README.md").write_text("readme", encoding="utf-8")
    (project / "LICENSE").write_text("license", encoding="utf-8")
    (project / "THIRD_PARTY_NOTICES.md").write_text("notices", encoding="utf-8")
    guide = project / "docs" / "USER_GUIDE.md"
    guide.parent.mkdir(parents=True)
    guide.write_text("guide", encoding="utf-8")

    prepare_distribution(project, dist)

    for name in ("config", "assets", "stages", "mods", "third_party_licenses"):
        assert (dist / name / "marker.txt").read_text(encoding="utf-8") == name

    assert (dist / "userdata").is_dir()
    assert (dist / "README.md").read_text(encoding="utf-8") == "readme"
    assert (dist / "LICENSE").read_text(encoding="utf-8") == "license"
    assert (dist / "THIRD_PARTY_NOTICES.md").read_text(encoding="utf-8") == "notices"
    assert (dist / "docs" / "USER_GUIDE.md").read_text(encoding="utf-8") == "guide"


# {
#   "責務": {
#     "test_prepare_distribution_replaces_stale_external_copy": "配布物の準備でdist/config/stale.txtが削除され、dist/config/current.txtがファイルとして残ることを確認する。"
#   },
#   "処理": [
#     "各外部ディレクトリにcurrent.txtを作り、README、ライセンス、サードパーティ通知、ユーザーガイドを追加する。",
#     "前回のビルドを模擬するため、stale.txtを含むdist/configディレクトリを作る。",
#     "一時プロジェクトディレクトリから配布物を準備する。",
#     "dist/config/stale.txtがなく、dist/config/current.txtがファイルとして存在することを確認する。"
#   ],
#   "引数": {
#     "tmp_path": "プロジェクトと配布物を分けて置くための、pytestが提供する一時ディレクトリ。"
#   },
#   "戻り値": []
# }
def test_prepare_distribution_replaces_stale_external_copy(tmp_path: Path) -> None:
    project = tmp_path / "project"
    dist = tmp_path / "dist" / "BreakoutForge"

    for name in ("config", "assets", "stages", "mods", "third_party_licenses"):
        directory = project / name
        directory.mkdir(parents=True, exist_ok=True)
        (directory / "current.txt").write_text("current", encoding="utf-8")
    (project / "README.md").write_text("readme", encoding="utf-8")
    (project / "LICENSE").write_text("license", encoding="utf-8")
    (project / "THIRD_PARTY_NOTICES.md").write_text("notices", encoding="utf-8")
    guide = project / "docs" / "USER_GUIDE.md"
    guide.parent.mkdir(parents=True)
    guide.write_text("guide", encoding="utf-8")

    stale = dist / "config"
    stale.mkdir(parents=True, exist_ok=True)
    (stale / "stale.txt").write_text("stale", encoding="utf-8")

    prepare_distribution(project, dist)

    assert not (dist / "config" / "stale.txt").exists()
    assert (dist / "config" / "current.txt").is_file()
