from __future__ import annotations

from dataclasses import dataclass, field
from typing import Iterable

from .models import Tile


@dataclass(slots=True)
class TileStack:
    tiles: list[Tile] = field(default_factory=list)

    def is_empty(self) -> bool:
        return len(self.tiles) == 0

    def peek_top(self) -> Tile | None:
        return self.tiles[-1] if self.tiles else None

    def pop_top(self) -> Tile:
        if not self.tiles:
            raise IndexError("Cannot pop from an empty stack")
        return self.tiles.pop()

    def remaining(self) -> int:
        return len(self.tiles)


@dataclass(slots=True)
class Board:
    stacks: list[TileStack] = field(default_factory=list)

    def exposed_tiles(self) -> list[tuple[int, Tile]]:
        exposed: list[tuple[int, Tile]] = []
        for i, stack in enumerate(self.stacks):
            tile = stack.peek_top()
            if tile is not None:
                exposed.append((i, tile))
        return exposed

    def pop_from_stack(self, stack_index: int) -> Tile:
        return self.stacks[stack_index].pop_top()

    def remaining_tiles(self) -> int:
        return sum(stack.remaining() for stack in self.stacks)

    @classmethod
    def from_stacks(cls, stacks: Iterable[Iterable[Tile]]) -> "Board":
        return cls([TileStack(list(stack)) for stack in stacks])
