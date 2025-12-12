from __future__ import annotations

import random
from dataclasses import dataclass
from typing import Callable

from .board import Board
from .helpers import HelperConfig, HelperState, HelperType
from .models import Tile
from .state import GameState, GameStatus
from .tray import HoldingTray


@dataclass(frozen=True, slots=True)
class MoveResult:
    moved_tile: Tile
    cleared_kinds: tuple[str, ...]
    points_awarded: int
    status: GameStatus


class GameService:
    def __init__(
        self,
        state: GameState,
        *,
        base_points_per_triple: int = 100,
        rng: random.Random | None = None,
        can_pay_cost: Callable[[HelperType, int, GameState], bool] | None = None,
        apply_cost: Callable[[HelperType, int, GameState], None] | None = None,
    ) -> None:
        self.state = state
        self.base_points_per_triple = base_points_per_triple
        self.rng = rng or random.Random()
        self._history: list[GameState] = []

        self._can_pay_cost = can_pay_cost or (lambda _t, _c, _s: True)
        self._apply_cost = apply_cost or (lambda _t, _c, _s: None)

        self._ensure_default_helpers()

    @staticmethod
    def new_game(
        stacks: list[list[Tile]],
        *,
        tray_capacity: int = 7,
        helper_configs: dict[HelperType, HelperConfig] | None = None,
    ) -> "GameService":
        board = Board.from_stacks(stacks)
        tray = HoldingTray(capacity=tray_capacity)
        helpers = {}
        if helper_configs:
            helpers = {k: HelperState(config=v) for k, v in helper_configs.items()}
        state = GameState(board=board, tray=tray, helpers=helpers)
        return GameService(state)

    def _ensure_default_helpers(self) -> None:
        defaults: dict[HelperType, HelperConfig] = {
            HelperType.UNDO: HelperConfig(cooldown_turns=1, cost=0),
            HelperType.HINT: HelperConfig(cooldown_turns=0, cost=0),
            HelperType.SHUFFLE: HelperConfig(cooldown_turns=3, cost=0),
        }

        for helper_type, cfg in defaults.items():
            if helper_type not in self.state.helpers:
                self.state.helpers[helper_type] = HelperState(config=cfg)

    def _tick_cooldowns(self) -> None:
        for helper in self.state.helpers.values():
            helper.tick()

    def _push_history(self) -> None:
        self._history.append(self.state.clone())

    def _award_points_for_clear(self) -> int:
        multiplier = 1 + self.state.combo
        return self.base_points_per_triple * multiplier

    def _evaluate_status(self) -> None:
        if self.state.remaining_tiles_total() == 0:
            self.state.status = GameStatus.WON
            return

        if self.state.tray.size() > self.state.tray.capacity:
            self.state.status = GameStatus.LOST
            return

        self.state.status = GameStatus.ACTIVE

    def move_tile_from_stack(self, stack_index: int) -> MoveResult:
        if self.state.status != GameStatus.ACTIVE:
            raise RuntimeError("Game is not active")

        self._push_history()

        moved_tile = self.state.board.pop_from_stack(stack_index)
        self.state.tray.add(moved_tile)

        cleared = self.state.tray.clear_triples()
        points_awarded = 0

        if cleared:
            for _kind in cleared:
                points_awarded += self._award_points_for_clear()
                self.state.combo += 1
        else:
            self.state.combo = max(0, self.state.combo - 1)

        self.state.score += points_awarded

        self._evaluate_status()

        self.state.turn += 1
        self._tick_cooldowns()

        return MoveResult(
            moved_tile=moved_tile,
            cleared_kinds=tuple(cleared),
            points_awarded=points_awarded,
            status=self.state.status,
        )

    def can_use_helper(self, helper_type: HelperType) -> bool:
        helper = self.state.helpers[helper_type]
        return helper.can_use() and self._can_pay_cost(helper_type, helper.config.cost, self.state)

    def undo(self) -> bool:
        helper = self.state.helpers[HelperType.UNDO]
        if not helper.can_use():
            return False
        if not self._can_pay_cost(HelperType.UNDO, helper.config.cost, self.state):
            return False
        if not self._history:
            return False

        previous = self._history.pop()
        self.state = previous
        self._ensure_default_helpers()

        self._apply_cost(HelperType.UNDO, helper.config.cost, self.state)
        self.state.helpers[HelperType.UNDO].start_cooldown()
        return True

    def get_hint(self) -> tuple[int, Tile] | None:
        helper = self.state.helpers[HelperType.HINT]
        if not helper.can_use():
            return None
        if not self._can_pay_cost(HelperType.HINT, helper.config.cost, self.state):
            return None

        exposed = self.state.board.exposed_tiles()
        if not exposed:
            return None

        preferred = next(
            (
                (i, tile)
                for i, tile in exposed
                if self.state.tray.count_kind(tile.kind) == 2
            ),
            None,
        )

        hint = preferred or exposed[0]

        self._apply_cost(HelperType.HINT, helper.config.cost, self.state)
        self.state.helpers[HelperType.HINT].start_cooldown()
        return hint

    def shuffle_board(self) -> bool:
        helper = self.state.helpers[HelperType.SHUFFLE]
        if not helper.can_use():
            return False
        if not self._can_pay_cost(HelperType.SHUFFLE, helper.config.cost, self.state):
            return False

        self._push_history()

        stacks = self.state.board.stacks
        sizes = [len(s.tiles) for s in stacks]
        remaining_tiles: list[Tile] = []
        for s in stacks:
            remaining_tiles.extend(s.tiles)

        self.rng.shuffle(remaining_tiles)

        idx = 0
        for s, size in zip(stacks, sizes):
            s.tiles = remaining_tiles[idx : idx + size]
            idx += size

        self._apply_cost(HelperType.SHUFFLE, helper.config.cost, self.state)
        self.state.helpers[HelperType.SHUFFLE].start_cooldown()
        return True
