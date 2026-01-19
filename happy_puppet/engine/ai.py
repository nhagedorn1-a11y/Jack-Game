"""Puppet AI and director for tension modulation."""
from __future__ import annotations

from dataclasses import replace
from typing import Dict, List, Tuple
import random

from .config import PuppetConfig, DirectorConfig
from .state import DirectorState, Intent, PuppetState, SystemsState


def init_puppets(configs: List[PuppetConfig]) -> Dict[str, PuppetState]:
    puppets = {}
    for puppet in configs:
        puppets[puppet.name] = PuppetState(
            name=puppet.name,
            position=puppet.start_room,
            intent=Intent.LURK,
            cooldown=puppet.cooldown,
            aggression=puppet.aggression,
            path=list(puppet.path),
        )
    return puppets


def init_director(config: DirectorConfig) -> DirectorState:
    return DirectorState(
        tension=config.base_tension,
        quiet_time=0.0,
        hallucination_rate=config.hallucination_base,
    )


def update_director(
    director: DirectorState,
    systems: SystemsState,
    config: DirectorConfig,
    dt: float,
) -> DirectorState:
    tension = min(1.0, director.tension + config.tension_growth * dt)
    quiet_time = max(0.0, director.quiet_time + dt - config.quiet_decay * dt)
    if systems.power < 30 or systems.sanity < 40:
        tension = min(1.0, tension + 0.1 * dt)
    hallucination_rate = min(0.8, config.hallucination_base + tension * 0.3)
    return replace(
        director,
        tension=tension,
        quiet_time=quiet_time,
        hallucination_rate=hallucination_rate,
    )


def _advance_position(current: str, path: List[str]) -> Tuple[str, bool]:
    if current not in path:
        return current, False
    idx = path.index(current)
    if idx + 1 < len(path):
        return path[idx + 1], False
    return current, True


def step_puppet(
    puppet: PuppetState,
    systems: SystemsState,
    director: DirectorState,
    config: PuppetConfig,
    dt: float,
    rng: random.Random,
) -> PuppetState:
    cooldown = max(0.0, puppet.cooldown - dt)
    watched = systems.camera_view == puppet.position if systems.camera_view else False
    if watched:
        last_seen = puppet.last_seen + dt
    else:
        last_seen = max(0.0, puppet.last_seen - dt * 0.5)

    aggression = puppet.aggression + director.tension * 0.2
    aggression = max(0.0, min(1.0, aggression))
    pressure = aggression + (1.0 - systems.power / 100.0) * 0.2

    intent = puppet.intent
    position = puppet.position
    fakeout_ready = puppet.fakeout_ready

    if cooldown <= 0.0:
        if watched and last_seen > 2.0:
            if rng.random() < config.fakeout_chance:
                intent = Intent.FAKEOUT
                fakeout_ready = True
                cooldown = config.cooldown * 0.6
            else:
                intent = Intent.WAIT
                cooldown = config.cooldown * 0.8
        else:
            rush = rng.random() < config.rush_chance * (0.5 + director.tension)
            if rush:
                intent = Intent.RUSH
            else:
                intent = Intent.ADVANCE

            move_chance = min(0.9, 0.25 + pressure)
            if rng.random() < move_chance:
                position, at_office = _advance_position(position, puppet.path)
                if at_office:
                    intent = Intent.RUSH
            cooldown = config.cooldown

    if intent == Intent.FAKEOUT and fakeout_ready:
        if rng.random() < 0.5:
            intent = Intent.ADVANCE
        fakeout_ready = False

    return replace(
        puppet,
        position=position,
        intent=intent,
        cooldown=cooldown,
        last_seen=last_seen,
        fakeout_ready=fakeout_ready,
    )


def update_puppets(
    puppets: Dict[str, PuppetState],
    systems: SystemsState,
    director: DirectorState,
    configs: Dict[str, PuppetConfig],
    dt: float,
    rng: random.Random,
) -> Dict[str, PuppetState]:
    updated = {}
    for name, puppet in puppets.items():
        updated[name] = step_puppet(
            puppet=puppet,
            systems=systems,
            director=director,
            config=configs[name],
            dt=dt,
            rng=rng,
        )
    return updated
