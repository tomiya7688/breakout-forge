"""Prepared image assets shared across Data, Process, and UI boundaries."""

from __future__ import annotations

from dataclasses import dataclass


# {
#   Responsibility: [
#     PreparedImageAsset: Carry a decoded and partitioned image between layers.
#   ]
#   Fields: [
#     id: Stable identifier shared by prepared image and visible block snapshots.
#     width: Decoded image width in pixels.
#     height: Decoded image height in pixels.
#     rgba: Decoded pixels in row-major RGBA byte order.
#     active_tiles: Image tile coordinates that contain visible foreground.
#   ]
# }
@dataclass(frozen=True, slots=True)
class PreparedImageAsset:
    id: str
    width: int
    height: int
    rgba: bytes
    active_tiles: frozenset[tuple[int, int]]
