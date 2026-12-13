from __future__ import annotations

from collections.abc import Iterator, Mapping
from typing import Self

from .types import Pos


class Perm:
    __slots__ = ("images",)

    def __init__(self, perm: tuple[Pos, ...] | Mapping[Pos, Pos], n: int | None = None):
        if isinstance(perm, Mapping):
            if n is None:
                raise TypeError("a mapping perm needs its size n")
            images = tuple(perm.get(p, p) for p in range(n))
        else:
            images = tuple(perm)
            if n is not None and len(images) != n:
                raise ValueError(f"expected {n} positions, got {len(images)}")
        if sorted(images) != list(range(len(images))):
            raise ValueError(f"not a permutation: {perm}")
        self.images = images

    @classmethod
    def _unchecked(cls, images: tuple[Pos, ...]) -> Self:
        perm = object.__new__(cls)
        perm.images = images
        return perm

    @classmethod
    def identity(cls, n: int) -> Self:
        return cls._unchecked(tuple(range(n)))

    def is_identity(self) -> bool:
        return all(p == s for p, s in enumerate(self.images))

    def __mul__(self, other: Perm) -> Perm:
        if not isinstance(other, Perm):
            return NotImplemented
        a = self.images
        return Perm._unchecked(tuple(a[s] for s in other.images))

    def __invert__(self) -> Perm:
        inv = [0] * len(self.images)
        for dst, src in enumerate(self.images):
            inv[src] = dst
        return Perm._unchecked(tuple(inv))

    def __pow__(self, n: int) -> Perm:
        if not isinstance(n, int):
            return NotImplemented
        base = self if n >= 0 else ~self
        result = Perm.identity(len(self.images))
        for _ in range(abs(n)):
            result = result * base
        return result

    def __getitem__(self, pos: Pos) -> Pos:
        return self.images[pos]

    def __len__(self) -> int:
        return len(self.images)

    def __iter__(self) -> Iterator[Pos]:
        return iter(self.images)

    def __eq__(self, other: object) -> bool:
        return isinstance(other, Perm) and self.images == other.images

    def __hash__(self) -> int:
        return hash(self.images)

    def __repr__(self) -> str:
        moved = {p: s for p, s in enumerate(self.images) if p != s}
        return f"Perm({moved})"
