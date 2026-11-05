from pathlib import Path

from breakout_forge.contracts.mod_event import ModEvent, ModEventName
from breakout_forge.data.processing.mod_processing import (
    load_and_register_mods,
    load_mod_definition,
)
from breakout_forge.modding.api import ModApi


# {
#   "Responsibility": {
#     "_write": "Create a MOD fixture file and its parent directories."
#   },
#   "Action": [
#     "Create the destination parent directory.",
#     "Write manifest or Python content to the file.",
#     "Return the fixture path."
#   ],
#   "Param": {
#     "path": "Destination path for the MOD fixture file.",
#     "text": "Source or manifest content written to the fixture."
#   },
#   "Returns": ["Path"]
# }
def _write(path: Path, text: str) -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")
    return path


# {
#   "Responsibility": {
#     "test_mod_manifest_and_entry_are_loaded": "Verify manifest metadata and entry paths are resolved."
#   },
#   "Action": [
#     "Create a MOD manifest and entry script in an isolated temporary directory.",
#     "Load the MOD definition from its manifest.",
#     "Assert the MOD id and resolved entry path."
#   ],
#   "Param": {
#     "tmp_path": "Pytest-provided isolated directory for this test's temporary files."
#   },
#   "Returns": []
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
#   "Responsibility": {
#     "test_mod_can_subscribe_to_multiple_events": "Verify one MOD can subscribe to more than one event."
#   },
#   "Action": [
#     "Create a MOD manifest and entry script that subscribe to two events.",
#     "Load and register the MOD with a ModApi.",
#     "Assert the MOD is loaded and emit both subscribed events."
#   ],
#   "Param": {
#     "tmp_path": "Pytest-provided isolated directory for this test's temporary files."
#   },
#   "Returns": []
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
#   "Responsibility": {
#     "test_handler_exception_does_not_stop_other_mod_handlers": "Verify a failed handler does not prevent later handlers from running."
#   },
#   "Action": [
#     "Register a handler that raises an exception and a handler that records its event.",
#     "Emit the event for both handlers.",
#     "Assert the later handler received the event."
#   ],
#   "Param": {},
#   "Returns": []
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
#   "Responsibility": {
#     "test_entry_cannot_escape_mod_directory": "Verify an entry path cannot escape its MOD folder."
#   },
#   "Action": [
#     "Create a MOD manifest whose entry path points outside its directory.",
#     "Attempt to load the MOD definition.",
#     "Assert the path escape is rejected with a ValueError."
#   ],
#   "Param": {
#     "tmp_path": "Pytest-provided isolated directory for this test's temporary files."
#   },
#   "Returns": []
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
