from pathlib import Path

from breakout_forge.data.processing.settings_processing import resolve_runtime_settings


COMMON = """{
  "format_version": 1,
  "display": {"width": 800, "height": 600, "fps": 60, "title": "Breakout Forge"},
  "gameplay": {
    "ball_speed": 360.0,
    "ball_size": 14,
    "ball_initial_direction": {"x": 1.0, "y": -1.0},
    "paddle_speed": 520.0,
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
}"""


# {
#   "責務": {
#     "_write": "親ディレクトリを作成し、UTF-8の設定ファイルを書き込む。"
#   },
#   "処理": [
#     "書き込み先の親ディレクトリを作成する。",
#     "設定内容をUTF-8で書き込む。",
#     "設定ファイルのパスを返す。"
#   ],
#   "引数": {
#     "path": "設定ファイルの書き込み先。",
#     "content": "設定ファイルに書き込むJSONデータ。"
#   },
#   "戻り値": ["Path"]
# }
def _write(path: Path, content: str) -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content, encoding="utf-8")
    return path


# {
#   "責務": {
#     "test_runtime_settings_merge_common_user_then_stage": "共通設定、ユーザー設定、ステージ設定を順にマージし、後の設定を優先して実行時設定を解決する。"
#   },
#   "処理": [
#     "表示・ゲーム進行・ステージサイズの値が重なる共通設定、ユーザー設定、ステージ設定を書く。",
#     "それらのファイルから実行時設定を解決する。",
#     "ユーザー設定の表示項目、ステージ設定のゲーム進行とステージサイズが優先され、残りの既定値が引き継がれることを確認する。"
#   ],
#   "引数": {
#     "tmp_path": "一時ファイル用にpytestが提供する一時ディレクトリ。"
#   },
#   "戻り値": []
# }
def test_runtime_settings_merge_common_user_then_stage(tmp_path: Path) -> None:
    common = _write(tmp_path / "common.json", COMMON)
    user = _write(
        tmp_path / "userdata" / "settings.json",
        """{
          "format_version": 1,
          "settings": {
            "display": {"width": 1280},
            "gameplay": {"ball_speed": 400.0}
          }
        }""",
    )
    stage = _write(
        tmp_path / "stage.json",
        """{
          "format_version": 1,
          "settings": {
            "gameplay": {"ball_speed": 500.0},
            "stage_size": {"columns": 30}
          }
        }""",
    )

    resolved = resolve_runtime_settings(
        common,
        user_path=user,
        stage_path=stage,
    )

    assert resolved.display.width == 1280
    assert resolved.display.height == 600
    assert resolved.gameplay.ball_speed == 500.0
    assert resolved.stage_size.columns == 30
    assert resolved.stage_size.rows == 15


# {
#   "責務": {
#     "test_missing_user_settings_file_is_optional": "省略可能なユーザー設定ファイルがない場合も、実行時設定を解決できることを確認する。"
#   },
#   "処理": [
#     "ユーザー設定ファイルを作らずに共通設定を書く。",
#     "存在しないユーザー設定ファイルのパスを指定して実行時設定を解決する。",
#     "共通設定の表示値とゲーム進行値が保持されることを確認する。"
#   ],
#   "引数": {
#     "tmp_path": "一時ファイル用にpytestが提供する一時ディレクトリ。"
#   },
#   "戻り値": []
# }
def test_missing_user_settings_file_is_optional(tmp_path: Path) -> None:
    common = _write(tmp_path / "common.json", COMMON)

    resolved = resolve_runtime_settings(
        common,
        user_path=tmp_path / "userdata" / "settings.json",
    )

    assert resolved.display.width == 800
    assert resolved.gameplay.ball_speed == 360.0
