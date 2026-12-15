import gc
import json
import random
from collections import Counter, defaultdict
from collections.abc import Iterator
from itertools import count as naturals
from math import gcd
from pathlib import Path

from horubiks.core.move import MOVES, Move

N_MAX = 20
BATCH = 1000
SAVE_EVERY = 100
MAX_ORDER = 1260
MAX_POINTS = 200
SHOWN = 5
OUTPUT = Path(__file__).parent / "output"
DATA = OUTPUT / "orders.json"
PLOT = OUTPUT / "orders.png"


def order(c: Move) -> int:
    power, k = c, 1
    while not power.perm.is_identity():
        power, k = power * c, k + 1
    return k


def sample(rng: random.Random) -> Iterator[tuple[int, int, int, str]]:
    n = rng.randint(0, N_MAX)
    c = Move.identity()
    names = rng.choices(list(MOVES), k=n)
    for name in names:
        c = c * MOVES[name]
    k = order(c)
    yield hash(c), n, k, " ".join(names)

    power = c
    for i in range(2, min(k, N_MAX // max(n, 1) + 1)):
        power = power * c
        yield hash(power), n * i, k // gcd(k, i), " ".join(names * i)


def load() -> dict[str, list]:
    return json.loads(DATA.read_text()) if DATA.exists() else {}


def save(data: dict[str, list]) -> None:
    OUTPUT.mkdir(exist_ok=True)
    tmp = DATA.with_suffix(".tmp")
    tmp.write_text(json.dumps(data))
    tmp.replace(DATA)


def count(data: dict[str, list]) -> Counter[tuple[int, int]]:
    return Counter((n, k) for n, k, *_ in data.values())


def collect(data: dict[str, list], counts: Counter, iterations: int, rng: random.Random) -> list[tuple]:
    improved = []
    for _ in range(iterations):
        for h, n, k, moves in sample(rng):
            key = str(h)
            old = data.get(key)
            if old is None or n < old[0] or (n == old[0] and len(old) == 2):
                if old is not None:
                    counts[old[0], old[1]] -= 1
                    if n < old[0]:
                        improved.append((old[0], n, k, moves))
                counts[n, k] += 1
                data[key] = [n, k, moves]
    return improved


def plot(counts: Counter[tuple[int, int]], path: Path) -> None:
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    by_n = defaultdict(list)
    for (n, k), c in sorted(counts.items()):
        if c > 0:
            by_n[n].append(k)
    xs = sorted(by_n)

    rng = random.Random(0)
    points = [
        (n + rng.uniform(-0.3, 0.3), k)
        for n in xs
        for k in by_n[n]
        for _ in range(min(counts[n, k], MAX_POINTS))
    ]

    fig, ax = plt.subplots(figsize=(3 + len(xs), 9))
    ax.scatter(*zip(*points), s=10, color="#9cc3ef", alpha=0.25, linewidths=0)

    for label, f, color, offset in (("max", max, "#0f4a96", 7), ("min", min, "#d9622b", -14)):
        ys = [f(by_n[n]) for n in xs]
        ax.plot(xs, ys, color=color, linewidth=1.5, marker="o", markersize=5, label=label)
        for x, y in zip(xs, ys):
            ax.annotate(str(y), (x, y), xytext=(0, offset), textcoords="offset points",
                        ha="center", fontsize=8, color=color,
                        bbox={"facecolor": "white", "edgecolor": "none", "pad": 0.8})

    seen = set()
    for n in xs:
        new = sorted(set(by_n[n]) - seen)
        seen.update(new)
        ax.hlines(new, n - 0.3, n + 0.3, color="#c2187a", linewidth=1.8, zorder=2.5,
                  label="k never seen for a smaller n" if n == xs[0] else None)
        y = 0
        for k in new:
            y = max(k, y * 1.13)
            ax.text(n + 0.33, y, str(k), va="center", fontsize=7.5, color="#c2187a", zorder=4,
                    bbox={"facecolor": "white", "edgecolor": "none", "pad": 0})

    ax.axhline(MAX_ORDER, color="#444444", linewidth=1.2, linestyle="--",
               label=f"theoretical max ({MAX_ORDER})")
    ax.set_xticks(xs)
    ax.set_xlim(xs[0] - 0.8, xs[-1] + 0.8)
    ax.set_yscale("log")
    ax.set_ylim(0.6, MAX_ORDER * 2)
    ax.legend(frameon=False, loc="upper center", bbox_to_anchor=(0.5, -0.07), ncol=4)
    ax.set_xlabel("n (smallest number of moves found)")
    ax.set_ylabel("k (order of the combination)")
    ax.set_title(f"{counts.total()} distinct combinations", fontsize=11)
    ax.grid(axis="y", color="#e5e5e5", linewidth=0.8, which="both")
    ax.set_axisbelow(True)
    for side in ("top", "right"):
        ax.spines[side].set_visible(False)
    fig.tight_layout()
    tmp = path.with_suffix(".tmp.png")
    fig.savefig(tmp, dpi=130)
    tmp.replace(path)
    plt.close(fig)


def main() -> None:
    data = load()
    counts = count(data)
    print(f"Loaded {len(data)} combinations from {DATA}")
    rng = random.Random()
    try:
        for i in naturals(1):
            improved = collect(data, counts, BATCH, rng)
            plot(counts, PLOT)
            # matplotlib figures are only freed by the gc, freezing keeps it from rescanning all the data
            gc.collect()
            gc.freeze()
            print(f"  batch {i}, {len(data)} distinct combinations, {len({k for (_, k), c in counts.items() if c})} orders, {len(improved)} improved")
            for old, n, k, moves in sorted(improved, key=lambda x: x[1] - x[0])[:SHOWN]:
                print(f"    n = {old} -> {n}  (k = {k})  {moves or '(no move)'}")
            if i % SAVE_EVERY == 0:
                save(data)
    except KeyboardInterrupt:
        print("Interrupted")
    finally:
        save(data)
        print(f"Saved {len(data)} combinations to {DATA}")


if __name__ == "__main__":
    main()
