"""Example external MOD for Breakout Forge."""

import logging

logger = logging.getLogger("breakout_forge.mods.example")


# {
#   Responsibility: [setup: Register the example handlers for supported game events.]
#   Action: [1: Register the example handlers for supported game events.]
#   Param: [api: Input api.]
#   Return: [No return value.]
# }
def setup(api):
    api.subscribe("on_stage_loaded", on_stage_loaded)
    api.subscribe("on_layer_destroyed", on_layer_destroyed)
    api.subscribe("on_stage_cleared", on_stage_cleared)


# {
#   Responsibility: [on_stage_loaded: Log the name of a stage after it loads.]
#   Action: [1: Log the name of a stage after it loads.]
#   Param: [event: Input event.]
#   Return: [No return value.]
# }
def on_stage_loaded(event):
    logger.info("stage loaded: %s", event.data.get("stage_name"))


# {
#   Responsibility: [on_layer_destroyed: Log the grid position and id of a destroyed layer.]
#   Action: [1: Log the grid position and id of a destroyed layer.]
#   Param: [event: Input event.]
#   Return: [No return value.]
# }
def on_layer_destroyed(event):
    logger.info(
        "layer destroyed: (%s, %s) %s",
        event.data.get("column"),
        event.data.get("row"),
        event.data.get("layer_id"),
    )


# {
#   Responsibility: [on_stage_cleared: Log the final score when a stage is cleared.]
#   Action: [1: Log the final score when a stage is cleared.]
#   Param: [event: Input event.]
#   Return: [No return value.]
# }
def on_stage_cleared(event):
    logger.info("stage cleared: score=%s", event.data.get("score"))
