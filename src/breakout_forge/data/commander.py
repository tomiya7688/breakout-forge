"""Data-layer commander."""

from pathlib import Path

from breakout_forge.contracts.image_asset import PreparedImageAsset
from breakout_forge.contracts.paths import ExternalPaths
from breakout_forge.contracts.settings import BreakImageSettings
from breakout_forge.contracts.stage import ResolvedStageDefinition, StageLayerDefinition
from breakout_forge.contracts.stage_summary import StageSummary
from breakout_forge.data.processing.image_processing import prepare_image_asset
from breakout_forge.data.processing.mod_processing import load_and_register_mods
from breakout_forge.data.processing.path_processing import require_file, resolve_external_paths
from breakout_forge.modding.api import ModApi
from breakout_forge.data.processing.stage_processing import load_stage_definition
from breakout_forge.data.processing.stage_catalog_processing import load_stage_summaries


# {
#   Responsibility: [
#     DataCommander: Route data requests to focused processing functions.
#   ]
#   Fields: []
# }
class DataCommander:
    """Orchestrate data-layer operations without implementing parsing logic."""

    # {
    #   Responsibility: [load_stage: Delegate stage resolution to the processing layer.]
    #   Action: [1: Pass paths to the stage definition loader.]
    #   Param: [self: Commander instance. common_path: Shared settings file. stage_path: Stage JSON file. user_path: Optional user settings file.]
    #   Return: [Resolved stage definition.]
    # }
    def load_stage(
        self,
        common_path: Path,
        stage_path: Path,
        user_path: Path | None = None,
    ) -> ResolvedStageDefinition:
        return load_stage_definition(common_path, stage_path, user_path)

    # {
    #   Responsibility: [list_stage_summaries: Delegate valid stage discovery.]
    #   Action: [1: Pass stage and settings paths to the catalog processor.]
    #   Param: [self: Commander instance. stages_dir: Stage directory. common_path: Shared settings file. user_path: Optional user settings file.]
    #   Return: [Stage summaries in catalog order.]
    # }
    def list_stage_summaries(
        self,
        stages_dir: Path,
        common_path: Path,
        user_path: Path | None = None,
    ) -> tuple[StageSummary, ...]:
        return load_stage_summaries(stages_dir, common_path, user_path)

    # {
    #   Responsibility: [prepare_image: Delegate image decoding and preparation.]
    #   Action: [1: Pass layer and image settings to the image processor.]
    #   Param: [self: Commander instance. layer: Stage image layer. break_image: Image splitting and background settings.]
    #   Return: [Prepared image asset.]
    # }
    def prepare_image(
        self,
        layer: StageLayerDefinition,
        break_image: BreakImageSettings,
    ) -> PreparedImageAsset:
        return prepare_image_asset(layer, break_image)

    # {
    #   Responsibility: [load_mods: Delegate MOD discovery and registration.]
    #   Action: [1: Pass the MOD directory and API to the MOD processor.]
    #   Param: [self: Commander instance. mods_dir: MOD root directory. api: Registration API.]
    #   Return: [Successfully loaded MOD definitions.]
    # }
    def load_mods(self, mods_dir: Path, api: ModApi):
        return load_and_register_mods(mods_dir, api)

    # {
    #   Responsibility: [resolve_paths: Delegate external directory resolution.]
    #   Action: [1: Resolve the configured base directory and data paths.]
    #   Param: [self: Commander instance. base_dir: Optional explicit application root.]
    #   Return: [Resolved external paths.]
    # }
    def resolve_paths(self, base_dir: Path | None = None) -> ExternalPaths:
        return resolve_external_paths(base_dir)

    # {
    #   Responsibility: [require_file: Validate that a required file exists.]
    #   Action: [1: Delegate the file check and its descriptive error.]
    #   Param: [self: Commander instance. path: Required file path. description: Human-readable file purpose.]
    #   Return: [Validated file path.]
    # }
    def require_file(self, path: Path, description: str) -> Path:
        return require_file(path, description)
