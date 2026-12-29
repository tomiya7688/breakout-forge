from pathlib import Path
import tomllib

import pytest

from breakout_forge import __version__
from breakout_forge.__main__ import main
from scripts.check_release_version import verify_release_version


# {
#   "責務": {
#     "test_v1_version_source": "breakout_forge.__version__が文字列リテラル1.0.0と一致することを確認する。"
#   },
#   "処理": [
#     "breakout_forgeから__version__を読み込む。",
#     "値が文字列リテラル1.0.0と一致することを確認する。"
#   ],
#   "引数": {},
#   "戻り値": []
# }
def test_v1_version_source() -> None:
    assert __version__ == "1.0.0"


# {
#   "責務": {
#     "test_release_tag_must_match_version": "リリース検査がパッケージのタグを受け入れ、バージョン不一致のタグを拒否することを確認する。"
#   },
#   "処理": [
#     "vに__version__を続けた文字列を渡してverify_release_versionを呼び出し、例外が発生しないことを確認する。",
#     "v9.9.9を渡し、メッセージにtag/version mismatchを含むValueErrorが発生することを確認する。"
#   ],
#   "引数": {},
#   "戻り値": []
# }
def test_release_tag_must_match_version() -> None:
    verify_release_version(f"v{__version__}")

    with pytest.raises(ValueError, match="tag/version mismatch"):
        verify_release_version("v9.9.9")


# {
#   "責務": {
#     "test_pyproject_uses_dynamic_package_version": "pyproject.tomlでバージョンが動的に設定され、setuptoolsがbreakout_forge.__version__を参照することを確認する。"
#   },
#   "処理": [
#     "pyproject.tomlを読み込み、TOMLとして解析する。",
#     "project.versionがなく、project.dynamicにversionが含まれることを確認する。",
#     "setuptoolsのversion attrがbreakout_forge.__version__であることを確認する。"
#   ],
#   "引数": {},
#   "戻り値": []
# }
def test_pyproject_uses_dynamic_package_version() -> None:
    pyproject = Path("pyproject.toml")
    data = tomllib.loads(pyproject.read_text(encoding="utf-8"))

    assert "version" not in data["project"]
    assert "version" in data["project"]["dynamic"]
    assert data["tool"]["setuptools"]["dynamic"]["version"]["attr"] == "breakout_forge.__version__"


# {
#   "責務": {
#     "test_source_version_cli": "--versionがBreakoutForgeの表示名とパッケージのバージョンを出力し、正常終了することを確認する。"
#   },
#   "処理": [
#     "--versionを指定してmainを呼び出し、発生したSystemExitを捕捉する。",
#     "終了コードが0であることを確認する。",
#     "空白を除去した標準出力がBreakoutForgeに__version__を続けた文字列と一致することを確認する。"
#   ],
#   "引数": {
#     "capsys": "標準出力を捕捉するpytestフィクスチャ。"
#   },
#   "戻り値": []
# }
def test_source_version_cli(capsys: pytest.CaptureFixture[str]) -> None:
    with pytest.raises(SystemExit) as exc:
        main(["--version"])

    assert exc.value.code == 0
    assert capsys.readouterr().out.strip() == f"BreakoutForge {__version__}"
