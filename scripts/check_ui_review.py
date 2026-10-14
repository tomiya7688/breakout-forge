"""Validate recorded AI and manual UI review evidence before formal release."""

from __future__ import annotations

import argparse
import json
from pathlib import Path


# {
#   Responsibility: [UiReviewError: Report missing, mismatched, or rejected release UI evidence.]
#   Fields: [[]]
# }
class UiReviewError(RuntimeError):
    pass


REVIEW_KEYS = (
    "tester_a_visual_regression",
    "tester_b_vision_ux",
    "tester_c_independent_vision",
    "manual_ui_review",
)


# {
#   Responsibility: [check_ui_review: Require version-matched approval evidence and no release blockers.]
#   Action: [1: Require version-matched approval evidence and no release blockers.]
#   Param: [report_path: Path to the UI review report JSON. expected_version: Release version that the report must cover. manual_only: Whether to require manual review evidence instead of automated capture evidence.]
#   Return: [None]
# }
def check_ui_review(
    report_path: Path,
    expected_version: str,
    *,
    manual_only: bool = False,
) -> None:
    try:
        report = json.loads(report_path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise UiReviewError(f"failed to read UI review report: {report_path}") from exc

    if report.get("format_version") != 1:
        raise UiReviewError("unsupported UI review format_version")
    if report.get("release_version") != expected_version:
        raise UiReviewError(
            f"UI review version mismatch: expected {expected_version}, "
            f"got {report.get('release_version')!r}"
        )

    keys = ("manual_ui_review",) if manual_only else REVIEW_KEYS
    for key in keys:
        review = report.get(key)
        if not isinstance(review, dict):
            raise UiReviewError(f"missing UI review section: {key}")
        if review.get("status") != "approved":
            raise UiReviewError(f"UI review is not approved: {key}")
        if not isinstance(review.get("reviewer"), str) or not review["reviewer"].strip():
            raise UiReviewError(f"UI review has no reviewer: {key}")
        if not isinstance(review.get("evidence"), str) or not review["evidence"].strip():
            raise UiReviewError(f"UI review has no evidence reference: {key}")
        blockers = review.get("release_blockers")
        if blockers != []:
            raise UiReviewError(f"UI review has release blockers: {key}: {blockers!r}")


# {
#   Responsibility: [main: Parse command-line arguments and invoke the requested build or release check.]
#   Action: [1: Parse command-line arguments and invoke the requested build or release check.]
#   Param: [[]]
#   Return: [int]
# }
def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--report", type=Path, required=True)
    parser.add_argument("--expected-version", required=True)
    parser.add_argument("--manual-only", action="store_true")
    args = parser.parse_args()
    check_ui_review(
        args.report,
        args.expected_version,
        manual_only=args.manual_only,
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
