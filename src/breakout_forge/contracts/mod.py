"""Resolved Python MOD definitions."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path


# {
#   Responsibility: [
#     ModDefinition: Describe a validated Python MOD and its entry point.
#   ]
#   Fields: [
#     id: Stable MOD identifier.
#     name: User-facing MOD name.
#     version: MOD version string from its manifest.
#     directory: Resolved directory containing MOD files.
#     entry_path: Resolved Python entry file loaded for this MOD.
#   ]
# }
@dataclass(frozen=True, slots=True)
class ModDefinition:
    id: str
    name: str
    version: str
    directory: Path
    entry_path: Path
