from pathlib import Path

import pytest

from scripts.validate_data import validate_repository_data


# {
#   "責務": {
#     "test_repository_data_validation_accepts_minimal_valid_layout": "サンプルステージを含む最小限の有効なプロジェクト構成を受け入れる。"
#   },
#   "処理": [
#     "config、stages/plain、modsディレクトリを作成する。",
#     "有効な共通設定とplainステージのマニフェストを書き込む。",
#     "リポジトリデータの検証が例外なく完了することを確認する。"
#   ],
#   "引数": {
#     "tmp_path": "一時データ用にpytestが提供する一時ディレクトリ。"
#   },
#   "戻り値": []
# }
def test_repository_data_validation_accepts_minimal_valid_layout(tmp_path: Path) -> None:
    (tmp_path / "config").mkdir()
    (tmp_path / "stages" / "plain").mkdir(parents=True)
    (tmp_path / "mods").mkdir()
    (tmp_path / "config" / "common.json").write_text(
        """{
          "format_version": 1,
          "display": {"width": 800, "height": 600, "fps": 60, "title": "Test"},
          "gameplay": {
            "ball_speed": 360,
            "ball_size": 14,
            "ball_initial_direction": {"x": 1, "y": -1},
            "paddle_speed": 520,
            "paddle_size": {"width": 120, "height": 18},
            "paddle_bottom_margin": 36,
            "ball_paddle_gap": 4
          },
          "stage_size": {"columns": 20, "rows": 15},
          "standard_stage": {
            "left_margin": 40, "right_margin": 40, "top_margin": 60,
            "block_area_height": 240, "gap_x": 2, "gap_y": 2,
            "block_hp": 1, "score_per_layer": 100
          },
          "break_image": {
            "split": {"columns": 20, "rows": 15},
            "load_mode": "keep_background",
            "background_tolerance": 16
          },
          "playfield": {"width": 800, "height": 600, "fit": "contain"},
          "appearance": {
            "background_rgb": [16, 18, 24],
            "block_rgb": [110, 170, 230],
            "paddle_rgb": [230, 230, 230],
            "ball_rgb": [230, 230, 230],
            "text_rgb": [230, 230, 230],
            "overlay_font_size": 36,
            "score_font_size": 28
          }
        }""",
        encoding="utf-8",
    )
    (tmp_path / "stages" / "plain" / "stage.json").write_text(
        '{"format_version":1,"id":"plain","name":"Plain"}',
        encoding="utf-8",
    )

    validate_repository_data(tmp_path)


# {
#   "責務": {
#     "_write_common": "有効な共通設定を書き込み、データ検証テスト用のmodsディレクトリを作成する。"
#   },
#   "処理": [
#     "必要に応じてconfigディレクトリを作成する。",
#     "画像分割を2列1行にした有効な共通設定を書き込む。",
#     "必要に応じてmodsディレクトリを作成する。"
#   ],
#   "引数": {
#     "root": "データ検証テスト用ファイルを置く一時リポジトリのルート。"
#   },
#   "戻り値": []
# }
def _write_common(root: Path) -> None:
    (root / "config").mkdir(parents=True, exist_ok=True)
    (root / "config" / "common.json").write_text(
        """{
          "format_version": 1,
          "display": {"width": 800, "height": 600, "fps": 60, "title": "Test"},
          "gameplay": {
            "ball_speed": 360,
            "ball_size": 14,
            "ball_initial_direction": {"x": 1, "y": -1},
            "paddle_speed": 520,
            "paddle_size": {"width": 120, "height": 18},
            "paddle_bottom_margin": 36,
            "ball_paddle_gap": 4
          },
          "stage_size": {"columns": 20, "rows": 15},
          "standard_stage": {
            "left_margin": 40, "right_margin": 40, "top_margin": 60,
            "block_area_height": 240, "gap_x": 2, "gap_y": 2,
            "block_hp": 1, "score_per_layer": 100
          },
          "break_image": {
            "split": {"columns": 2, "rows": 1},
            "load_mode": "keep_background",
            "background_tolerance": 16
          },
          "playfield": {"width": 800, "height": 600, "fit": "contain"},
          "appearance": {
            "background_rgb": [16, 18, 24],
            "block_rgb": [110, 170, 230],
            "paddle_rgb": [230, 230, 230],
            "ball_rgb": [230, 230, 230],
            "text_rgb": [230, 230, 230],
            "overlay_font_size": 36,
            "score_font_size": 28
          }
        }""",
        encoding="utf-8",
    )
    (root / "mods").mkdir(parents=True, exist_ok=True)


# {
#   "責務": {
#     "test_data_validation_rejects_missing_stage_image": "存在しない画像ファイルを参照するステージを拒否する。"
#   },
#   "処理": [
#     "共通設定とmissing.pngを参照するステージマニフェストを書き込む。",
#     "存在しない画像に対してリポジトリデータ検証がFileNotFoundErrorを送出することを確認する。"
#   ],
#   "引数": {
#     "tmp_path": "一時データ用にpytestが提供する一時ディレクトリ。"
#   },
#   "戻り値": []
# }
def test_data_validation_rejects_missing_stage_image(tmp_path: Path) -> None:
    _write_common(tmp_path)
    stage = tmp_path / "stages" / "missing"
    stage.mkdir(parents=True)
    (stage / "stage.json").write_text(
        """{
          "format_version": 1,
          "id": "missing",
          "name": "Missing",
          "layers": [{"id": "main", "image": "missing.png"}]
        }""",
        encoding="utf-8",
    )

    with pytest.raises(FileNotFoundError, match="stage image not found"):
        validate_repository_data(tmp_path)


# {
#   "責務": {
#     "test_data_validation_rejects_corrupt_stage_image": "デコードできないステージ画像ファイルを拒否する。"
#   },
#   "処理": [
#     "共通設定とmain.pngを参照するステージマニフェストを書き込む。",
#     "main.pngにPNG形式ではないバイト列を書き込む。",
#     "画像の読み込みに失敗したとき、リポジトリデータ検証がValueErrorを送出することを確認する。"
#   ],
#   "引数": {
#     "tmp_path": "一時データ用にpytestが提供する一時ディレクトリ。"
#   },
#   "戻り値": []
# }
def test_data_validation_rejects_corrupt_stage_image(tmp_path: Path) -> None:
    _write_common(tmp_path)
    stage = tmp_path / "stages" / "corrupt"
    stage.mkdir(parents=True)
    (stage / "stage.json").write_text(
        """{
          "format_version": 1,
          "id": "corrupt",
          "name": "Corrupt",
          "layers": [{"id": "main", "image": "main.png"}]
        }""",
        encoding="utf-8",
    )
    (stage / "main.png").write_bytes(b"not-a-png")

    with pytest.raises(ValueError, match="failed to load image"):
        validate_repository_data(tmp_path)


# {
#   "責務": {
#     "test_data_validation_rejects_mod_that_fails_setup": "setup関数が例外を送出するリポジトリMODを拒否する。"
#   },
#   "処理": [
#     "共通設定とsetupエントリーポイントを持つMODマニフェストを書き込む。",
#     "RuntimeErrorを送出するsetup関数を書き込む。",
#     "MODのsetupに失敗したとき、リポジトリデータ検証がRuntimeErrorを送出することを確認する。"
#   ],
#   "引数": {
#     "tmp_path": "一時データ用にpytestが提供する一時ディレクトリ。"
#   },
#   "戻り値": []
# }
def test_data_validation_rejects_mod_that_fails_setup(tmp_path: Path) -> None:
    _write_common(tmp_path)
    stages = tmp_path / "stages"
    stages.mkdir(parents=True)
    mod = tmp_path / "mods" / "broken"
    mod.mkdir(parents=True)
    (mod / "mod.json").write_text(
        '{"format_version":1,"id":"broken","name":"Broken","version":"1.0","entry":"main.py"}',
        encoding="utf-8",
    )
    (mod / "main.py").write_text(
        "def setup(api):\n    raise RuntimeError('broken setup')\n",
        encoding="utf-8",
    )

    with pytest.raises(RuntimeError, match="failed to import or register"):
        validate_repository_data(tmp_path)
