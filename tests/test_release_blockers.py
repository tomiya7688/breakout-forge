import json
from pathlib import Path

import pytest

from scripts.check_release_blockers import (
    ReleaseBlockerError,
    check_release_blockers,
)


# {
#   "Responsibility": {
#     "_write": "Write a versioned release-blocker report fixture."
#   },
#   "Action": [
#     "Serialize format version 1, release version 1.0.0, and the supplied issues as UTF-8 JSON at path."
#   ],
#   "Param": {
#     "path": "Destination path for the release-blocker report.",
#     "issues": "Release findings serialized in the report."
#   },
#   "Returns": []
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
#   "Responsibility": {
#     "test_open_release_blocker_fails": "Reject a release report while a release blocker remains open."
#   },
#   "Action": [
#     "Write an open release_blocker issue with summary game cannot start.",
#     "Assert checking version 1.0.0 raises ReleaseBlockerError containing the issue summary."
#   ],
#   "Param": {
#     "tmp_path": "Pytest-provided isolated directory for this test's temporary files."
#   },
#   "Returns": []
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
#   "Responsibility": {
#     "test_open_must_fix_fails": "Reject a release report while a must-fix issue remains open."
#   },
#   "Action": [
#     "Write an open must_fix issue with summary restart loses stage data.",
#     "Assert checking version 1.0.0 raises ReleaseBlockerError containing the issue summary."
#   ],
#   "Param": {
#     "tmp_path": "Pytest-provided isolated directory for this test's temporary files."
#   },
#   "Returns": []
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
#   "Responsibility": {
#     "test_known_issue_may_remain_open": "Allow an open issue classified as known_issue."
#   },
#   "Action": [
#     "Write an open known_issue entry with a workaround in its summary.",
#     "Check the report for version 1.0.0 without expecting an exception."
#   ],
#   "Param": {
#     "tmp_path": "Pytest-provided isolated directory for this test's temporary files."
#   },
#   "Returns": []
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
#   "Responsibility": {
#     "test_fixed_blocker_does_not_block_release": "Allow release when a release_blocker issue is marked fixed."
#   },
#   "Action": [
#     "Write a fixed release_blocker issue with summary fixed crash.",
#     "Check the report for version 1.0.0 without expecting an exception."
#   ],
#   "Param": {
#     "tmp_path": "Pytest-provided isolated directory for this test's temporary files."
#   },
#   "Returns": []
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
