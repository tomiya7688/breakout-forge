from pathlib import Path

from breakout_forge.__main__ import _stage_argument


# {
#   "責務": {
#     "test_stage_argument_expands_simple_stage_id": "単純なステージIDをステージJSONファイルのパスに解決する。"
#   },
#   "処理": [
#     "単純なステージID sampleを渡す。",
#     "stages/sample/stage.jsonへ展開されることを確認する。"
#   ],
#   "引数": {},
#   "戻り値": []
# }
def test_stage_argument_expands_simple_stage_id() -> None:
    assert _stage_argument("sample") == Path("stages") / "sample" / "stage.json"


# {
#   "責務": {
#     "test_stage_argument_keeps_explicit_json_path": "明示されたステージJSONパスをそのまま保持する。"
#   },
#   "処理": [
#     "独自のstage.jsonパスを渡す。",
#     "パスが変更されないことを確認する。"
#   ],
#   "引数": {},
#   "戻り値": []
# }
def test_stage_argument_keeps_explicit_json_path() -> None:
    path = Path("custom") / "stage.json"
    assert _stage_argument(str(path)) == path


# {
#   "責務": {
#     "test_stage_argument_keeps_path_with_separator": "ディレクトリ区切り文字を含むステージパスをそのまま保持する。"
#   },
#   "処理": [
#     "入れ子のステージパスを渡す。",
#     "パスが変更されないことを確認する。"
#   ],
#   "引数": {},
#   "戻り値": []
# }
def test_stage_argument_keeps_path_with_separator() -> None:
    path = Path("stages") / "sample" / "custom-stage"
    assert _stage_argument(str(path)) == path


# {
#   "責務": {
#     "test_stage_argument_keeps_windows_separator_path": "Windows形式の区切り文字で書かれたステージパスをそのまま保持する。"
#   },
#   "処理": [
#     "Windows形式の区切り文字を使ったステージJSONパスを渡す。",
#     "パスが変更されないことを確認する。"
#   ],
#   "引数": {},
#   "戻り値": []
# }
def test_stage_argument_keeps_windows_separator_path() -> None:
    raw = r"stages\sample\stage.json"
    assert _stage_argument(raw) == Path(raw)
