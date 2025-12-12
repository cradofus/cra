import unittest

from core.board import Board
from core.helpers import HelperType
from core.models import Tile
from core.service import GameService
from core.state import GameState, GameStatus
from core.tray import HoldingTray


def tiles_from_kinds(kinds: list[str], start_id: int = 1) -> list[Tile]:
    return [Tile(kind=k, id=start_id + i) for i, k in enumerate(kinds)]


class TestCoreGameLoop(unittest.TestCase):
    def test_move_clears_triple_and_awards_points(self) -> None:
        stack_tiles = [tiles_from_kinds(["A"], start_id=10)]
        board = Board.from_stacks(stack_tiles)
        tray = HoldingTray(capacity=7, slots=tiles_from_kinds(["A", "A"], start_id=1))
        state = GameState(board=board, tray=tray)
        service = GameService(state)

        result = service.move_tile_from_stack(0)

        self.assertEqual(result.moved_tile.kind, "A")
        self.assertEqual(result.cleared_kinds, ("A",))
        self.assertEqual(result.points_awarded, 100)
        self.assertEqual(service.state.score, 100)
        self.assertEqual(service.state.combo, 1)
        self.assertEqual(service.state.tray.size(), 0)
        self.assertEqual(service.state.status, GameStatus.WON)

    def test_tray_overflow_causes_loss(self) -> None:
        board = Board.from_stacks([tiles_from_kinds(["Z"], start_id=100)])
        tray = HoldingTray(
            capacity=7,
            slots=tiles_from_kinds(["A", "B", "C", "D", "E", "F", "G"], start_id=1),
        )
        state = GameState(board=board, tray=tray)
        service = GameService(state)

        result = service.move_tile_from_stack(0)

        self.assertEqual(result.status, GameStatus.LOST)
        self.assertEqual(service.state.status, GameStatus.LOST)
        self.assertEqual(service.state.tray.size(), 8)

    def test_combo_multiplier_decays_on_non_clear_move(self) -> None:
        board = Board.from_stacks(
            [
                tiles_from_kinds(["A"], start_id=10),
                tiles_from_kinds(["B"], start_id=20),
                tiles_from_kinds(["C"], start_id=30),
            ]
        )
        tray = HoldingTray(capacity=7, slots=tiles_from_kinds(["A", "A", "C", "C"], start_id=1))
        state = GameState(board=board, tray=tray)
        service = GameService(state)

        service.move_tile_from_stack(0)  # clears A triple: +100, combo=1
        self.assertEqual(service.state.score, 100)
        self.assertEqual(service.state.combo, 1)

        service.move_tile_from_stack(1)  # no clear: combo decays to 0
        self.assertEqual(service.state.combo, 0)

        service.move_tile_from_stack(2)  # clears C triple with multiplier 1: +100
        self.assertEqual(service.state.score, 200)
        self.assertEqual(service.state.combo, 1)

    def test_helpers_undo_and_shuffle_cooldown(self) -> None:
        board = Board.from_stacks(
            [
                tiles_from_kinds(["A", "B", "C", "D"], start_id=1),
            ]
        )
        tray = HoldingTray(capacity=20)
        state = GameState(board=board, tray=tray)
        service = GameService(state)

        self.assertTrue(service.can_use_helper(HelperType.UNDO))
        service.move_tile_from_stack(0)
        self.assertEqual(service.state.tray.size(), 1)

        self.assertTrue(service.undo())
        self.assertEqual(service.state.tray.size(), 0)
        self.assertEqual(service.state.board.remaining_tiles(), 4)

        # Undo has a default 1-turn cooldown.
        self.assertFalse(service.undo())

        # One move advances cooldowns.
        service.move_tile_from_stack(0)
        self.assertTrue(service.undo())

        # Shuffle has a default 3-turn cooldown.
        self.assertTrue(service.shuffle_board())
        self.assertFalse(service.shuffle_board())

        service.move_tile_from_stack(0)
        service.move_tile_from_stack(0)
        service.move_tile_from_stack(0)

        self.assertTrue(service.shuffle_board())

    def test_hint_prefers_move_that_completes_triple(self) -> None:
        board = Board.from_stacks(
            [
                tiles_from_kinds(["X"], start_id=1),
                tiles_from_kinds(["Y"], start_id=2),
            ]
        )
        tray = HoldingTray(capacity=7, slots=tiles_from_kinds(["X", "X"], start_id=10))
        state = GameState(board=board, tray=tray)
        service = GameService(state)

        hint = service.get_hint()

        self.assertIsNotNone(hint)
        assert hint is not None
        stack_index, tile = hint
        self.assertEqual(stack_index, 0)
        self.assertEqual(tile.kind, "X")


if __name__ == "__main__":
    unittest.main()
