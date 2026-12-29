"""Public MOD API exposed to external Python modules."""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass
import logging

from breakout_forge.contracts.mod_event import ModEvent, ModEventName

ModHandler = Callable[[ModEvent], None]


# {
#   Responsibility: [_Subscription: Associate a MOD identifier with one event handler.]
#   Fields: [mod_id: Owning MOD identifier. handler: Event callback.]
# }
@dataclass(frozen=True, slots=True)
class _Subscription:
    mod_id: str
    handler: ModHandler


# {
#   Responsibility: [ModApi: Manage MOD event subscriptions and isolate handler failures.]
#   Fields: [_logger: Logger for handler errors. _subscriptions: Ordered handlers grouped by event. _current_mod_id: MOD currently being registered.]
# }
class ModApi:
    """Small event-subscription API for external MODs."""

    # {
    #   Responsibility: [__init__: Initialize event subscription storage and its logger.]
    #   Action: [1: Initialize event subscription storage and its logger.]
    #   Param: [self: Owning API instance. logger: Optional logger for MOD handler failures.]
    #   Return: [None]
    # }
    def __init__(self, logger: logging.Logger | None = None) -> None:
        self._logger = logger or logging.getLogger("breakout_forge.mods")
        self._subscriptions: dict[ModEventName, list[_Subscription]] = {
            event_name: [] for event_name in ModEventName
        }
        self._current_mod_id: str | None = None

    # {
    #   Responsibility: [_enter_registration: Set the MOD identity used by subsequent subscribe calls.]
    #   Action: [1: Set the MOD identity used by subsequent subscribe calls.]
    #   Param: [self: Owning API instance. mod_id: ID of the MOD currently registering handlers.]
    #   Return: [None]
    # }
    def _enter_registration(self, mod_id: str) -> None:
        self._current_mod_id = mod_id

    # {
    #   Responsibility: [_leave_registration: Clear the active MOD identity after registration finishes.]
    #   Action: [1: Clear the active MOD identity after registration finishes.]
    #   Param: [self: Owning API instance.]
    #   Return: [None]
    # }
    def _leave_registration(self) -> None:
        self._current_mod_id = None

    # {
    #   Responsibility: [subscribe: Validate and register an event handler for the active MOD.]
    #   Action: [1: Validate and register an event handler for the active MOD.]
    #   Param: [self: Owning API instance. event_name: Supported event name to subscribe to. handler: Callable invoked when that event is emitted.]
    #   Return: [None]
    # }
    def subscribe(self, event_name: str | ModEventName, handler: ModHandler) -> None:
        if self._current_mod_id is None:
            raise RuntimeError("subscribe() is only available while a MOD is registering")
        try:
            name = ModEventName(event_name)
        except ValueError as exc:
            raise ValueError(f"unsupported MOD event: {event_name}") from exc
        if not callable(handler):
            raise TypeError("MOD event handler must be callable")
        self._subscriptions[name].append(
            _Subscription(mod_id=self._current_mod_id, handler=handler)
        )

    # {
    #   Responsibility: [emit: Dispatch an event to a stable snapshot of subscribed handlers.]
    #   Action: [1: Dispatch an event to a stable snapshot of subscribed handlers.]
    #   Param: [self: Owning API instance. event: Event and payload delivered to matching subscribers.]
    #   Return: [None]
    # }
    def emit(self, event: ModEvent) -> None:
        for subscription in tuple(self._subscriptions[event.name]):
            try:
                subscription.handler(event)
            except Exception:
                self._logger.exception(
                    "MOD event handler failed: mod=%s event=%s",
                    subscription.mod_id,
                    event.name.value,
                )
