from __future__ import annotations

import copy
from dataclasses import dataclass, field
from enum import Enum

from .board import Board
from .helpers import HelperState, HelperType
from .tray import HoldingTray


class GameStatus(str, Enum):
    ACTIVE = "active"
    WON = "won"
    LOST = "lost"


@dataclass(slots=True)
class GameState:
    board: Board
    tray: HoldingTray
    score: int = 0
    combo: int = 0
    turn: int = 0
    status: GameStatus = GameStatus.ACTIVE
    helpers: dict[HelperType, HelperState] = field(default_factory=dict)

    def clone(self) -> "GameState":
        return copy.deepcopy(self)

    def remaining_tiles_total(self) -> int:
        return self.board.remaining_tiles() + self.tray.size()
