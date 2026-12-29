"""Process-layer runtime for destructible single or layered image stages."""

from __future__ import annotations

from breakout_forge.contracts.gameplay import (
    BlockSnapshot,
    RectSnapshot,
    SourceRectSnapshot,
)
from breakout_forge.contracts.image_asset import PreparedImageAsset
from breakout_forge.contracts.settings import PlayfieldSettings, StandardStageSettings
from breakout_forge.contracts.stage import ResolvedStageDefinition, StageLayerDefinition
from breakout_forge.process.model.board import (
    BlockCell,
    BlockLayer,
    Board,
    RectValue,
    SourceRectValue,
)
from breakout_forge.process.processing.collision import BoardCollisionResult


# {
#   Responsibility: [ImageStageProcessing: Build a destructible Board from one or more prepared source images]
#   Fields: [_stage: Resolved stage metadata and settings. _layers: Image-backed stage layers in stack order. _assets: Prepared images keyed by layer id. _playfield: Playfield dimensions and fit policy. _target_area: Standard-stage margins used for image placement. _destination: Shared destination rectangle for stage cells. _score: Points earned from destroyed layers. _board: Current cell grid and layer stacks.]
# }
class ImageStageProcessing:
    """Build a destructible Board from one or more prepared source images.

    stage.layers are interpreted bottom-to-top. Every image layer uses its own
    source-image dimensions and source rects, while all layers at the same
    (column, row) share one destination Cell.
    """

    # {
    #   Responsibility: [__init__: Validate image-layer assets and build the initial layered image board]
    #   Action: [1: require at least one layer and a unique prepared asset for each layer; 2: require matching image aspect ratios; 3: compute the destination rectangle; 4: build the initial board]
    #   Param: [self: Image-stage processor being initialized. stage: Resolved stage settings and metadata. layers: Image-backed layers in bottom-to-top order. assets: Prepared pixel assets keyed by layer ID. playfield: Playfield dimensions and fit settings. target_area: Margins and block-area height for stage placement.]
    #   Return: [None]
    # }
    def __init__(
        self,
        stage: ResolvedStageDefinition,
        layers: tuple[StageLayerDefinition, ...],
        assets: tuple[PreparedImageAsset, ...],
        playfield: PlayfieldSettings,
        target_area: StandardStageSettings,
    ) -> None:
        if not layers:
            raise ValueError("image stage requires at least one image layer")
        asset_by_id = {asset.id: asset for asset in assets}
        if len(asset_by_id) != len(assets):
            raise ValueError("prepared image asset ids must be unique")
        for layer in layers:
            if layer.id not in asset_by_id:
                raise ValueError(f"missing prepared asset for image layer: {layer.id}")

        reference = asset_by_id[layers[0].id]
        for layer in layers[1:]:
            asset = asset_by_id[layer.id]
            if asset.width * reference.height != reference.width * asset.height:
                raise ValueError(
                    "layered image assets may differ in resolution but must share one aspect ratio"
                )

        self._stage = stage
        self._layers = layers
        self._assets = asset_by_id
        self._playfield = playfield
        self._target_area = target_area
        self._destination = self._destination_rect_for(reference)
        self._score = 0
        self._board: Board
        self.reset()

    # {
    #   Responsibility: [board: Return the current image-stage board]
    #   Action: [1: expose the generated grid and stacked layers]
    #   Param: [self: Image-stage processor queried for its board.]
    #   Return: [Board]
    # }
    @property
    def board(self) -> Board:
        return self._board

    # {
    #   Responsibility: [score: Return points earned from destroyed image layers]
    #   Action: [1: expose the accumulated stage score]
    #   Param: [self: Image-stage processor queried for its score.]
    #   Return: [int]
    # }
    @property
    def score(self) -> int:
        return self._score

    # {
    #   Responsibility: [_available_rect: Compute the playfield rectangle available for image-stage placement]
    #   Action: [1: subtract horizontal margins from playfield width; 2: use the configured block-area height; 3: reject non-positive dimensions; 4: return the placement bounds]
    #   Param: [self: Processor providing playfield and target-area settings.]
    #   Return: [RectValue]
    # }
    def _available_rect(self) -> RectValue:
        width = float(
            self._playfield.width
            - self._target_area.left_margin
            - self._target_area.right_margin
        )
        height = float(self._target_area.block_area_height)
        if width <= 0 or height <= 0:
            raise ValueError("image stage target area must be positive")
        return RectValue(
            x=float(self._target_area.left_margin),
            y=float(self._target_area.top_margin),
            width=width,
            height=height,
        )

    # {
    #   Responsibility: [_destination_rect_for: Fit one source image into the available stage rectangle]
    #   Action: [1: stretch directly when requested; 2: compute contain or cover scale; 3: center the scaled image in the available area]
    #   Param: [self: Processor providing stage fit policy and target bounds. asset: Prepared source image whose dimensions determine the destination rectangle.]
    #   Return: [RectValue]
    # }
    def _destination_rect_for(self, asset: PreparedImageAsset) -> RectValue:
        available = self._available_rect()
        fit = self._stage.settings.playfield.fit

        if fit == "stretch":
            return available

        source_width = float(asset.width)
        source_height = float(asset.height)
        if fit == "contain":
            scale = min(
                available.width / source_width,
                available.height / source_height,
            )
        elif fit == "cover":
            scale = max(
                available.width / source_width,
                available.height / source_height,
            )
        else:
            raise ValueError(f"unsupported image fit: {fit}")

        width = source_width * scale
        height = source_height * scale
        return RectValue(
            x=available.x + (available.width - width) / 2.0,
            y=available.y + (available.height - height) / 2.0,
            width=width,
            height=height,
        )

    # {
    #   Responsibility: [_shared_cell_rect: Map a grid coordinate to the destination rectangle shared by every image layer]
    #   Action: [1: divide the destination rectangle into configured split columns and rows; 2: return the bounds for the requested cell]
    #   Param: [self: Processor providing the split and destination bounds. column: Zero-based destination grid column. row: Zero-based destination grid row.]
    #   Return: [RectValue]
    # }
    def _shared_cell_rect(self, column: int, row: int) -> RectValue:
        split = self._stage.settings.break_image.split
        destination = self._destination
        x0 = destination.x + destination.width * column / split.columns
        x1 = destination.x + destination.width * (column + 1) / split.columns
        y0 = destination.y + destination.height * row / split.rows
        y1 = destination.y + destination.height * (row + 1) / split.rows
        return RectValue(x=x0, y=y0, width=x1 - x0, height=y1 - y0)

    # {
    #   Responsibility: [_source_rect: Map a grid coordinate to its pixel rectangle within one source image]
    #   Action: [1: divide source pixel dimensions by the configured split; 2: return integer pixel bounds for the requested tile]
    #   Param: [self: Processor providing the configured image split. asset: Prepared source image to crop. column: Zero-based tile column. row: Zero-based tile row.]
    #   Return: [SourceRectValue]
    # }
    def _source_rect(
        self,
        asset: PreparedImageAsset,
        column: int,
        row: int,
    ) -> SourceRectValue:
        split = self._stage.settings.break_image.split
        x0 = column * asset.width // split.columns
        x1 = (column + 1) * asset.width // split.columns
        y0 = row * asset.height // split.rows
        y1 = (row + 1) * asset.height // split.rows
        return SourceRectValue(
            x=x0,
            y=y0,
            width=x1 - x0,
            height=y1 - y0,
        )

    # {
    #   Responsibility: [reset: Rebuild the image-stage board from active source tiles and clear score]
    #   Action: [1: visit every split coordinate; 2: create one shared destination cell; 3: push active image layers in bottom-to-top order with source rectangles; 4: replace the board and reset score]
    #   Param: [self: Image-stage processor whose board is rebuilt.]
    #   Return: [Board]
    # }
    def reset(self) -> Board:
        split = self._stage.settings.break_image.split
        cells: list[BlockCell] = []

        for row in range(split.rows):
            for column in range(split.columns):
                cell = BlockCell(
                    column=column,
                    row=row,
                    rect=self._shared_cell_rect(column, row),
                )

                for layer in self._layers:
                    asset = self._assets[layer.id]
                    if (column, row) not in asset.active_tiles:
                        continue
                    cell.push_layer(
                        BlockLayer(
                            id=f"{layer.id}:{column}:{row}",
                            hp=layer.hp,
                            max_hp=layer.hp,
                            asset_id=asset.id,
                            source_rect=self._source_rect(asset, column, row),
                            collidable=layer.collidable,
                            destructible=layer.destructible,
                            visible=layer.visible,
                        )
                    )
                cells.append(cell)

        self._board = Board(
            columns=split.columns,
            rows=split.rows,
            cells=cells,
        )
        self._score = 0
        return self._board

    # {
    #   Responsibility: [register_collisions: Award standard-stage points for each destroyed image layer]
    #   Action: [1: inspect collision damage results; 2: add configured score_per_layer for every destroyed layer]
    #   Param: [self: Image-stage processor receiving collision outcomes. collisions: Block collision results from the latest frame.]
    #   Return: [None]
    # }
    def register_collisions(
        self,
        collisions: tuple[BoardCollisionResult, ...],
    ) -> None:
        for collision in collisions:
            damage = collision.damage
            if damage is not None and damage.layer_destroyed:
                self._score += self._stage.settings.standard_stage.score_per_layer

    # {
    #   Responsibility: [cleared: Report whether every image-stage cell has no living layer]
    #   Action: [1: return the board empty state]
    #   Param: [self: Image-stage processor queried for completion.]
    #   Return: [bool]
    # }
    @property
    def cleared(self) -> bool:
        return self._board.empty

    # {
    #   Responsibility: [block_snapshots: Return visible image layers as immutable render snapshots]
    #   Action: [1: visit non-empty cells; 2: skip cells without a visible living layer; 3: include destination bounds, asset ID, and optional source rectangle]
    #   Param: [self: Image-stage processor whose board is rendered.]
    #   Return: [tuple[BlockSnapshot, ...]]
    # }
    def block_snapshots(self) -> tuple[BlockSnapshot, ...]:
        snapshots: list[BlockSnapshot] = []
        for cell in self._board.non_empty_cells():
            layer = cell.top_visible_layer()
            if layer is None:
                continue
            source = layer.source_rect
            rect = cell.rect
            snapshots.append(
                BlockSnapshot(
                    column=cell.column,
                    row=cell.row,
                    rect=RectSnapshot(
                        x=rect.x,
                        y=rect.y,
                        width=rect.width,
                        height=rect.height,
                    ),
                    asset_id=layer.asset_id,
                    source_rect=(
                        SourceRectSnapshot(
                            x=source.x,
                            y=source.y,
                            width=source.width,
                            height=source.height,
                        )
                        if source is not None
                        else None
                    ),
                )
            )
        return tuple(snapshots)
