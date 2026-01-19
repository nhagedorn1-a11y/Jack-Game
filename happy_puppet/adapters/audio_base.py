"""Base audio adapter interfaces."""
from __future__ import annotations

from typing import Protocol


class AudioAdapter(Protocol):
    def play(self, cue: str) -> None:
        ...
