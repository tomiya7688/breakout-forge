import json
from pathlib import Path

import pytest

from scripts.audit_licenses import LicenseAuditError, audit_repository_licenses


# {
#   "責務": {
#     "_minimal_license_layout": "監査テスト用に最小限の有効なライセンスとアセット構成を作る。"
#   },
#   "処理": [
#     "プロジェクトのライセンスとサードパーティ通知を書き込む。",
#     "必要なサードパーティライセンスファイルとpygame依存関係の通知を作成する。"
#   ],
#   "引数": {
#     "root": "ライセンス監査用のテストデータを置く一時リポジトリのルート。"
#   },
#   "戻り値": []
# }
def _minimal_license_layout(root: Path) -> None:
    (root / "LICENSE").write_text("MIT License\n", encoding="utf-8")
    (root / "THIRD_PARTY_NOTICES.md").write_text("notices", encoding="utf-8")
    third = root / "third_party_licenses"
    third.mkdir(parents=True)
    for name in (
        "Python-LICENSE.txt",
        "Pillow-LICENSE.txt",
        "PyInstaller-COPYING.txt",
        "pygame-LGPL-2.1.txt",
    ):
        (third / name).write_text("license", encoding="utf-8")

    pygame = third / "pygame-dependencies"
    pygame.mkdir()
    from scripts.audit_licenses import REQUIRED_PYGAME_DEPENDENCY_NOTICES

    for name in REQUIRED_PYGAME_DEPENDENCY_NOTICES:
        (pygame / name).write_text("license", encoding="utf-8")


# {
#   "責務": {
#     "test_license_audit_rejects_undeclared_media": "来歴情報が登録されていないリポジトリ内メディアを拒否する。"
#   },
#   "処理": [
#     "有効なライセンス構成と、来歴情報のない画像を作る。",
#     "空のアセット来歴マニフェストを書き込む。",
#     "来歴情報の不足に対してライセンス監査がLicenseAuditErrorを送出することを確認する。"
#   ],
#   "引数": {
#     "tmp_path": "一時データ用にpytestが提供する一時ディレクトリ。",
#     "monkeypatch": "プロセスの環境変数を置き換えるpytestフィクスチャ。"
#   },
#   "戻り値": []
# }
def test_license_audit_rejects_undeclared_media(tmp_path: Path, monkeypatch) -> None:
    _minimal_license_layout(tmp_path)
    image = tmp_path / "stages" / "sample" / "main.png"
    image.parent.mkdir(parents=True)
    image.write_bytes(b"sample")

    release = tmp_path / "release"
    release.mkdir()
    (release / "asset-provenance.json").write_text(
        '{"format_version":1,"assets":[]}',
        encoding="utf-8",
    )

    monkeypatch.setattr("importlib.metadata.version", lambda name: "test")

    with pytest.raises(LicenseAuditError, match="missing provenance"):
        audit_repository_licenses(tmp_path)


# {
#   "責務": {
#     "test_license_audit_accepts_declared_media": "有効な来歴情報と必要な通知があるメディアを受け入れる。"
#   },
#   "処理": [
#     "有効なライセンス構成と来歴情報付きの画像を作る。",
#     "来歴マニフェストに画像の入手元とMITライセンスを記載する。",
#     "ライセンス監査がリポジトリを受け入れることを確認する。"
#   ],
#   "引数": {
#     "tmp_path": "一時データ用にpytestが提供する一時ディレクトリ。",
#     "monkeypatch": "プロセスの環境変数を置き換えるpytestフィクスチャ。"
#   },
#   "戻り値": []
# }
def test_license_audit_accepts_declared_media(tmp_path: Path, monkeypatch) -> None:
    _minimal_license_layout(tmp_path)
    image = tmp_path / "stages" / "sample" / "main.png"
    image.parent.mkdir(parents=True)
    image.write_bytes(b"sample")

    release = tmp_path / "release"
    release.mkdir()
    (release / "asset-provenance.json").write_text(
        json.dumps(
            {
                "format_version": 1,
                "assets": [
                    {
                        "path": "stages/sample/main.png",
                        "origin": "test generated asset",
                        "license": "MIT",
                    }
                ],
            }
        ),
        encoding="utf-8",
    )

    monkeypatch.setattr("importlib.metadata.version", lambda name: "test")

    audit_repository_licenses(tmp_path)
