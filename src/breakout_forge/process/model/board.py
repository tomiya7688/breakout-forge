"""Pure process-layer board, cell, and block-layer domain models."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Iterable


# {
#   Responsibility: [RectValue: Framework-neutral rectangle used by process-layer models]
#   Fields: [x: Stored model value. y: Stored model value. width: Stored model value. height: Stored model value.]
# }
@dataclass(frozen=True, slots=True)
class RectValue:
    """Framework-neutral rectangle used by process-layer models."""

    x: float
    y: float
    width: float
    height: float

    # {
    #   Responsibility: [__post_init__: Handle post init.]
    #   Action: [1: Handle post init.]
    #   Param: [[]]
    #   Return: [None]
    # }
    def __post_init__(self) -> None:
        if self.width <= 0 or self.height <= 0:
            raise ValueError("rect width/height must be positive")


# {
#   Responsibility: [SourceRectValue: Source rectangle inside an image asset]
#   Fields: [x: Stored model value. y: Stored model value. width: Stored model value. height: Stored model value.]
# }
@dataclass(frozen=True, slots=True)
class SourceRectValue:
    """Source rectangle inside an image asset."""

    x: int
    y: int
    width: int
    height: int

    # {
    #   Responsibility: [__post_init__: Handle post init.]
    #   Action: [1: Handle post init.]
    #   Param: [[]]
    #   Return: [None]
    # }
    def __post_init__(self) -> None:
        if self.width <= 0 or self.height <= 0:
            raise ValueError("source rect width/height must be positive")


# {
#   Responsibility: [BlockLayer: One destructible/visible layer stacked inside a board cell]
#   Fields: [id: Stored model value. hp: Stored model value. max_hp: Stored model value. asset_id: Stored model value. source_rect: Stored model value. collidable: Stored model value. destructible: Stored model value. visible: Stored model value. tags: Stored model value. metadata: Stored model value.]
# }
@dataclass(slots=True)
class BlockLayer:
    """One destructible/visible layer stacked inside a board cell."""

    id: str
    hp: int = 1
    max_hp: int = 1
    asset_id: str | None = None
    source_rect: SourceRectValue | None = None
    collidable: bool = True
    destructible: bool = True
    visible: bool = True
    tags: frozenset[str] = field(default_factory=frozenset)
    metadata: dict[str, Any] = field(default_factory=dict)

    # {
    #   Responsibility: [__post_init__: Handle post init.]
    #   Action: [1: Handle post init.]
    #   Param: [[]]
    #   Return: [None]
    # }
    def __post_init__(self) -> None:
        if not self.id:
            raise ValueError("layer id must not be empty")
        if self.max_hp <= 0:
            raise ValueError("max_hp must be positive")
        if self.hp < 0 or self.hp > self.max_hp:
            raise ValueError("hp must be between 0 and max_hp")

    @property
    # {
    #   Responsibility: [alive: Handle alive.]
    #   Action: [1: Handle alive.]
    #   Param: [[]]
    #   Return: [bool]
    # }
    def alive(self) -> bool:
        return self.hp > 0


# {
#   Responsibility: [BlockCell: One logical grid cell containing an ordered stack of layers]
#   Fields: [column: Stored model value. row: Stored model value. rect: Stored model value. layers: Stored model value. metadata: Stored model value.]
# }
@dataclass(slots=True)
class BlockCell:
    """One logical grid cell containing an ordered stack of layers."""

    column: int
    row: int
    rect: RectValue
    layers: list[BlockLayer] = field(default_factory=list)
    metadata: dict[str, Any] = field(default_factory=dict)

    # {
    #   Responsibility: [__post_init__: Handle post init.]
    #   Action: [1: Handle post init.]
    #   Param: [[]]
    #   Return: [None]
    # }
    def __post_init__(self) -> None:
        if self.column < 0 or self.row < 0:
            raise ValueError("cell coordinates must be non-negative")

    # {
    #   Responsibility: [push_layer: Push a layer on top of the cell stack]
    #   Action: [1: Push a layer on top of the cell stack]
    #   Param: [layer: Input layer.]
    #   Return: [None]
    # }
    def push_layer(self, layer: BlockLayer) -> None:
        """Push a layer on top of the cell stack."""

        self.layers.append(layer)

    # {
    #   Responsibility: [top_layer: Return the top alive layer regardless of collision/visibility flags]
    #   Action: [1: Return the top alive layer regardless of collision/visibility flags]
    #   Param: [[]]
    #   Return: [BlockLayer | None]
    # }
    def top_layer(self) -> BlockLayer | None:
        """Return the top alive layer regardless of collision/visibility flags."""

        for layer in reversed(self.layers):
            if layer.alive:
                return layer
        return None

    # {
    #   Responsibility: [top_collidable_layer: Return the top alive collidable layer]
    #   Action: [1: Return the top alive collidable layer]
    #   Param: [[]]
    #   Return: [BlockLayer | None]
    # }
    def top_collidable_layer(self) -> BlockLayer | None:
        """Return the top alive collidable layer."""

        for layer in reversed(self.layers):
            if layer.alive and layer.collidable:
                return layer
        return None

    # {
    #   Responsibility: [top_visible_layer: Return the top alive visible layer]
    #   Action: [1: Return the top alive visible layer]
    #   Param: [[]]
    #   Return: [BlockLayer | None]
    # }
    def top_visible_layer(self) -> BlockLayer | None:
        """Return the top alive visible layer."""

        for layer in reversed(self.layers):
            if layer.alive and layer.visible:
                return layer
        return None

    @property
    # {
    #   Responsibility: [empty: Handle empty.]
    #   Action: [1: Handle empty.]
    #   Param: [[]]
    #   Return: [bool]
    # }
    def empty(self) -> bool:
        return self.top_layer() is None


# {
#   Responsibility: [Board: Rectangular grid of BlockCell instances]
#   Fields: [[]]
# }
class Board:
    """Rectangular grid of BlockCell instances."""

    # {
    #   Responsibility: [__init__: Handle init.]
    #   Action: [1: Handle init.]
    #   Param: [columns: Input columns. rows: Input rows. cells: Input cells.]
    #   Return: [None]
    # }
    def __init__(self, columns: int, rows: int, cells: Iterable[BlockCell]) -> None:
        if columns <= 0 or rows <= 0:
            raise ValueError("board columns/rows must be positive")

        self.columns = columns
        self.rows = rows
        self._cells = list(cells)
        if len(self._cells) != columns * rows:
            raise ValueError("cell count must match board dimensions")

        seen: set[tuple[int, int]] = set()
        for cell in self._cells:
            key = (cell.column, cell.row)
            if not (0 <= cell.column < columns and 0 <= cell.row < rows):
                raise ValueError("cell coordinate outside board")
            if key in seen:
                raise ValueError("duplicate cell coordinate")
            seen.add(key)

        if len(seen) != columns * rows:
            raise ValueError("board must contain every grid coordinate")

        self._by_position = {(cell.column, cell.row): cell for cell in self._cells}

    @classmethod
    # {
    #   Responsibility: [create_grid: Handle create grid.]
    #   Action: [1: Handle create grid.]
    #   Param: [columns: Input columns. rows: Input rows. origin_x: Input origin x. origin_y: Input origin y. cell_width: Input cell width. cell_height: Input cell height.]
    #   Return: ['Board']
    # }
    def create_grid(
        cls,
        *,
        columns: int,
        rows: int,
        origin_x: float,
        origin_y: float,
        cell_width: float,
        cell_height: float,
    ) -> "Board":
        if cell_width <= 0 or cell_height <= 0:
            raise ValueError("cell width/height must be positive")

        cells = [
            BlockCell(
                column=column,
                row=row,
                rect=RectValue(
                    x=origin_x + column * cell_width,
                    y=origin_y + row * cell_height,
                    width=cell_width,
                    height=cell_height,
                ),
            )
            for row in range(rows)
            for column in range(columns)
        ]
        return cls(columns, rows, cells)

    # {
    #   Responsibility: [cell_at: Handle cell at.]
    #   Action: [1: Handle cell at.]
    #   Param: [column: Input column. row: Input row.]
    #   Return: [BlockCell]
    # }
    def cell_at(self, column: int, row: int) -> BlockCell:
        try:
            return self._by_position[(column, row)]
        except KeyError as exc:
            raise IndexError("cell coordinate outside board") from exc

    # {
    #   Responsibility: [cells: Handle cells.]
    #   Action: [1: Handle cells.]
    #   Param: [[]]
    #   Return: [tuple[BlockCell, ...]]
    # }
    def cells(self) -> tuple[BlockCell, ...]:
        return tuple(self._cells)

    # {
    #   Responsibility: [non_empty_cells: Handle non empty cells.]
    #   Action: [1: Handle non empty cells.]
    #   Param: [[]]
    #   Return: [tuple[BlockCell, ...]]
    # }
    def non_empty_cells(self) -> tuple[BlockCell, ...]:
        return tuple(cell for cell in self._cells if not cell.empty)

    @property
    # {
    #   Responsibility: [empty: Handle empty.]
    #   Action: [1: Handle empty.]
    #   Param: [[]]
    #   Return: [bool]
    # }
    def empty(self) -> bool:
        return not self.non_empty_cells()
