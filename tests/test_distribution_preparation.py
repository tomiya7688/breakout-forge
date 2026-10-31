from pathlib import Path

from scripts.prepare_dist import prepare_distribution


# {
#   "Responsibility": {
#     "test_prepare_distribution_copies_external_dirs_and_creates_userdata": "Verify that distribution preparation copies required external content and creates userdata."
#   },
#   "Action": [
#     "Create source directories with marker files and add the README, license, third-party notices, and user guide.",
#     "Prepare the distribution from the temporary project directory.",
#     "Assert that marker files and documents are copied with matching contents and the userdata directory exists."
#   ],
#   "Param": {
#     "tmp_path": "Pytest-provided temporary directory used to isolate project and distribution files."
#   },
#   "Returns": []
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
#   "Responsibility": {
#     "test_prepare_distribution_replaces_stale_external_copy": "Verify that preparing a distribution removes dist/config/stale.txt and leaves dist/config/current.txt as a file."
#   },
#   "Action": [
#     "Create current.txt in every external directory and create the README, license, third-party notices, and user guide.",
#     "Create a dist/config directory containing stale.txt to simulate a previous build.",
#     "Prepare the distribution from the temporary project directory.",
#     "Assert that dist/config/stale.txt is absent and dist/config/current.txt exists as a file."
#   ],
#   "Param": {
#     "tmp_path": "Pytest-provided temporary directory used to isolate project and distribution files."
#   },
#   "Returns": []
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
