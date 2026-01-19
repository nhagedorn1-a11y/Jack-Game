"""Base input adapter interfaces."""
from __future__ import annotations

from dataclasses import dataclass
from typing import Protocol

from happy_puppet.engine.state import PlayerAction


class InputAdapter(Protocol):
    def poll(self) -> PlayerAction:
        ...


@dataclass
class StaticInputAdapter:
    action: PlayerAction

    def poll(self) -> PlayerAction:
        return self.action
