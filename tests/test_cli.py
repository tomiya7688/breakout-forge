from pathlib import Path

from breakout_forge.__main__ import _stage_argument


# {
#   "Responsibility": {
#     "test_stage_argument_expands_simple_stage_id": "Resolve a simple stage ID to its stage JSON file."
#   },
#   "Action": [
#     "Pass the simple stage ID sample.",
#     "Verify that it expands to stages/sample/stage.json."
#   ],
#   "Param": {},
#   "Returns": []
# }
def test_stage_argument_expands_simple_stage_id() -> None:
    assert _stage_argument("sample") == Path("stages") / "sample" / "stage.json"


# {
#   "Responsibility": {
#     "test_stage_argument_keeps_explicit_json_path": "Preserve an explicit stage JSON path."
#   },
#   "Action": [
#     "Pass a custom stage.json path.",
#     "Verify that the path is unchanged."
#   ],
#   "Param": {},
#   "Returns": []
# }
def test_stage_argument_keeps_explicit_json_path() -> None:
    path = Path("custom") / "stage.json"
    assert _stage_argument(str(path)) == path


# {
#   "Responsibility": {
#     "test_stage_argument_keeps_path_with_separator": "Preserve a stage path containing a directory separator."
#   },
#   "Action": [
#     "Pass a nested stage path.",
#     "Verify that the path is unchanged."
#   ],
#   "Param": {},
#   "Returns": []
# }
def test_stage_argument_keeps_path_with_separator() -> None:
    path = Path("stages") / "sample" / "custom-stage"
    assert _stage_argument(str(path)) == path


# {
#   "Responsibility": {
#     "test_stage_argument_keeps_windows_separator_path": "Preserve a stage path written with Windows separators."
#   },
#   "Action": [
#     "Pass a Windows-style stage JSON path.",
#     "Verify that the path is unchanged."
#   ],
#   "Param": {},
#   "Returns": []
# }
def test_stage_argument_keeps_windows_separator_path() -> None:
    raw = r"stages\sample\stage.json"
    assert _stage_argument(raw) == Path(raw)
