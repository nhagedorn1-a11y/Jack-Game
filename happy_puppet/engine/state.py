"""Core engine state models."""
from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum
from typing import Dict, List, Optional


class Intent(str, Enum):
    LURK = "lurk"
    ADVANCE = "advance"
    WAIT = "wait"
    FAKEOUT = "fakeout"
    RUSH = "rush"


@dataclass(frozen=True)
class PuppetState:
    name: str
    position: str
    intent: Intent
    cooldown: float
    aggression: float
    path: List[str]
    last_seen: float = 0.0
    fakeout_ready: bool = False


@dataclass(frozen=True)
class SystemsState:
    power: float
    sanity: float
    time_hours: float
    left_door_closed: bool
    right_door_closed: bool
    left_light_on: bool
    right_light_on: bool
    music_box_on: bool
    camera_view: Optional[str]
    camera_latency: float


@dataclass(frozen=True)
class DirectorState:
    tension: float
    quiet_time: float
    hallucination_rate: float


@dataclass(frozen=True)
class CameraState:
    staleness: Dict[str, float]
    last_frame_id: Dict[str, int]


@dataclass(frozen=True)
class GameState:
    puppets: Dict[str, PuppetState]
    systems: SystemsState
    director: DirectorState
    cameras: CameraState
    office_alert: float
    game_over: bool
    win: bool
    event_index: int = 0
    metadata: Dict[str, float] = field(default_factory=dict)


@dataclass(frozen=True)
class PlayerAction:
    left_door_closed: bool
    right_door_closed: bool
    left_light_on: bool
    right_light_on: bool
    music_box_on: bool
    camera_view: Optional[str]
    view_camera: bool


@dataclass(frozen=True)
class TransitionLog:
    """Convenience structure used by notebooks for debug overlays."""
    events: List[str]


__all__ = [
    "Intent",
    "PuppetState",
    "SystemsState",
    "DirectorState",
    "CameraState",
    "GameState",
    "PlayerAction",
    "TransitionLog",
]
