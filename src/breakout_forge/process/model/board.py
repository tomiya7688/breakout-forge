"""Pure process-layer board, cell, and block-layer domain models."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Iterable


# {
#   Responsibility: [RectValue: Framework-neutral rectangle used by process-layer models]
#   Fields: [x: Left edge in playfield coordinates. y: Top edge in playfield coordinates. width: Positive rectangle width. height: Positive rectangle height.]
# }
@dataclass(frozen=True, slots=True)
class RectValue:
    """Framework-neutral rectangle used by process-layer models."""

    x: float
    y: float
    width: float
    height: float

    # {
    #   Responsibility: [__post_init__: Require positive width and height for a rectangle.]
    #   Action: [1: reject non-positive rectangle dimensions.]
    #   Param: [self: RectValue whose width and height are validated.]
    #   Return: [None]
    # }
    def __post_init__(self) -> None:
        if self.width <= 0 or self.height <= 0:
            raise ValueError("rect width/height must be positive")


# {
#   Responsibility: [SourceRectValue: Source rectangle inside an image asset]
#   Fields: [x: Left edge in source-image pixels. y: Top edge in source-image pixels. width: Positive source-image width. height: Positive source-image height.]
# }
@dataclass(frozen=True, slots=True)
class SourceRectValue:
    """Source rectangle inside an image asset."""

    x: int
    y: int
    width: int
    height: int

    # {
    #   Responsibility: [__post_init__: Require positive source-image rectangle dimensions.]
    #   Action: [1: reject a non-positive source width or height.]
    #   Param: [self: SourceRectValue whose pixel dimensions are validated.]
    #   Return: [None]
    # }
    def __post_init__(self) -> None:
        if self.width <= 0 or self.height <= 0:
            raise ValueError("source rect width/height must be positive")


# {
#   Responsibility: [BlockLayer: One destructible/visible layer stacked inside a board cell]
#   Fields: [id: Stable identifier within the layer stack. hp: Current hit points. max_hp: Initial and maximum hit points. asset_id: Optional source image asset. source_rect: Optional crop within that image. collidable: Whether the layer can receive collisions. destructible: Whether hits reduce its hit points. visible: Whether rendering may show it. tags: Immutable labels for game rules. metadata: Extensible layer properties.]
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
    #   Responsibility: [__post_init__: Validate the layer ID and hit-point bounds.]
    #   Action: [1: require a non-empty ID; 2: require positive max_hp; 3: require hp between zero and max_hp.]
    #   Param: [self: BlockLayer being validated.]
    #   Return: [None]
    # }
    def __post_init__(self) -> None:
        if not self.id:
            raise ValueError("layer id must not be empty")
        if self.max_hp <= 0:
            raise ValueError("max_hp must be positive")
        if self.hp < 0 or self.hp > self.max_hp:
            raise ValueError("hp must be between 0 and max_hp")

    # {
    #   Responsibility: [alive: Report whether the layer still has hit points]
    #   Action: [1: compare hp with zero]
    #   Param: [self: Layer whose remaining hit points are checked.]
    #   Return: [bool]
    # }
    @property
    def alive(self) -> bool:
        return self.hp > 0


# {
#   Responsibility: [BlockCell: One logical grid cell containing an ordered stack of layers]
#   Fields: [column: Zero-based grid column. row: Zero-based grid row. rect: Cell bounds in playfield coordinates. layers: Bottom-to-top layer stack. metadata: Extensible cell properties.]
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
    #   Responsibility: [__post_init__: Require non-negative grid coordinates for the cell.]
    #   Action: [1: reject a negative column or row.]
    #   Param: [self: Board cell whose coordinates or layer stack are queried.]
    #   Return: [None]
    # }
    def __post_init__(self) -> None:
        if self.column < 0 or self.row < 0:
            raise ValueError("cell coordinates must be non-negative")

    # {
    #   Responsibility: [push_layer: Push a layer on top of the cell stack]
    #   Action: [1: Push a layer on top of the cell stack]
    #   Param: [self: Cell whose layer stack is extended. layer: Layer appended to the top of the stack.]
    #   Return: [None]
    # }
    def push_layer(self, layer: BlockLayer) -> None:
        """Push a layer on top of the cell stack."""

        self.layers.append(layer)

    # {
    #   Responsibility: [top_layer: Return the top alive layer regardless of collision/visibility flags]
    #   Action: [1: Return the top alive layer regardless of collision/visibility flags]
    #   Param: [self: Board cell whose coordinates or layer stack are queried.]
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
    #   Param: [self: Board cell whose coordinates or layer stack are queried.]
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
    #   Param: [self: Board cell whose coordinates or layer stack are queried.]
    #   Return: [BlockLayer | None]
    # }
    def top_visible_layer(self) -> BlockLayer | None:
        """Return the top alive visible layer."""

        for layer in reversed(self.layers):
            if layer.alive and layer.visible:
                return layer
        return None

    # {
    #   Responsibility: [empty: Report whether every board cell has no living layer]
    #   Action: [1: collect non-empty cells; 2: report whether the collection is empty]
    #   Param: [self: Board whose cells are checked.]
    #   Return: [bool]
    # }
    @property
    def empty(self) -> bool:
        return self.top_layer() is None


# {
#   Responsibility: [Board: Rectangular grid of BlockCell instances]
#   Fields: [columns: Number of grid columns. rows: Number of grid rows. _cells: Cells in row-major order. _by_position: Cell lookup by grid coordinates.]
# }
class Board:
    """Rectangular grid of BlockCell instances."""

    # {
    #   Responsibility: [__init__: Validate and index a complete rectangular grid of cells]
    #   Action: [1: require positive dimensions; 2: verify the cell count and every unique in-range coordinate; 3: build the coordinate lookup]
    #   Param: [self: Board being initialized. columns: Number of grid columns. rows: Number of grid rows. cells: Row-major cell collection that must cover the grid exactly.]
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

    # {
    #   Responsibility: [create_grid: Create a rectangular board with evenly spaced cell bounds]
    #   Action: [1: require positive cell dimensions; 2: compute each cell rectangle from the origin and grid coordinate; 3: construct a validated Board]
    #   Param: [cls: Board class used to construct the result. columns: Number of grid columns. rows: Number of grid rows. origin_x: Left coordinate of the first cell. origin_y: Top coordinate of the first cell. cell_width: Width of each cell. cell_height: Height of each cell.]
    #   Return: [Board]
    # }
    @classmethod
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
    #   Responsibility: [cell_at: Return the cell at one grid coordinate]
    #   Action: [1: look up the coordinate in the board index; 2: raise IndexError when the coordinate is outside the board]
    #   Param: [self: Board containing the cell. column: Zero-based column to find. row: Zero-based row to find.]
    #   Return: [BlockCell]
    # }
    def cell_at(self, column: int, row: int) -> BlockCell:
        try:
            return self._by_position[(column, row)]
        except KeyError as exc:
            raise IndexError("cell coordinate outside board") from exc

    # {
    #   Responsibility: [cells: Return all board cells in row-major order]
    #   Action: [1: expose the stored cell sequence as an immutable tuple]
    #   Param: [self: Board whose cells are returned.]
    #   Return: [tuple[BlockCell, ...]]
    # }
    def cells(self) -> tuple[BlockCell, ...]:
        return tuple(self._cells)

    # {
    #   Responsibility: [non_empty_cells: Return cells that contain at least one living layer]
    #   Action: [1: filter the board cells by the empty property; 2: return the remaining cells as a tuple]
    #   Param: [self: Board whose occupied cells are returned.]
    #   Return: [tuple[BlockCell, ...]]
    # }
    def non_empty_cells(self) -> tuple[BlockCell, ...]:
        return tuple(cell for cell in self._cells if not cell.empty)

    # {
    #   Responsibility: [empty: Report whether every board cell has no living layer]
    #   Action: [1: collect non-empty cells; 2: report whether the collection is empty]
    #   Param: [self: Board whose cells are checked.]
    #   Return: [bool]
    # }
    @property
    def empty(self) -> bool:
        return not self.non_empty_cells()

    # {
    #   "責務": {
    #     "has_destructible_target": "ボールで破壊できる最前面の衝突可能レイヤーが残っているか返す。"
    #   },
    #   "処理": [
    #     "全セルの最前面の衝突可能レイヤーを確認する。",
    #     "破壊可能なレイヤーが1つでもあればTrueを返す。",
    #     "破壊不能ブロックや非衝突の装飾レイヤーしか残っていなければFalseを返す。"
    #   ],
    #   "引数": {},
    #   "戻り値": ["bool"]
    # }
    @property
    def has_destructible_target(self) -> bool:
        for cell in self._cells:
            target = cell.top_collidable_layer()
            if target is not None and target.destructible:
                return True
        return False
