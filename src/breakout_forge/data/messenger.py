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
    #   Responsibility: [__init__: Store the commander used to forward Data-layer operations]
    #   Action: [1: retain the supplied DataCommander for subsequent request forwarding]
    #   Param: [self: Messenger instance being initialized. commander: DataCommander that performs the delegated operations.]
    #   Return: [None]
    # }
    def __init__(self, commander: DataCommander) -> None:
        self._commander = commander

    # {
    #   Responsibility: [load_stage: Forward a stage-definition load request to the Data commander]
    #   Action: [1: pass shared, stage, and optional user settings paths to the commander; 2: return the resolved stage definition]
    #   Param: [self: Messenger forwarding the request. common_path: Shared settings JSON path. stage_path: Stage definition JSON path. user_path: Optional user settings JSON path.]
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
    #   Responsibility: [list_stage_summaries: Forward a stage-catalog request to the Data commander]
    #   Action: [1: pass the stage directory and settings paths to the commander; 2: return its stage summaries]
    #   Param: [self: Messenger forwarding the request. stages_dir: Directory containing stage folders. common_path: Shared settings JSON path. user_path: Optional user settings JSON path.]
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
    #   Responsibility: [prepare_image: Forward image preparation for one stage layer]
    #   Action: [1: pass the layer and image settings to the commander; 2: return the prepared pixel asset]
    #   Param: [self: Messenger forwarding the request. layer: Stage layer whose image is prepared. break_image: Image splitting and background-removal settings.]
    #   Return: [PreparedImageAsset]
    # }
    def prepare_image(
        self,
        layer: StageLayerDefinition,
        break_image: BreakImageSettings,
    ) -> PreparedImageAsset:
        return self._commander.prepare_image(layer, break_image)

    # {
    #   Responsibility: [load_mods: Forward MOD discovery and registration to the Data commander]
    #   Action: [1: pass the MOD directory and registration API to the commander; 2: return the loaded MOD definitions]
    #   Param: [self: Messenger forwarding the request. mods_dir: Directory containing MOD folders. api: API through which MOD handlers register.]
    #   Return: [tuple[ModDefinition, ...]]
    # }
    def load_mods(self, mods_dir: Path, api: ModApi):
        return self._commander.load_mods(mods_dir, api)

    # {
    #   Responsibility: [resolve_paths: Forward application path resolution to the Data commander]
    #   Action: [1: pass the optional base directory to the commander; 2: return the resolved external paths]
    #   Param: [self: Messenger forwarding the request. base_dir: Optional application root override.]
    #   Return: [ExternalPaths]
    # }
    def resolve_paths(self, base_dir: Path | None = None) -> ExternalPaths:
        return self._commander.resolve_paths(base_dir)

    # {
    #   Responsibility: [require_file: Forward a required-file check to the Data commander]
    #   Action: [1: pass the path and its human-readable description to the commander; 2: return the path or propagate its missing-file error]
    #   Param: [self: Messenger forwarding the request. path: Required file path. description: Human-readable file role used in errors.]
    #   Return: [Path]
    # }
    def require_file(self, path: Path, description: str) -> Path:
        return self._commander.require_file(path, description)
