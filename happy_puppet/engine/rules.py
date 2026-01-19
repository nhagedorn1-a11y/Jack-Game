"""Core update loop and system rules."""
from __future__ import annotations

from dataclasses import replace
from typing import Dict
import copy
import random

from .ai import update_director, update_puppets
from .config import GameConfig, PuppetConfig
from .state import CameraState, GameState, PlayerAction, SystemsState


OFFICE_ROOM = "Office"


def _power_drain(systems: SystemsState, config: GameConfig, dt: float) -> float:
    drain = config.systems.power_drain_base
    if systems.left_door_closed:
        drain += config.systems.power_drain_door
    if systems.right_door_closed:
        drain += config.systems.power_drain_door
    if systems.left_light_on:
        drain += config.systems.power_drain_light
    if systems.right_light_on:
        drain += config.systems.power_drain_light
    if systems.camera_view:
        drain += config.systems.power_drain_camera
    return drain * dt


def _update_camera_state(
    cameras: CameraState,
    systems: SystemsState,
    config: GameConfig,
    dt: float,
) -> CameraState:
    staleness = dict(cameras.staleness)
    last_frame_id = dict(cameras.last_frame_id)
    for room in config.cameras.rooms:
        staleness[room] = staleness.get(room, 0.0) + dt
    if systems.camera_view:
        if systems.camera_latency <= 0.0:
            staleness[systems.camera_view] = 0.0
            last_frame_id[systems.camera_view] = last_frame_id.get(systems.camera_view, 0) + 1
    return CameraState(staleness=staleness, last_frame_id=last_frame_id)


def _update_systems(
    systems: SystemsState,
    action: PlayerAction,
    config: GameConfig,
    dt: float,
) -> SystemsState:
    camera_view = action.camera_view if action.view_camera else None
    camera_latency = systems.camera_latency
    if camera_view != systems.camera_view:
        camera_latency = config.cameras.switch_latency
    else:
        camera_latency = max(0.0, camera_latency - dt)

    power = max(0.0, systems.power - _power_drain(systems, config, dt))
    stale_penalty = 0.0
    if camera_view and systems.camera_latency > 0.0:
        stale_penalty = config.systems.sanity_drain_stale * dt
    sanity = max(0.0, systems.sanity - stale_penalty)

    time_hours = systems.time_hours + dt / 60.0

    return SystemsState(
        power=power,
        sanity=sanity,
        time_hours=time_hours,
        left_door_closed=action.left_door_closed,
        right_door_closed=action.right_door_closed,
        left_light_on=action.left_light_on,
        right_light_on=action.right_light_on,
        music_box_on=action.music_box_on,
        camera_view=camera_view,
        camera_latency=camera_latency,
    )


def _office_breached(position: str, systems: SystemsState) -> bool:
    position_lower = position.lower()
    if "left" in position_lower and systems.left_door_closed:
        return False
    if "right" in position_lower and systems.right_door_closed:
        return False
    return OFFICE_ROOM.lower() in position_lower


def _check_game_over(puppets: Dict[str, PuppetConfig], state: GameState) -> bool:
    for puppet in state.puppets.values():
        if _office_breached(puppet.position, state.systems):
            return True
    if state.systems.power <= 0.0 or state.systems.sanity <= 0.0:
        return True
    return False


def tick(
    state: GameState,
    action: PlayerAction,
    dt: float,
    rng: random.Random,
    config: GameConfig,
) -> GameState:
    """Pure update tick: no side effects, no mutation of input state."""
    current = copy.deepcopy(state)
    systems = _update_systems(current.systems, action, config, dt)
    director = update_director(current.director, systems, config.director, dt)
    puppet_configs = {puppet.name: puppet for puppet in config.puppets}
    puppets = update_puppets(current.puppets, systems, director, puppet_configs, dt, rng)

    cameras = _update_camera_state(current.cameras, systems, config, dt)

    office_alert = min(1.0, current.office_alert + director.tension * dt * 0.1)

    next_state = GameState(
        puppets=puppets,
        systems=systems,
        director=director,
        cameras=cameras,
        office_alert=office_alert,
        game_over=False,
        win=False,
        event_index=current.event_index + 1,
        metadata=dict(current.metadata),
    )

    game_over = _check_game_over(puppet_configs, next_state)
    win = systems.time_hours >= config.systems.hour_end

    if game_over:
        next_state = replace(next_state, game_over=True)
    if win and not game_over:
        next_state = replace(next_state, win=True)

    return next_state
