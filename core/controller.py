from __future__ import annotations

from collections.abc import Callable

from .helpers import HelperType
from .models import Tile
from .service import GameService, MoveResult
from .state import GameState


class GameController:
    def __init__(
        self,
        service: GameService,
        *,
        on_state_changed: Callable[[GameState], None] | None = None,
    ) -> None:
        self.service = service
        self._on_state_changed = on_state_changed

    @property
    def state(self) -> GameState:
        return self.service.state

    def _emit(self) -> None:
        if self._on_state_changed:
            self._on_state_changed(self.service.state)

    def select_stack(self, stack_index: int) -> MoveResult:
        result = self.service.move_tile_from_stack(stack_index)
        self._emit()
        return result

    def use_undo(self) -> bool:
        ok = self.service.undo()
        if ok:
            self._emit()
        return ok

    def use_hint(self) -> tuple[int, Tile] | None:
        hint = self.service.get_hint()
        if hint is not None:
            self._emit()
        return hint

    def use_shuffle(self) -> bool:
        ok = self.service.shuffle_board()
        if ok:
            self._emit()
        return ok

    def can_use(self, helper_type: HelperType) -> bool:
        return self.service.can_use_helper(helper_type)
