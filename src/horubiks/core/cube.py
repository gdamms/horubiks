from __future__ import annotations

from collections.abc import Mapping
from typing import TYPE_CHECKING, Self

from .perm import Perm
from .types import N_STICKERS, Color, Pos

if TYPE_CHECKING:
    from .move import Move


PALETTE: tuple[Color, ...] = ("white", "blue", "red", "green", "orange", "yellow")


class Cube:

    __slots__ = ("perm", "palette")

    def __init__(
        self,
        perm: Perm | tuple[Pos, ...] | Mapping[Pos, Pos],
        palette: tuple[Color, ...] = PALETTE,
    ):
        self.perm = perm if isinstance(perm, Perm) else Perm(perm, N_STICKERS)
        self.palette = palette

    @classmethod
    def solved(cls, palette: tuple[Color, ...] = PALETTE) -> Self:
        return cls(Perm.identity(N_STICKERS), palette)

    def apply(self, move: Move) -> Cube:
        return Cube(self.perm * move.perm, self.palette)

    def is_solved(self) -> bool:
        return self.perm.is_identity()

    def color(self, pos: Pos) -> Color:
        return self.palette[self.perm[pos] // 9]

    def stickers(self) -> tuple[Color, ...]:
        return tuple(self.palette[src // 9] for src in self.perm)

    def net(self) -> str:
        letters = [c[0].upper() for c in self.stickers()]

        def row(face: int, r: int) -> str:
            start = 9 * face + 3 * r
            return "".join(letters[start : start + 3])

        top = ["   " + row(0, r) for r in range(3)]
        middle = ["".join(row(f, r) for f in (2, 1, 4, 3)) for r in range(3)]
        bottom = ["   " + row(5, r) for r in range(3)]
        return "\n".join(top + middle + bottom)

    def __str__(self) -> str:
        return self.net()

    def __eq__(self, other: object) -> bool:
        return isinstance(other, Cube) and self.perm == other.perm

    def __hash__(self) -> int:
        return hash(self.perm)

    def __repr__(self) -> str:
        return f"Cube({self.perm!r})"
