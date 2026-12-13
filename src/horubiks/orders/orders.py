import json
import random
from pathlib import Path

from horubiks.core.move import MOVES, Move

N_MAX = 10
ITERATIONS = 10_000
OUTPUT = Path(__file__).parent / "output"
DATA = OUTPUT / "orders.json"


def order(c: Move) -> int:
    power, k = c, 1
    while not power.perm.is_identity():
        power, k = power * c, k + 1
    return k


def sample(rng: random.Random) -> tuple[int, int, int]:
    n = rng.randint(1, N_MAX)
    c = Move.identity()
    for move in rng.choices(list(MOVES.values()), k=n):
        c = c * move
    return hash(c), n, order(c)


def load() -> dict[str, list[int]]:
    return json.loads(DATA.read_text()) if DATA.exists() else {}


def save(data: dict[str, list[int]]) -> None:
    OUTPUT.mkdir(exist_ok=True)
    DATA.write_text(json.dumps(data))


def collect(data: dict[str, list[int]], iterations: int, rng: random.Random) -> None:
    for i in range(iterations):
        h, n, k = sample(rng)
        key = str(h)
        if key not in data or n < data[key][0]:
            data[key] = [n, k]
        if (i + 1) % 1000 == 0:
            print(f"  {i + 1}/{iterations}, {len(data)} distinct combinations")


def plot(data: dict[str, list[int]], path: Path) -> None:
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    rng = random.Random(0)
    ns = [n + rng.uniform(-0.3, 0.3) for n, _ in data.values()]
    ks = [k for _, k in data.values()]

    fig, ax = plt.subplots(figsize=(10, 5.5))
    ax.scatter(ns, ks, s=10, color="#257de0", alpha=0.25, linewidths=0)
    ax.set_yscale("log")
    ax.set_xlabel("n (smallest number of moves found)")
    ax.set_ylabel("k (order of the combination)")
    ax.set_title(f"{len(data)} distinct combinations", fontsize=11)
    ax.grid(axis="y", color="#e5e5e5", linewidth=0.8, which="both")
    ax.set_axisbelow(True)
    for side in ("top", "right"):
        ax.spines[side].set_visible(False)
    fig.tight_layout()
    fig.savefig(path, dpi=130)
    plt.close(fig)
    print(f"Plot saved at {path}")


def main() -> None:
    data = load()
    print(f"Loaded {len(data)} combinations from {DATA}")
    try:
        collect(data, ITERATIONS, random.Random())
    finally:
        save(data)
        print(f"Saved {len(data)} combinations to {DATA}")
    plot(data, OUTPUT / "orders.png")


if __name__ == "__main__":
    main()
