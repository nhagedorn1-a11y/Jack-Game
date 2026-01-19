"""Configuration models for Happy Puppet."""
from __future__ import annotations

from typing import Dict, List, Optional

from pydantic import BaseModel, Field


class PuppetConfig(BaseModel):
    name: str
    start_room: str
    path: List[str]
    aggression: float = Field(0.5, ge=0.0, le=1.0)
    cooldown: float = Field(4.0, ge=0.0)
    fakeout_chance: float = Field(0.1, ge=0.0, le=1.0)
    rush_chance: float = Field(0.05, ge=0.0, le=1.0)


class DirectorConfig(BaseModel):
    base_tension: float = Field(0.2, ge=0.0, le=1.0)
    tension_growth: float = Field(0.04, ge=0.0)
    quiet_decay: float = Field(0.1, ge=0.0)
    hallucination_base: float = Field(0.02, ge=0.0, le=1.0)


class SystemsConfig(BaseModel):
    power: float = Field(100.0, ge=0.0)
    sanity: float = Field(100.0, ge=0.0)
    hour_start: float = Field(0.0, ge=0.0)
    hour_end: float = Field(6.0, ge=0.0)
    power_drain_base: float = Field(0.08, ge=0.0)
    power_drain_door: float = Field(0.18, ge=0.0)
    power_drain_light: float = Field(0.12, ge=0.0)
    power_drain_camera: float = Field(0.06, ge=0.0)
    sanity_drain_stale: float = Field(0.05, ge=0.0)
    sanity_drain_jump: float = Field(5.0, ge=0.0)


class CameraConfig(BaseModel):
    rooms: List[str]
    switch_latency: float = Field(0.8, ge=0.0)
    stale_threshold: float = Field(5.0, ge=0.0)


class GameConfig(BaseModel):
    night_name: str
    puppets: List[PuppetConfig]
    director: DirectorConfig
    systems: SystemsConfig
    cameras: CameraConfig
    rng_seed: Optional[int] = None
    fps: int = Field(6, ge=1, le=30)


class TuningConfig(BaseModel):
    seeds: List[int]
    policy: str = "random"
    runs: int = Field(100, ge=1)


class NightConfig(BaseModel):
    game: GameConfig
    tuning: Optional[TuningConfig] = None
    metadata: Dict[str, str] = {}
