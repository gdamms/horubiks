import re
import sys

from horubiks.core.move import MOVES, Move
from horubiks.orders.orders import order

MAX_DEPTH = 10
IMAGES = {name: move.perm.images for name, move in MOVES.items()}


def inverse(name: str) -> str:
    return name[0] if name.endswith("'") else name + "'"


def parse(text: str) -> list[str]:
    text = "".join(text.upper().replace("’", "'").split())
    if not re.fullmatch(r"([WYGBOR]['2]?)*", text):
        raise ValueError("coups possibles : W Y G B O R, suivis de ' (inverse) ou 2 (demi-tour)")
    names = []
    for token in re.findall(r"[WYGBOR]['2]?", text):
        names += [token[0]] * 2 if token.endswith("2") else [token]
    return names


def expand(frontier: list, parents: dict) -> list:
    next_frontier = []
    for state in frontier:
        for name, images in IMAGES.items():
            child = tuple([state[i] for i in images])
            if child not in parents:
                parents[child] = (state, name)
                next_frontier.append(child)
    return next_frontier


def path(parents: dict, state) -> list[str]:
    names = []
    while parents[state] is not None:
        state, name = parents[state]
        names.append(name)
    return names


def shortest(target: Move, max_depth: int) -> list[str] | None:
    start, end = Move.identity().perm.images, target.perm.images
    if start == end:
        return []
    sides = [({start: None}, [start]), ({end: None}, [end])]
    for depth in range(max_depth):
        parents, frontier = sides[depth % 2]
        frontier = expand(frontier, parents)
        sides[depth % 2] = parents, frontier
        other = sides[1 - depth % 2][0]
        meet = next((s for s in frontier if s in other), None)
        if meet is not None:
            return path(sides[0][0], meet)[::-1] + [inverse(m) for m in path(sides[1][0], meet)]
    return None


def analyze(names: list[str]) -> None:
    c = Move.identity()
    for name in names:
        c = c * MOVES[name]
    print(f"k = {order(c)}")

    length = len(names)
    found = shortest(c, min(MAX_DEPTH, length))
    if found is not None:
        print(f"n = {len(found)}   {' '.join(found) or '(aucun coup)'}")
    elif length <= MAX_DEPTH + 2:
        print(f"n = {length}   (déjà la plus courte)")
    else:
        low = MAX_DEPTH + 1 + (MAX_DEPTH + 1 - length) % 2
        high = min(length, 26 - length % 2)
        print(f"n entre {low} et {high}   (recherche exacte limitée à {MAX_DEPTH} coups)")


def main() -> None:
    if len(sys.argv) > 1:
        texts = [" ".join(sys.argv[1:])]
    else:
        texts = iter(lambda: input("\ncombinaison (Ctrl-D pour quitter) : "), None)
    try:
        for text in texts:
            try:
                analyze(parse(text))
            except ValueError as e:
                print(e)
    except (EOFError, KeyboardInterrupt):
        print()


if __name__ == "__main__":
    main()
