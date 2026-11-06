import logging
from pathlib import Path

from breakout_forge.contracts.frame import FrameRequest
from breakout_forge.contracts.game_state import GameState
from breakout_forge.contracts.mod_event import ModEventName
from breakout_forge.contracts.settings import (
    GameplaySettings,
    GridSettings,
    PlayfieldSettings,
    SizeSettings,
    StandardStageSettings,
    VectorSettings,
)
from breakout_forge.data.commander import DataCommander
from breakout_forge.data.messenger import DataMessenger
from breakout_forge.modding.api import ModApi
from breakout_forge.process.processing.frame_processing import FrameProcessing
from breakout_forge.process.processing.image_stage_processing import ImageStageProcessing
from breakout_forge.process.processing.layer_damage_processing import LayerDamageProcessing
from breakout_forge.process.processing.paddle_ball_processing import PaddleBallProcessing
from breakout_forge.process.processing.standard_stage_processing import StandardStageProcessing


ROOT = Path(__file__).resolve().parents[1]
COMMON = ROOT / "config" / "common.json"


# {
#   "Responsibility": {
#     "_load_stage": "Load one repository stage and prepare assets for every image layer."
#   },
#   "Action": [
#     "Create the production DataMessenger and DataCommander.",
#     "Load stage_id from the repository stages directory using the common configuration.",
#     "Prepare image assets for layers that reference images and return the stage with those assets."
#   ],
#   "Param": {
#     "stage_id": "Repository stage directory ID to load."
#   },
#   "Returns": [
#     "tuple[ResolvedStageDefinition, tuple[PreparedImageAsset, ...]]"
#   ]
# }
def _load_stage(stage_id: str):
    data = DataMessenger(DataCommander())
    stage = data.load_stage(COMMON, ROOT / "stages" / stage_id / "stage.json")
    assets = tuple(
        data.prepare_image(layer, stage.settings.break_image)
        for layer in stage.layers
        if layer.image_path is not None
    )
    return stage, assets


# {
#   "Responsibility": {
#     "test_release_e2e_repository_stages_load_through_real_data_pipeline": "Verify each repository sample stage loads through the production data pipeline with its expected ID."
#   },
#   "Action": [
#     "Load standard_sample, sample, remove_background_sample, and layered_sample through _load_stage.",
#     "Assert each loaded stage ID matches its expected ID.",
#     "For each stage with layers, assert image assets were prepared."
#   ],
#   "Param": {},
#   "Returns": []
# }
def test_release_e2e_repository_stages_load_through_real_data_pipeline() -> None:
    expected_ids = {
        "standard_sample": "standard_sample",
        "sample": "sample_stage",
        "remove_background_sample": "remove_background_sample",
        "layered_sample": "layered_sample",
    }
    for directory_id, expected_stage_id in expected_ids.items():
        stage, assets = _load_stage(directory_id)
        assert stage.id == expected_stage_id
        if stage.layers:
            assert assets


# {
#   "Responsibility": {
#     "test_release_e2e_remove_background_changes_destructible_tiles": "Verify remove-background mode changes the active image tiles while preserving image dimensions."
#   },
#   "Action": [
#     "Load the sample stage in keep_background mode and the remove_background_sample stage in remove_background mode.",
#     "Assert both prepared assets have equal width and height and each stage has its expected load mode.",
#     "Assert the removed-background asset has no more active tiles than the kept-background asset."
#   ],
#   "Param": {},
#   "Returns": []
# }
def test_release_e2e_remove_background_changes_destructible_tiles() -> None:
    keep_stage, keep_assets = _load_stage("sample")
    remove_stage, remove_assets = _load_stage("remove_background_sample")

    keep = keep_assets[0]
    removed = remove_assets[0]

    assert keep.width == removed.width
    assert keep.height == removed.height
    assert keep_stage.settings.break_image.load_mode == "keep_background"
    assert remove_stage.settings.break_image.load_mode == "remove_background"
    assert len(removed.active_tiles) <= len(keep.active_tiles)


# {
#   "Responsibility": {
#     "test_release_e2e_layered_hp_reveal_and_restart": "Verify layered image damage reduces hit points, reveals the lower layer, and restores the top layer on reset."
#   },
#   "Action": [
#     "Load layered_sample and create image-stage runtime from its image layers and prepared assets.",
#     "Find a board cell with at least two layers and assert top is visible with two hit points.",
#     "Apply damage twice; assert the first hit keeps top visible and the second destroys it to reveal bottom.",
#     "Reset the runtime and assert the cell restores top with two hit points."
#   ],
#   "Param": {},
#   "Returns": []
# }
def test_release_e2e_layered_hp_reveal_and_restart() -> None:
    stage, assets = _load_stage("layered_sample")
    layers = tuple(layer for layer in stage.layers if layer.image_path is not None)
    runtime = ImageStageProcessing(
        stage,
        layers,
        assets,
        stage.settings.playfield,
        stage.settings.standard_stage,
    )

    cell = next(cell for cell in runtime.board.non_empty_cells() if len(cell.layers) >= 2)
    assert cell.top_visible_layer().asset_id == "top"
    assert cell.top_visible_layer().hp == 2

    damage = LayerDamageProcessing()
    first = damage.apply(cell)
    assert not first.layer_destroyed
    assert cell.top_visible_layer().asset_id == "top"

    second = damage.apply(cell)
    assert second.layer_destroyed
    assert cell.top_visible_layer().asset_id == "bottom"

    runtime.reset()
    restored = runtime.board.cell_at(cell.column, cell.row)
    assert restored.top_visible_layer().asset_id == "top"
    assert restored.top_visible_layer().hp == 2


# {
#   "Responsibility": {
#     "test_release_e2e_clear_restart_and_mod_events": "Verify clearing the final block scores points, emits the subscribed MOD events, and restart restores a ready stage."
#   },
#   "Action": [
#     "Create a one-cell, one-hit-point stage and subscribe to game start, block hit, layer destroyed, cell destroyed, and stage cleared events.",
#     "Execute a start frame that clears the only cell.",
#     "Assert CLEAR state, score 100, and receipt of every subscribed event.",
#     "Restart and assert READY state, score zero, and one block restored."
#   ],
#   "Param": {},
#   "Returns": []
# }
def test_release_e2e_clear_restart_and_mod_events() -> None:
    playfield = PlayfieldSettings(width=400, height=300, fit="contain")
    stage = StandardStageProcessing(
        GridSettings(columns=1, rows=1),
        StandardStageSettings(
            left_margin=190,
            right_margin=180,
            top_margin=220,
            block_area_height=20,
            gap_x=1,
            gap_y=1,
            block_hp=1,
            score_per_layer=100,
        ),
        playfield,
    )
    paddle_ball = PaddleBallProcessing(
        GameplaySettings(
            ball_speed=100.0,
            ball_size=10,
            ball_initial_direction=VectorSettings(x=1.0, y=-1.0),
            paddle_speed=200.0,
            paddle_size=SizeSettings(width=80, height=10),
            paddle_bottom_margin=20,
            ball_paddle_gap=4,
        ),
        playfield,
        board=stage.board,
    )
    events: list[ModEventName] = []
    api = ModApi()
    api._enter_registration("release-e2e")
    for event_name in (
        ModEventName.GAME_START,
        ModEventName.BLOCK_HIT,
        ModEventName.LAYER_DESTROYED,
        ModEventName.CELL_DESTROYED,
        ModEventName.STAGE_CLEARED,
    ):
        api.subscribe(event_name, lambda event, events=events: events.append(event.name))
    api._leave_registration()

    frame = FrameProcessing(
        paddle_ball_processing=paddle_ball,
        stage_processing=stage,
        mod_api=api,
    )
    result = frame.execute(FrameRequest(delta_seconds=0.25, start_requested=True))

    assert result.state is GameState.CLEAR
    assert result.gameplay is not None
    assert result.gameplay.score == 100
    assert ModEventName.GAME_START in events
    assert ModEventName.BLOCK_HIT in events
    assert ModEventName.LAYER_DESTROYED in events
    assert ModEventName.CELL_DESTROYED in events
    assert ModEventName.STAGE_CLEARED in events

    restarted = frame.execute(FrameRequest(delta_seconds=0.0, restart_requested=True))
    assert restarted.state is GameState.READY
    assert restarted.gameplay is not None
    assert restarted.gameplay.score == 0
    assert len(restarted.gameplay.blocks) == 1


# {
#   "Responsibility": {
#     "test_release_e2e_game_over_and_mod_event": "Verify losing the ball emits GAME_OVER and restarting returns the game to READY."
#   },
#   "Action": [
#     "Subscribe a MOD API listener to GAME_OVER and start a game with the ball directed downward.",
#     "Advance up to 200 frames, stopping when GAME_OVER occurs.",
#     "Assert GAME_OVER state and event delivery, then restart and assert READY."
#   ],
#   "Param": {},
#   "Returns": []
# }
def test_release_e2e_game_over_and_mod_event() -> None:
    playfield = PlayfieldSettings(width=120, height=100, fit="contain")
    paddle_ball = PaddleBallProcessing(
        GameplaySettings(
            ball_speed=20.0,
            ball_size=6,
            ball_initial_direction=VectorSettings(x=0.2, y=1.0),
            paddle_speed=1000.0,
            paddle_size=SizeSettings(width=8, height=6),
            paddle_bottom_margin=6,
            ball_paddle_gap=2,
        ),
        playfield,
    )
    events: list[ModEventName] = []
    api = ModApi()
    api._enter_registration("release-e2e")
    api.subscribe(
        ModEventName.GAME_OVER,
        lambda event: events.append(event.name),
    )
    api._leave_registration()

    frame = FrameProcessing(
        paddle_ball_processing=paddle_ball,
        mod_api=api,
    )

    result = frame.execute(
        FrameRequest(
            delta_seconds=0.05,
            start_requested=True,
            move_axis=-1.0,
        )
    )
    assert result.state is GameState.PLAYING

    for _ in range(200):
        result = frame.execute(FrameRequest(delta_seconds=0.05))
        if result.state is GameState.GAME_OVER:
            break

    assert result.state is GameState.GAME_OVER
    assert ModEventName.GAME_OVER in events

    restarted = frame.execute(FrameRequest(delta_seconds=0.0, restart_requested=True))
    assert restarted.state is GameState.READY


# {
#   "Responsibility": {
#     "test_release_e2e_example_mod_imports_and_registers": "Verify the repository example MOD loads through the production MOD loader."
#   },
#   "Action": [
#     "Load MODs from the repository mods directory into a new ModApi.",
#     "Assert example_mod appears among the loaded MOD IDs."
#   ],
#   "Param": {},
#   "Returns": []
# }
def test_release_e2e_example_mod_imports_and_registers() -> None:
    data = DataMessenger(DataCommander())
    api = ModApi()
    loaded = data.load_mods(ROOT / "mods", api)

    assert "example_mod" in {mod.id for mod in loaded}


# {
#   "Responsibility": {
#     "test_release_e2e_broken_mod_does_not_block_good_mod": "Verify a MOD setup failure is logged and does not prevent a valid MOD from loading."
#   },
#   "Action": [
#     "Create temporary broken and good MODs; make broken raise RuntimeError during setup and make good register a listener.",
#     "Capture breakout_forge.mods error logs while loading both MODs.",
#     "Assert only good loads and the logs include the MOD load failure and broken MOD exception message."
#   ],
#   "Param": {
#     "tmp_path": "Pytest-provided isolated directory for the temporary MOD fixtures.",
#     "caplog": "Pytest fixture used to capture MOD loader error logs."
#   },
#   "Returns": []
# }
def test_release_e2e_broken_mod_does_not_block_good_mod(
    tmp_path: Path,
    caplog,
) -> None:
    mods = tmp_path / "mods"

    broken = mods / "broken"
    broken.mkdir(parents=True)
    (broken / "mod.json").write_text(
        '{"format_version":1,"id":"broken","name":"Broken","version":"1.0","entry":"main.py"}',
        encoding="utf-8",
    )
    (broken / "main.py").write_text(
        "def setup(api):\n    raise RuntimeError('release e2e broken mod')\n",
        encoding="utf-8",
    )

    good = mods / "good"
    good.mkdir(parents=True)
    (good / "mod.json").write_text(
        '{"format_version":1,"id":"good","name":"Good","version":"1.0","entry":"main.py"}',
        encoding="utf-8",
    )
    (good / "main.py").write_text(
        "def setup(api):\n    api.subscribe('on_game_start', lambda event: None)\n",
        encoding="utf-8",
    )

    caplog.set_level(logging.ERROR, logger="breakout_forge.mods")
    loaded = DataMessenger(DataCommander()).load_mods(mods, ModApi())

    assert [mod.id for mod in loaded] == ["good"]
    assert "MOD load failed" in caplog.text
    assert "release e2e broken mod" in caplog.text
