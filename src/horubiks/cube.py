from __future__ import annotations

from collections.abc import Mapping
from typing import TYPE_CHECKING, Self

from .types import Color, Pos

if TYPE_CHECKING:
    from .move import Move


N_STICKERS = 54
FACE_COLORS = ("white", "blue", "red", "green", "orange", "yellow")


class Cube:
    __slots__ = ("stickers",)

    def __init__(self, stickers: Mapping[Pos, Color]):
        self.stickers: dict[Pos, Color] = dict(stickers)

    @classmethod
    def solved(cls) -> Self:
        return cls({p: FACE_COLORS[p // 9] for p in range(N_STICKERS)})

    def apply(self, move: Move) -> Cube:
        return move(self)

    def is_solved(self) -> bool:
        return all(c == FACE_COLORS[p // 9] for p, c in self.stickers.items())

    def __getitem__(self, pos: Pos) -> Color:
        return self.stickers[pos]

    def __eq__(self, other: object) -> bool:
        return isinstance(other, Cube) and self.stickers == other.stickers

    def __hash__(self) -> int:
        return hash(frozenset(self.stickers.items()))

    def __repr__(self) -> str:
        return f"Cube({self.stickers})"
