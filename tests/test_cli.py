from pathlib import Path

from breakout_forge.__main__ import _stage_argument


# {
#   Responsibility: [test_stage_argument_expands_simple_stage_id: Verify that stage argument expands simple stage id.]
#   Action: [1: Verify that stage argument expands simple stage id.]
#   Param: [[]]
#   Return: [None]
# }
def test_stage_argument_expands_simple_stage_id() -> None:
    assert _stage_argument("sample") == Path("stages") / "sample" / "stage.json"


# {
#   Responsibility: [test_stage_argument_keeps_explicit_json_path: Verify that stage argument keeps explicit json path.]
#   Action: [1: Verify that stage argument keeps explicit json path.]
#   Param: [[]]
#   Return: [None]
# }
def test_stage_argument_keeps_explicit_json_path() -> None:
    path = Path("custom") / "stage.json"
    assert _stage_argument(str(path)) == path


# {
#   Responsibility: [test_stage_argument_keeps_path_with_separator: Verify that stage argument keeps path with separator.]
#   Action: [1: Verify that stage argument keeps path with separator.]
#   Param: [[]]
#   Return: [None]
# }
def test_stage_argument_keeps_path_with_separator() -> None:
    path = Path("stages") / "sample" / "custom-stage"
    assert _stage_argument(str(path)) == path


# {
#   Responsibility: [test_stage_argument_keeps_windows_separator_path: Verify that stage argument keeps windows separator path.]
#   Action: [1: Verify that stage argument keeps windows separator path.]
#   Param: [[]]
#   Return: [None]
# }
def test_stage_argument_keeps_windows_separator_path() -> None:
    raw = r"stages\sample\stage.json"
    assert _stage_argument(raw) == Path(raw)
