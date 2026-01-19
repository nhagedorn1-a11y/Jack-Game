"""Base render adapter interfaces."""
from __future__ import annotations

from typing import Protocol

from happy_puppet.engine.state import GameState


class RenderAdapter(Protocol):
    def render(self, state: GameState) -> None:
        ...
