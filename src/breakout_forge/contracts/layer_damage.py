"""Transport-friendly results for block-layer damage processing."""

from __future__ import annotations

from dataclasses import dataclass


# {
#   Responsibility: [
#     LayerDamageResult: Report the outcome and target of one layer damage attempt.
#   ]
#   Fields: [
#     column: Board column containing the damage target.
#     row: Board row containing the damage target.
#     target_layer_id: Identifier of the targeted layer, if one was found.
#     damage_requested: Requested HP reduction.
#     damage_applied: Actual HP reduction applied to the layer.
#     hp_before: Target layer HP before damage, when available.
#     hp_after: Target layer HP after damage, when available.
#     layer_destroyed: Whether the target layer was removed.
#     cell_empty: Whether no layer remains in the cell.
#     next_layer_id: Identifier of the newly exposed layer, if any.
#     ignored_reason: Explanation when the request did not apply.
#   ]
# }
@dataclass(frozen=True, slots=True)
class LayerDamageResult:
    """Describe the outcome of applying one damage operation to a cell."""

    column: int
    row: int
    target_layer_id: str | None
    damage_requested: int
    damage_applied: int
    hp_before: int | None
    hp_after: int | None
    layer_destroyed: bool
    cell_empty: bool
    next_layer_id: str | None
    ignored_reason: str | None = None
