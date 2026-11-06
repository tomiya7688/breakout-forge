import json
from pathlib import Path

import pytest

from scripts.check_release_blockers import (
    ReleaseBlockerError,
    check_release_blockers,
)


# {
#   "責務": {
#     "_write": "リリース可否判定用の既知問題報告書をテスト用に書き出す。"
#   },
#   "処理": [
#     "形式バージョン1、リリース版1.0.0、指定された問題一覧をJSONにまとめ、UTF-8でpathへ書き込む。"
#   ],
#   "引数": {
#     "path": "リリース問題報告書の書き込み先。",
#     "issues": "報告書へ記録する問題一覧。"
#   },
#   "戻り値": []
# }
def _write(path: Path, issues: list[dict]) -> None:
    path.write_text(
        json.dumps(
            {
                "format_version": 1,
                "release_version": "1.0.0",
                "issues": issues,
            }
        ),
        encoding="utf-8",
    )


# {
#   "責務": {
#     "test_open_release_blocker_fails": "未解決のリリースブロッカーがある報告書を拒否する。"
#   },
#   "処理": [
#     "summaryがgame cannot startの未解決release_blockerを報告書へ書く。",
#     "版1.0.0の検査でReleaseBlockerErrorが発生し、問題のsummaryを含むことを確認する。"
#   ],
#   "引数": {
#     "tmp_path": "このテスト専用の一時ファイルを置く、pytestが提供する一時ディレクトリ。"
#   },
#   "戻り値": []
# }
def test_open_release_blocker_fails(tmp_path: Path) -> None:
    path = tmp_path / "known.json"
    _write(
        path,
        [
            {
                "id": "BUG-1",
                "severity": "release_blocker",
                "status": "open",
                "summary": "game cannot start",
            }
        ],
    )

    with pytest.raises(ReleaseBlockerError, match="game cannot start"):
        check_release_blockers(path, "1.0.0")


# {
#   "責務": {
#     "test_open_must_fix_fails": "未解決のmust_fix問題がある報告書を拒否する。"
#   },
#   "処理": [
#     "summaryがrestart loses stage dataの未解決must_fix問題を報告書へ書く。",
#     "版1.0.0の検査でReleaseBlockerErrorが発生し、問題のsummaryを含むことを確認する。"
#   ],
#   "引数": {
#     "tmp_path": "このテスト専用の一時ファイルを置く、pytestが提供する一時ディレクトリ。"
#   },
#   "戻り値": []
# }
def test_open_must_fix_fails(tmp_path: Path) -> None:
    path = tmp_path / "known.json"
    _write(
        path,
        [
            {
                "id": "BUG-2",
                "severity": "must_fix",
                "status": "open",
                "summary": "restart loses stage data",
            }
        ],
    )

    with pytest.raises(ReleaseBlockerError, match="restart loses stage data"):
        check_release_blockers(path, "1.0.0")


# {
#   "責務": {
#     "test_known_issue_may_remain_open": "known_issueに分類された未解決問題は残したままリリースできることを確認する。"
#   },
#   "処理": [
#     "回避策が記載された未解決known_issueを報告書へ書く。",
#     "例外が発生しないことを期待して版1.0.0を検査する。"
#   ],
#   "引数": {
#     "tmp_path": "このテスト専用の一時ファイルを置く、pytestが提供する一時ディレクトリ。"
#   },
#   "戻り値": []
# }
def test_known_issue_may_remain_open(tmp_path: Path) -> None:
    path = tmp_path / "known.json"
    _write(
        path,
        [
            {
                "id": "BUG-3",
                "severity": "known_issue",
                "status": "open",
                "summary": "minor cosmetic issue with workaround",
            }
        ],
    )

    check_release_blockers(path, "1.0.0")


# {
#   "責務": {
#     "test_fixed_blocker_does_not_block_release": "修正済みのrelease_blockerがリリースを妨げないことを確認する。"
#   },
#   "処理": [
#     "summaryがfixed crashの修正済みrelease_blockerを報告書へ書く。",
#     "例外が発生しないことを期待して版1.0.0を検査する。"
#   ],
#   "引数": {
#     "tmp_path": "このテスト専用の一時ファイルを置く、pytestが提供する一時ディレクトリ。"
#   },
#   "戻り値": []
# }
def test_fixed_blocker_does_not_block_release(tmp_path: Path) -> None:
    path = tmp_path / "known.json"
    _write(
        path,
        [
            {
                "id": "BUG-4",
                "severity": "release_blocker",
                "status": "fixed",
                "summary": "fixed crash",
            }
        ],
    )

    check_release_blockers(path, "1.0.0")
