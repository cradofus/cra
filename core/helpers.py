from __future__ import annotations

from dataclasses import dataclass
from enum import Enum


class HelperType(str, Enum):
    UNDO = "undo"
    HINT = "hint"
    SHUFFLE = "shuffle"


@dataclass(slots=True)
class HelperConfig:
    cooldown_turns: int = 0
    cost: int = 0


@dataclass(slots=True)
class HelperState:
    config: HelperConfig
    cooldown_remaining: int = 0

    def can_use(self) -> bool:
        return self.cooldown_remaining <= 0

    def start_cooldown(self) -> None:
        self.cooldown_remaining = max(0, self.config.cooldown_turns)

    def tick(self) -> None:
        if self.cooldown_remaining > 0:
            self.cooldown_remaining -= 1
