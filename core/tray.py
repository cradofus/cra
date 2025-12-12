from __future__ import annotations

from collections import Counter
from dataclasses import dataclass, field

from .models import Tile


@dataclass(slots=True)
class HoldingTray:
    capacity: int = 7
    slots: list[Tile] = field(default_factory=list)

    def size(self) -> int:
        return len(self.slots)

    def count_kind(self, kind: str) -> int:
        return sum(1 for t in self.slots if t.kind == kind)

    def add(self, tile: Tile) -> None:
        self.slots.append(tile)

    def clear_triples(self) -> list[str]:
        cleared: list[str] = []

        while True:
            counts: Counter[str] = Counter(t.kind for t in self.slots)
            triple_kind = next((k for k, v in counts.items() if v >= 3), None)
            if triple_kind is None:
                break

            to_remove = 3
            new_slots: list[Tile] = []
            for t in self.slots:
                if t.kind == triple_kind and to_remove > 0:
                    to_remove -= 1
                    continue
                new_slots.append(t)
            self.slots = new_slots
            cleared.append(triple_kind)

        return cleared
