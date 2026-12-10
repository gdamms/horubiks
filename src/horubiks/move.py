from __future__ import annotations

from collections.abc import Mapping

from .cube import Cube
from .types import Pos


class Move:
    __slots__ = ("perm",)

    def __init__(self, perm: Mapping[Pos, Pos] | None = None):
        self.perm: dict[Pos, Pos] = {d: s for d, s in (perm or {}).items() if d != s}

    @classmethod
    def identity(cls) -> 'Move':
        return cls()

    def __call__(self, state: Cube) -> Cube:
        src = self.perm
        return Cube({p: state[src.get(p, p)] for p in state.stickers})

    def __mul__(self, other: Move) -> Move:
        if not isinstance(other, Move):
            return NotImplemented
        a, b = self.perm, other.perm
        return Move({p: a.get(b.get(p, p), b.get(p, p)) for p in a.keys() | b.keys()})

    def __invert__(self) -> Move:
        return Move({s: d for d, s in self.perm.items()})

    def __pow__(self, n: int) -> Move:
        if not isinstance(n, int):
            return NotImplemented
        base = self if n >= 0 else ~self
        result = Move.identity()
        for _ in range(abs(n)):
            result = result * base
        return result

    def __eq__(self, other: object) -> bool:
        return isinstance(other, Move) and self.perm == other.perm

    def __hash__(self) -> int:
        return hash(frozenset(self.perm.items()))

    def __repr__(self) -> str:
        return f"Move({self.perm})"


White = Move(
    {
        2: 0, 5: 1, 8: 2, 1: 3, 4: 4, 7: 5,
        0: 6, 3: 7, 6: 8, 18: 9, 19: 10, 20: 11,
        27: 18, 28: 19, 29: 20, 36: 27, 37: 28, 38: 29,
        9: 36, 10: 37, 11: 38,
    }
)

Yellow = Move(
    {
        42: 15, 43: 16, 44: 17, 15: 24, 16: 25, 17: 26,
        24: 33, 25: 34, 26: 35, 33: 42, 34: 43, 35: 44,
        47: 45, 50: 46, 53: 47, 46: 48, 49: 49, 52: 50,
        45: 51, 48: 52, 51: 53,
    }
)

Green = Move(
    {
        24: 0, 21: 1, 18: 2, 51: 18, 52: 21, 53: 24,
        29: 27, 32: 28, 35: 29, 28: 30, 31: 31, 34: 32,
        27: 33, 30: 34, 33: 35, 0: 38, 1: 41, 2: 44,
        44: 51, 41: 52, 38: 53,
    }
)

Blue = Move(
    {
        36: 6, 39: 7, 42: 8, 11: 9, 14: 10, 17: 11,
        10: 12, 13: 13, 16: 14, 9: 15, 12: 16, 15: 17,
        8: 20, 7: 23, 6: 26, 47: 36, 46: 39, 45: 42,
        20: 45, 23: 46, 26: 47,
    }
)

Orange = Move(
    {
        33: 2, 30: 5, 27: 8, 2: 11, 5: 14, 8: 17,
        53: 27, 50: 30, 47: 33, 38: 36, 41: 37, 44: 38,
        37: 39, 40: 40, 43: 41, 36: 42, 39: 43, 42: 44,
        11: 47, 14: 50, 17: 53,
    }
)

Red = Move(
    {
        9: 0, 12: 3, 15: 6, 45: 9, 48: 12, 51: 15,
        20: 18, 23: 19, 26: 20, 19: 21, 22: 22, 25: 23,
        18: 24, 21: 25, 24: 26, 6: 29, 3: 32, 0: 35,
        35: 45, 32: 48, 29: 51,
    }
)

WhiteInv = ~White
YellowInv = ~Yellow
GreenInv = ~Green
BlueInv = ~Blue
OrangeInv = ~Orange
RedInv = ~Red
