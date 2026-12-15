import random

from horubiks.orders.orders import load


def ask(name: str) -> int | None:
    while True:
        text = input(f"{name} (vide = peu importe) : ").strip()
        if not text:
            return None
        if text.isdecimal():
            return int(text)
        print("  il faut un nombre entier")


def main() -> None:
    entries = [e for e in load().values() if len(e) == 3]
    print(f"{len(entries)} combinaisons, Ctrl-D pour quitter")
    while True:
        try:
            n, k = ask("\nn"), ask("k")
        except (EOFError, KeyboardInterrupt):
            print()
            return

        found = [e for e in entries if n in (None, e[0]) and k in (None, e[1])]
        if found:
            shortest = min(e[0] for e in found)
            length, order, moves = random.choice([e for e in found if e[0] == shortest])
            print(f"{moves or '(aucun coup)'}   (n={length}, k={order}, {len(found)} possibles)")
            continue

        print("aucune combinaison trouvée")
        if n is not None and (ks := sorted({e[1] for e in entries if e[0] == n})):
            print(f"k disponibles pour n={n} : {', '.join(map(str, ks))}")
        if k is not None and (ns := sorted({e[0] for e in entries if e[1] == k})):
            print(f"n disponibles pour k={k} : {', '.join(map(str, ns))}")


if __name__ == "__main__":
    main()
