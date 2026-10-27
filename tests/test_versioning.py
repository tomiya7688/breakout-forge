from pathlib import Path
import tomllib

import pytest

from breakout_forge import __version__
from breakout_forge.__main__ import main
from scripts.check_release_version import verify_release_version


# {
#   "Responsibility": {
#     "test_v1_version_source": "Verify that breakout_forge.__version__ equals the literal string 1.0.0."
#   },
#   "Action": [
#     "Read __version__ from breakout_forge.",
#     "Assert that the value equals the literal string 1.0.0."
#   ],
#   "Param": {},
#   "Returns": []
# }
def test_v1_version_source() -> None:
    assert __version__ == "1.0.0"


# {
#   "Responsibility": {
#     "test_release_tag_must_match_version": "Verify that the release checker accepts the package tag and rejects a mismatched tag."
#   },
#   "Action": [
#     "Call verify_release_version with v followed by __version__ and require no exception.",
#     "Pass v9.9.9 and require a ValueError whose message contains tag/version mismatch."
#   ],
#   "Param": {},
#   "Returns": []
# }
def test_release_tag_must_match_version() -> None:
    verify_release_version(f"v{__version__}")

    with pytest.raises(ValueError, match="tag/version mismatch"):
        verify_release_version("v9.9.9")


# {
#   "Responsibility": {
#     "test_pyproject_uses_dynamic_package_version": "Verify that pyproject.toml declares a dynamic version and points setuptools to breakout_forge.__version__."
#   },
#   "Action": [
#     "Read and parse pyproject.toml as TOML.",
#     "Assert that project.version is absent and project.dynamic includes version.",
#     "Assert that setuptools version attr is breakout_forge.__version__."
#   ],
#   "Param": {},
#   "Returns": []
# }
def test_pyproject_uses_dynamic_package_version() -> None:
    pyproject = Path("pyproject.toml")
    data = tomllib.loads(pyproject.read_text(encoding="utf-8"))

    assert "version" not in data["project"]
    assert "version" in data["project"]["dynamic"]
    assert data["tool"]["setuptools"]["dynamic"]["version"]["attr"] == "breakout_forge.__version__"


# {
#   "Responsibility": {
#     "test_source_version_cli": "Verify that --version prints the package version with the BreakoutForge label and exits successfully."
#   },
#   "Action": [
#     "Invoke main with --version and capture the resulting SystemExit.",
#     "Assert that the exit code is zero.",
#     "Assert that whitespace-stripped stdout equals BreakoutForge followed by __version__."
#   ],
#   "Param": {
#     "capsys": "Pytest fixture used to capture standard output."
#   },
#   "Returns": []
# }
def test_source_version_cli(capsys: pytest.CaptureFixture[str]) -> None:
    with pytest.raises(SystemExit) as exc:
        main(["--version"])

    assert exc.value.code == 0
    assert capsys.readouterr().out.strip() == f"BreakoutForge {__version__}"
