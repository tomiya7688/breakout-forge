"""Discover, validate, load, and register external Python MODs."""

from __future__ import annotations

import importlib.util
import json
import logging
from pathlib import Path
from types import ModuleType
from typing import Any

from breakout_forge.contracts.mod import ModDefinition
from breakout_forge.modding.api import ModApi


# {
#   Responsibility: [ModLoadError: Raised when one MOD manifest or entry is invalid]
#   Fields: []
# }
class ModLoadError(ValueError):
    """Raised when one MOD manifest or entry is invalid."""


# {
#   Responsibility: [_read_manifest: Read and validate one MOD manifest JSON object]
#   Action: [1: read and parse UTF-8 JSON; 2: require an object root; 3: require format_version 1]
#   Param: [path: Path to mod.json.]
#   Return: [dict[str, Any]]
# }
def _read_manifest(path: Path) -> dict[str, Any]:
    try:
        raw = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise ModLoadError(f"failed to read MOD manifest: {path}") from exc
    if not isinstance(raw, dict):
        raise ModLoadError("MOD manifest root must be an object")
    if raw.get("format_version") != 1:
        raise ModLoadError("unsupported MOD format_version")
    return raw


# {
#   Responsibility: [_required_string: Read a required non-blank string from a MOD manifest]
#   Action: [1: look up the requested manifest key; 2: reject missing, non-string, or blank values; 3: return the string]
#   Param: [raw: Parsed MOD manifest. key: Required manifest field name.]
#   Return: [str]
# }
def _required_string(raw: dict[str, Any], key: str) -> str:
    value = raw.get(key)
    if not isinstance(value, str) or not value.strip():
        raise ModLoadError(f"mod.{key} must be a non-empty string")
    return value


# {
#   Responsibility: [load_mod_definition: Validate a MOD manifest and resolve its Python entry file]
#   Action: [1: read the manifest and resolve its entry path; 2: require the entry to stay inside the MOD directory and be an existing Python file; 3: build the MOD definition]
#   Param: [manifest_path: Path to the MOD manifest file.]
#   Return: [ModDefinition]
# }
def load_mod_definition(manifest_path: Path) -> ModDefinition:
    raw = _read_manifest(manifest_path)
    mod_dir = manifest_path.parent.resolve()
    entry_name = _required_string(raw, "entry")
    entry_path = (mod_dir / entry_name).resolve()
    try:
        entry_path.relative_to(mod_dir)
    except ValueError as exc:
        raise ModLoadError("mod.entry must remain inside the MOD directory") from exc
    if entry_path.suffix.lower() != ".py":
        raise ModLoadError("mod.entry must point to a .py file")
    if not entry_path.is_file():
        raise ModLoadError(f"MOD entry file not found: {entry_path}")

    return ModDefinition(
        id=_required_string(raw, "id"),
        name=_required_string(raw, "name"),
        version=_required_string(raw, "version"),
        directory=mod_dir,
        entry_path=entry_path,
    )


# {
#   Responsibility: [discover_mods: Discover and validate MOD definitions under a directory]
#   Action: [1: return an empty tuple for a missing directory; 2: require an existing path to be a directory; 3: load manifests in sorted order and reject duplicate IDs]
#   Param: [mods_dir: Directory containing one subdirectory per MOD.]
#   Return: [tuple[ModDefinition, ...]]
# }
def discover_mods(mods_dir: Path) -> tuple[ModDefinition, ...]:
    if not mods_dir.exists():
        return ()
    if not mods_dir.is_dir():
        raise ModLoadError(f"MOD path is not a directory: {mods_dir}")

    definitions: list[ModDefinition] = []
    seen_ids: set[str] = set()
    for manifest in sorted(mods_dir.glob("*/mod.json")):
        definition = load_mod_definition(manifest)
        if definition.id in seen_ids:
            raise ModLoadError(f"duplicate MOD id: {definition.id}")
        seen_ids.add(definition.id)
        definitions.append(definition)
    return tuple(definitions)


# {
#   Responsibility: [_import_mod: Import a MOD entry module under a unique module name]
#   Action: [1: create an import specification from the entry file; 2: reject missing loader metadata; 3: create and execute the module]
#   Param: [definition: Validated MOD definition naming the entry file.]
#   Return: [ModuleType]
# }
def _import_mod(definition: ModDefinition) -> ModuleType:
    module_name = f"breakout_forge_external_mod_{definition.id}"
    spec = importlib.util.spec_from_file_location(module_name, definition.entry_path)
    if spec is None or spec.loader is None:
        raise ModLoadError(f"cannot create module spec for MOD: {definition.id}")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


# {
#   Responsibility: [register_mod: Import a MOD and run its setup function inside the API registration boundary]
#   Action: [1: import the MOD module; 2: require callable setup; 3: mark registration active; 4: call setup(api); 5: always leave registration mode]
#   Param: [definition: MOD definition to register. api: API object that receives the MOD registrations.]
#   Return: [None]
# }
def register_mod(
    definition: ModDefinition,
    api: ModApi,
) -> None:
    module = _import_mod(definition)
    setup = getattr(module, "setup", None)
    if not callable(setup):
        raise ModLoadError(f"MOD {definition.id} must define callable setup(api)")
    api._enter_registration(definition.id)
    try:
        setup(api)
    finally:
        api._leave_registration()


# {
#   Responsibility: [load_and_register_mods: Discover MOD manifests, register valid MODs, and log each result]
#   Action: [1: choose the supplied logger or the module logger; 2: process manifests in sorted order; 3: reject duplicate IDs and register each MOD; 4: log successful loads and continue after logged failures]
#   Param: [mods_dir: Directory containing MOD subdirectories. api: API receiving MOD registrations. logger: Optional logger for load outcomes and exceptions.]
#   Return: [tuple[ModDefinition, ...]]
# }
def load_and_register_mods(
    mods_dir: Path,
    api: ModApi,
    logger: logging.Logger | None = None,
) -> tuple[ModDefinition, ...]:
    log = logger or logging.getLogger("breakout_forge.mods")
    if not mods_dir.exists():
        return ()

    loaded: list[ModDefinition] = []
    seen_ids: set[str] = set()
    for manifest in sorted(mods_dir.glob("*/mod.json")):
        try:
            definition = load_mod_definition(manifest)
            if definition.id in seen_ids:
                raise ModLoadError(f"duplicate MOD id: {definition.id}")
            register_mod(definition, api)
            seen_ids.add(definition.id)
            loaded.append(definition)
            log.info(
                "MOD loaded: id=%s name=%s version=%s",
                definition.id,
                definition.name,
                definition.version,
            )
        except Exception:
            log.exception("MOD load failed: %s", manifest)
    return tuple(loaded)
