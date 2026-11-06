import json
from pathlib import Path

import pytest

from scripts.capture_release_ui import capture_release_ui
from scripts.check_ui_review import UiReviewError, check_ui_review
from scripts.check_visual_baseline import VisualRegressionError, check_visual_baseline


ROOT = Path(__file__).resolve().parents[1]


# {
#   "責務": {
#     "_approved_report": "指定したリリース版について、UIレビュー承認報告書のテストデータを作る。"
#   },
#   "処理": [
#     "3人の自動レビュー担当者と手動レビュー担当者について、証跡・ツール名・空のrelease_blockersを持つ承認済み記録を作る。",
#     "スクリーンショットmanifestを参照する形式バージョン1の報告書を返す。"
#   ],
#   "引数": {
#     "version": "報告書に記録するリリースバージョン。"
#   },
#   "戻り値": [
#     "承認済みレビュー記録をまとめた辞書。"
#   ]
# }
def _approved_report(version: str) -> dict:
    # {
    #   "責務": {
    #     "approved": "指定ツールのレビュー担当が承認したことを表す記録を作る。"
    #   },
    #   "処理": [
    #     "ツール名、承認状態、レビュー担当、artifact証跡、空のrelease_blockersを含む辞書を返す。"
    #   ],
    #   "引数": {
    #     "tool": "レビュー記録に記載するツール名。"
    #   },
    #   "戻り値": [
    #     "1人分の承認済みレビュー記録。"
    #   ]
    # }
    def approved(tool: str) -> dict:
        return {
            "tool": tool,
            "status": "approved",
            "reviewer": "release-reviewer",
            "evidence": "artifact://example",
            "release_blockers": [],
        }

    return {
        "format_version": 1,
        "release_version": version,
        "screenshot_manifest": "release-ui/manifest.json",
        "tester_a_visual_regression": approved("Applitools Eyes"),
        "tester_b_vision_ux": approved("Vision AI"),
        "tester_c_independent_vision": approved("Independent Vision AI"),
        "manual_ui_review": approved("Owner"),
    }


# {
#   "責務": {
#     "test_ui_review_requires_all_four_approvals": "標準UIレビューで4人全員の承認を必須にする。"
#   },
#   "処理": [
#     "独立Visionレビュー担当の状態をpendingに変え、ほかは承認済みの報告書を作る。",
#     "検証でUiReviewErrorが発生し、not approvedを含むことを確認する。"
#   ],
#   "引数": {
#     "tmp_path": "このテストの一時ファイルを置く、pytestが提供する一時ディレクトリ。"
#   },
#   "戻り値": []
# }
def test_ui_review_requires_all_four_approvals(tmp_path: Path) -> None:
    report = _approved_report("1.0.0")
    report["tester_c_independent_vision"]["status"] = "pending"
    path = tmp_path / "review.json"
    path.write_text(json.dumps(report), encoding="utf-8")

    with pytest.raises(UiReviewError, match="not approved"):
        check_ui_review(path, "1.0.0")


# {
#   "責務": {
#     "test_ui_review_rejects_release_blocker": "UIレビュー証跡にリリースブロッカーがある場合は拒否する。"
#   },
#   "処理": [
#     "Vision UX担当のrelease_blockersへscore overlaps paddleを追加する。",
#     "検証でUiReviewErrorが発生し、release blockersを含むことを確認する。"
#   ],
#   "引数": {
#     "tmp_path": "このテストの一時ファイルを置く、pytestが提供する一時ディレクトリ。"
#   },
#   "戻り値": []
# }
def test_ui_review_rejects_release_blocker(tmp_path: Path) -> None:
    report = _approved_report("1.0.0")
    report["tester_b_vision_ux"]["release_blockers"] = ["score overlaps paddle"]
    path = tmp_path / "review.json"
    path.write_text(json.dumps(report), encoding="utf-8")

    with pytest.raises(UiReviewError, match="release blockers"):
        check_ui_review(path, "1.0.0")


# {
#   "責務": {
#     "test_ui_review_accepts_complete_evidence": "要求されたリリース版の完全なレビュー報告書を受け入れる。"
#   },
#   "処理": [
#     "承認済みの版1.0.0報告書をJSONで書き出す。",
#     "例外が発生しないことを確認しながら、版1.0.0の報告書を検証する。"
#   ],
#   "引数": {
#     "tmp_path": "このテストの一時ファイルを置く、pytestが提供する一時ディレクトリ。"
#   },
#   "戻り値": []
# }
def test_ui_review_accepts_complete_evidence(tmp_path: Path) -> None:
    path = tmp_path / "review.json"
    path.write_text(json.dumps(_approved_report("1.0.0")), encoding="utf-8")

    check_ui_review(path, "1.0.0")


# {
#   "責務": {
#     "test_release_ui_capture_generates_expected_review_pack": "リリースUI用の9画面とmanifestを生成する。"
#   },
#   "処理": [
#     "リリースUI状態をtmp_pathへ撮影する。",
#     "戻り値と生成されたPNGの名前が9種類の期待値と一致することを確認する。",
#     "manifest.jsonのformat_versionが1で、screenshotsが9件あることを確認する。"
#   ],
#   "引数": {
#     "tmp_path": "生成したスクリーンショットとmanifestを置く、pytestが提供する一時ディレクトリ。"
#   },
#   "戻り値": []
# }
def test_release_ui_capture_generates_expected_review_pack(tmp_path: Path) -> None:
    screenshots = capture_release_ui(ROOT, tmp_path)

    expected = {
        "01-ready.png",
        "02-standard-start.png",
        "03-standard-playing.png",
        "04-image-stage.png",
        "05-remove-background.png",
        "06-layered-top.png",
        "07-layered-revealed.png",
        "08-clear.png",
        "09-game-over.png",
    }
    assert {item["file"] for item in screenshots} == expected
    assert expected <= {path.name for path in tmp_path.glob("*.png")}

    manifest = json.loads((tmp_path / "manifest.json").read_text(encoding="utf-8"))
    assert manifest["format_version"] == 1
    assert len(manifest["screenshots"]) == 9


# {
#   "責務": {
#     "test_manual_only_ui_review_ignores_automated_sections": "自動レビュー担当者の承認がなくても、手動のみの承認を許可する。"
#   },
#   "処理": [
#     "手動レビュー担当の承認を保ったまま、3件の自動レビュー状態をautomaticにする。",
#     "manual_onlyを有効にして、例外なく検証できることを確認する。"
#   ],
#   "引数": {
#     "tmp_path": "このテストの一時ファイルを置く、pytestが提供する一時ディレクトリ。"
#   },
#   "戻り値": []
# }
def test_manual_only_ui_review_ignores_automated_sections(tmp_path: Path) -> None:
    report = _approved_report("1.0.0")
    report["tester_a_visual_regression"]["status"] = "automatic"
    report["tester_b_vision_ux"]["status"] = "automatic"
    report["tester_c_independent_vision"]["status"] = "automatic"
    path = tmp_path / "review.json"
    path.write_text(json.dumps(report), encoding="utf-8")

    check_ui_review(path, "1.0.0", manual_only=True)


# {
#   "責務": {
#     "test_visual_baseline_detects_changed_screenshot": "スクリーンショットのSHA-256が承認済みbaselineと異なる場合に検出する。"
#   },
#   "処理": [
#     "approvedの内容を持つ画像と、そのSHA-256を記録した版1.0.0のbaselineを作る。",
#     "承認済み画像がbaselineと一致することを確認する。",
#     "画像をchangedへ置き換え、検証でVisualRegressionErrorが発生し、visual regressionを含むことを確認する。"
#   ],
#   "引数": {
#     "tmp_path": "画像とbaselineのテストデータを置く、pytestが提供する一時ディレクトリ。"
#   },
#   "戻り値": []
# }
def test_visual_baseline_detects_changed_screenshot(tmp_path: Path) -> None:
    images = tmp_path / "images"
    images.mkdir()
    image = images / "one.png"
    image.write_bytes(b"approved")

    import hashlib

    baseline = tmp_path / "baseline.json"
    baseline.write_text(
        json.dumps(
            {
                "format_version": 1,
                "release_version": "1.0.0",
                "screenshots": {
                    "one.png": hashlib.sha256(b"approved").hexdigest(),
                },
            }
        ),
        encoding="utf-8",
    )

    check_visual_baseline(images, baseline, "1.0.0")

    image.write_bytes(b"changed")
    with pytest.raises(VisualRegressionError, match="visual regression"):
        check_visual_baseline(images, baseline, "1.0.0")
