import random

from happy_puppet.engine.ai import init_director, init_puppets
from happy_puppet.engine.config import CameraConfig, DirectorConfig, GameConfig, PuppetConfig, SystemsConfig
from happy_puppet.engine.rules import tick
from happy_puppet.engine.state import CameraState, GameState, PlayerAction, SystemsState


def build_config() -> GameConfig:
    puppets = [
        PuppetConfig(name="Marion", start_room="Stage", path=["Stage", "Office"], aggression=0.4),
    ]
    return GameConfig(
        night_name="Night 1",
        puppets=puppets,
        director=DirectorConfig(),
        systems=SystemsConfig(),
        cameras=CameraConfig(rooms=["Stage", "Office"]),
        rng_seed=123,
        fps=6,
    )


def build_state(config: GameConfig) -> GameState:
    systems = SystemsState(
        power=config.systems.power,
        sanity=config.systems.sanity,
        time_hours=config.systems.hour_start,
        left_door_closed=False,
        right_door_closed=False,
        left_light_on=False,
        right_light_on=False,
        music_box_on=False,
        camera_view=None,
        camera_latency=0.0,
    )
    cameras = CameraState(
        staleness={room: 0.0 for room in config.cameras.rooms},
        last_frame_id={room: 0 for room in config.cameras.rooms},
    )
    return GameState(
        puppets=init_puppets(config.puppets),
        systems=systems,
        director=init_director(config.director),
        cameras=cameras,
        office_alert=0.0,
        game_over=False,
        win=False,
    )


def test_determinism_with_seed():
    config = build_config()
    action = PlayerAction(
        left_door_closed=False,
        right_door_closed=False,
        left_light_on=False,
        right_light_on=False,
        music_box_on=False,
        camera_view=None,
        view_camera=False,
    )
    rng_a = random.Random(42)
    rng_b = random.Random(42)
    state_a = build_state(config)
    state_b = build_state(config)
    for _ in range(30):
        state_a = tick(state_a, action, 1.0 / config.fps, rng_a, config)
        state_b = tick(state_b, action, 1.0 / config.fps, rng_b, config)

    assert state_a == state_b
