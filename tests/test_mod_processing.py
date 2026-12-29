from pathlib import Path

from breakout_forge.contracts.mod_event import ModEvent, ModEventName
from breakout_forge.data.processing.mod_processing import (
    load_and_register_mods,
    load_mod_definition,
)
from breakout_forge.modding.api import ModApi


# {
#   "責務": {
#     "_write": "MOD用のテストファイルと親ディレクトリを作成する。"
#   },
#   "処理": [
#     "保存先の親ディレクトリを作成する。",
#     "マニフェストまたはPythonの内容をファイルに書き込む。",
#     "テストファイルのパスを返す。"
#   ],
#   "引数": {
#     "path": "MOD用テストファイルの保存先パス。",
#     "text": "テストファイルに書き込むソースまたはマニフェストの内容。"
#   },
#   "戻り値": ["Path"]
# }
def _write(path: Path, text: str) -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")
    return path


# {
#   "責務": {
#     "test_mod_manifest_and_entry_are_loaded": "マニフェストのメタデータとエントリーパスが解決されることを確認する。"
#   },
#   "処理": [
#     "分離された一時ディレクトリにMODのマニフェストとエントリースクリプトを作成する。",
#     "マニフェストからMOD定義を読み込む。",
#     "MOD IDと解決済みのエントリーパスを検証する。"
#   ],
#   "引数": {
#     "tmp_path": "このテスト用の一時ファイルを置く、pytestが用意した分離ディレクトリ。"
#   },
#   "戻り値": []
# }
def test_mod_manifest_and_entry_are_loaded(tmp_path: Path) -> None:
    manifest = _write(
        tmp_path / "mods" / "one" / "mod.json",
        '{"format_version":1,"id":"one","name":"One","version":"1.0","entry":"main.py"}',
    )
    _write(manifest.parent / "main.py", "def setup(api):\n    pass\n")

    definition = load_mod_definition(manifest)

    assert definition.id == "one"
    assert definition.entry_path == (manifest.parent / "main.py").resolve()


# {
#   "責務": {
#     "test_mod_can_subscribe_to_multiple_events": "1つのMODが複数のイベントを購読できることを確認する。"
#   },
#   "処理": [
#     "2つのイベントを購読するMODのマニフェストとエントリースクリプトを作成する。",
#     "ModApiを使ってMODを読み込み、登録する。",
#     "MODが読み込まれたことを検証し、購読した両方のイベントを発行する。"
#   ],
#   "引数": {
#     "tmp_path": "このテスト用の一時ファイルを置く、pytestが用意した分離ディレクトリ。"
#   },
#   "戻り値": []
# }
def test_mod_can_subscribe_to_multiple_events(tmp_path: Path) -> None:
    mod_dir = tmp_path / "mods" / "one"
    _write(
        mod_dir / "mod.json",
        '{"format_version":1,"id":"one","name":"One","version":"1.0","entry":"main.py"}',
    )
    _write(
        mod_dir / "main.py",
        "events=[]\n"
        "def setup(api):\n"
        "    api.subscribe('on_game_start', lambda event: events.append(event.name.value))\n"
        "    api.subscribe('on_layer_destroyed', lambda event: events.append(event.name.value))\n",
    )
    api = ModApi()

    loaded = load_and_register_mods(tmp_path / "mods", api)
    assert [item.id for item in loaded] == ["one"]

    api.emit(ModEvent(ModEventName.GAME_START, {}))
    api.emit(ModEvent(ModEventName.LAYER_DESTROYED, {"layer_id": "x"}))


# {
#   "責務": {
#     "test_handler_exception_does_not_stop_other_mod_handlers": "ハンドラーが失敗しても後続のハンドラーが実行されることを確認する。"
#   },
#   "処理": [
#     "例外を発生させるハンドラーと、イベントを記録するハンドラーを登録する。",
#     "両方のハンドラーに対してイベントを発行する。",
#     "後続のハンドラーがイベントを受け取ったことを検証する。"
#   ],
#   "引数": {},
#   "戻り値": []
# }
def test_handler_exception_does_not_stop_other_mod_handlers() -> None:
    received: list[str] = []
    api = ModApi()

    api._enter_registration("bad")
    api.subscribe("on_game_start", lambda event: (_ for _ in ()).throw(RuntimeError("boom")))
    api._leave_registration()

    api._enter_registration("good")
    api.subscribe("on_game_start", lambda event: received.append(event.name.value))
    api._leave_registration()

    api.emit(ModEvent(ModEventName.GAME_START, {}))

    assert received == ["on_game_start"]


# {
#   "責務": {
#     "test_entry_cannot_escape_mod_directory": "エントリーパスがMODのディレクトリ外を指せないことを確認する。"
#   },
#   "処理": [
#     "エントリーパスがMODのディレクトリ外を指すマニフェストを作成する。",
#     "MOD定義の読み込みを試みる。",
#     "パスの逸脱がValueErrorで拒否されることを検証する。"
#   ],
#   "引数": {
#     "tmp_path": "このテスト用の一時ファイルを置く、pytestが用意した分離ディレクトリ。"
#   },
#   "戻り値": []
# }
def test_entry_cannot_escape_mod_directory(tmp_path: Path) -> None:
    manifest = _write(
        tmp_path / "mods" / "one" / "mod.json",
        '{"format_version":1,"id":"one","name":"One","version":"1.0","entry":"../outside.py"}',
    )
    _write(manifest.parent.parent / "outside.py", "def setup(api):\n    pass\n")

    try:
        load_mod_definition(manifest)
    except ValueError as exc:
        assert "inside the MOD directory" in str(exc)
    else:
        raise AssertionError("entry path escape must be rejected")
