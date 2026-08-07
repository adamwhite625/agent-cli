"""
Observer-pattern event bus for decoupled inter-module communication.
"""

from collections import defaultdict
from typing import Any, Callable

from src.infrastructure.logger import app_logger


class EventBus:
    """
    Modules subscribe to event types and get notified when those events are emitted.
    Avoids tight coupling between unrelated components.
    """

    def __init__(self):
        """Initializes empty subscriber registry."""
        self._subscribers: dict[str, list[Callable]] = defaultdict(list)

    def subscribe(self, event_type: str, callback: Callable) -> None:
        """Registers a callback to be invoked when event_type is emitted."""
        self._subscribers[event_type].append(callback)
        app_logger.debug(f"Subscribed to event: {event_type}")

    def emit(self, event_type: str, payload: Any = None) -> None:
        """Fires all callbacks registered for the given event_type."""
        for callback in self._subscribers.get(event_type, []):
            try:
                callback(payload)
            except Exception as e:
                app_logger.error(f"Error in event handler for '{event_type}': {e}")

    def clear(self, event_type: str = None) -> None:
        """Removes all subscribers for a given event type, or all if none specified."""
        if event_type:
            self._subscribers.pop(event_type, None)
        else:
            self._subscribers.clear()


# Singleton event bus instance
event_bus = EventBus()
