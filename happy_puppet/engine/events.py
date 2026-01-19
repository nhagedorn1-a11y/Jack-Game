"""Event types and logging for determinism and replay."""
from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum
from typing import Any, Dict, List


class EventType(str, Enum):
    ACTION = "action"
    SYSTEM = "system"
    AI = "ai"
    CAMERA = "camera"
    GAME = "game"


@dataclass(frozen=True)
class Event:
    time: float
    type: EventType
    payload: Dict[str, Any]
    actor: str = "system"


@dataclass
class EventLog:
    events: List[Event] = field(default_factory=list)

    def record(self, event: Event) -> None:
        self.events.append(event)

    def to_serializable(self) -> List[Dict[str, Any]]:
        return [
            {
                "time": event.time,
                "type": event.type.value,
                "payload": event.payload,
                "actor": event.actor,
            }
            for event in self.events
        ]

    @classmethod
    def from_serializable(cls, data: List[Dict[str, Any]]) -> "EventLog":
        return cls(
            events=[
                Event(
                    time=item["time"],
                    type=EventType(item["type"]),
                    payload=item["payload"],
                    actor=item.get("actor", "system"),
                )
                for item in data
            ]
        )
