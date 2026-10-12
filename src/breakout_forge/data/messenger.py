"""Data-layer messaging boundary."""

from pathlib import Path

from breakout_forge.contracts.image_asset import PreparedImageAsset
from breakout_forge.contracts.paths import ExternalPaths
from breakout_forge.contracts.settings import BreakImageSettings
from breakout_forge.contracts.stage import ResolvedStageDefinition, StageLayerDefinition
from breakout_forge.contracts.stage_summary import StageSummary
from breakout_forge.data.commander import DataCommander
from breakout_forge.modding.api import ModApi


# {
#   Responsibility: [DataMessenger: Carry stage-load requests across the Process/Data boundary]
#   Fields: [_commander: Data operations delegated to the commander.]
# }
class DataMessenger:
    """Carry stage-load requests across the Process/Data boundary."""

    # {
    #   Responsibility: [__init__: Handle   init  .]
    #   Action: [1: Handle   init  .]
    #   Param: [commander: Input used by this operation.self: Forwards Data requests across the Process boundary. ]
    #   Return: [None]
    # }
    def __init__(self, commander: DataCommander) -> None:
        self._commander = commander

    # {
    #   Responsibility: [load_stage: Handle load stage.]
    #   Action: [1: Handle load stage.]
    #   Param: [common_path: Input used by this operation. stage_path: Input used by this operation. user_path: Input used by this operation.self: Forwards Data requests across the Process boundary. ]
    #   Return: [ResolvedStageDefinition]
    # }
    def load_stage(
        self,
        common_path: Path,
        stage_path: Path,
        user_path: Path | None = None,
    ) -> ResolvedStageDefinition:
        return self._commander.load_stage(common_path, stage_path, user_path)

    # {
    #   Responsibility: [list_stage_summaries: Handle list stage summaries.]
    #   Action: [1: Handle list stage summaries.]
    #   Param: [stages_dir: Input used by this operation. common_path: Input used by this operation. user_path: Input used by this operation.self: Forwards Data requests across the Process boundary. ]
    #   Return: [tuple[StageSummary, ...]]
    # }
    def list_stage_summaries(
        self,
        stages_dir: Path,
        common_path: Path,
        user_path: Path | None = None,
    ) -> tuple[StageSummary, ...]:
        return self._commander.list_stage_summaries(stages_dir, common_path, user_path)

    # {
    #   Responsibility: [prepare_image: Handle prepare image.]
    #   Action: [1: Handle prepare image.]
    #   Param: [layer: Input used by this operation. break_image: Input used by this operation.self: Forwards Data requests across the Process boundary. ]
    #   Return: [PreparedImageAsset]
    # }
    def prepare_image(
        self,
        layer: StageLayerDefinition,
        break_image: BreakImageSettings,
    ) -> PreparedImageAsset:
        return self._commander.prepare_image(layer, break_image)

    # {
    #   Responsibility: [load_mods: Handle load mods.]
    #   Action: [1: Handle load mods.]
    #   Param: [mods_dir: Input used by this operation. api: Input used by this operation.self: Forwards Data requests across the Process boundary. ]
    #   Return: [Operation result.]
    # }
    def load_mods(self, mods_dir: Path, api: ModApi):
        return self._commander.load_mods(mods_dir, api)

    # {
    #   Responsibility: [resolve_paths: Handle resolve paths.]
    #   Action: [1: Handle resolve paths.]
    #   Param: [base_dir: Input used by this operation.self: Forwards Data requests across the Process boundary. ]
    #   Return: [ExternalPaths]
    # }
    def resolve_paths(self, base_dir: Path | None = None) -> ExternalPaths:
        return self._commander.resolve_paths(base_dir)

    # {
    #   Responsibility: [require_file: Handle require file.]
    #   Action: [1: Handle require file.]
    #   Param: [path: Input used by this operation. description: Input used by this operation.self: Forwards Data requests across the Process boundary. ]
    #   Return: [Path]
    # }
    def require_file(self, path: Path, description: str) -> Path:
        return self._commander.require_file(path, description)
