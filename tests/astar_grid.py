import math
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

from horubiks.solvers.astar.astar import bidirectional_astar

MAP = [
    "............",
    "...#G.......",
    "...######...",
    "............",
    "........S...",
    "............",
]
HEIGHT, WIDTH = len(MAP), len(MAP[0])
CELLS = {(x, y): c for y, row in enumerate(MAP) for x, c in enumerate(row)}
START = next(cell for cell, c in CELLS.items() if c == "S")
GOAL = next(cell for cell, c in CELLS.items() if c == "G")


def is_free(cell):
    return cell in CELLS and CELLS[cell] != "#"


def neighbors(cell):
    x, y = cell
    for dx in (-1, 0, 1):
        for dy in (-1, 0, 1):
            if (dx, dy) == (0, 0) or not is_free((x + dx, y + dy)):
                continue
            if dx and dy:
                if not (is_free((x + dx, y)) and is_free((x, y + dy))):
                    continue
                yield (dx, dy), (x + dx, y + dy), math.sqrt(2)
            else:
                yield (dx, dy), (x + dx, y + dy), 1


def reverse_neighbors(cell):
    return [((-dx, -dy), prev, cost) for (dx, dy), prev, cost in neighbors(cell)]


def octile(a, b):
    dx, dy = abs(a[0] - b[0]), abs(a[1] - b[1])
    return dx + dy + (math.sqrt(2) - 2) * min(dx, dy)


# --- drawing ---

SIZE = 64
BLUE, WALL, GRID = (40, 90, 220), (50, 50, 50), (190, 190, 190)
FORWARD = {"open": (70, 200, 90), "closed": (225, 70, 70)}
BACKWARD = {"open": (170, 235, 180), "closed": (245, 175, 175)}
SMALL = ImageFont.load_default(size=14)
BIG = ImageFont.load_default(size=22)


def draw_frame(forward, backward, path=None):
    image = Image.new("RGB", (WIDTH * SIZE, HEIGHT * SIZE), "white")
    draw = ImageDraw.Draw(image)
    open_nodes = [id(n) for side in (forward, backward) for n in side.open]

    for (x, y), c in CELLS.items():
        left, top = x * SIZE, y * SIZE
        node, colors = None, None
        if (x, y) in forward.known:
            node, colors = forward.known[x, y], FORWARD
        elif (x, y) in backward.known:
            node, colors = backward.known[x, y], BACKWARD

        fill, ink = "white", "black"
        if c == "#":
            fill = WALL
        elif c in "SG":
            fill, ink = BLUE, "white"
        elif node:
            fill = colors["open" if id(node) in open_nodes else "closed"]
        draw.rectangle([left, top, left + SIZE, top + SIZE], fill=fill, outline=GRID)

        if node and c != "#":
            draw.text((left + 4, top + 3), f"{node.g:.1f}", font=SMALL, fill=ink)
            draw.text((left + SIZE - 4, top + 3), f"{node.h:.1f}", font=SMALL, fill=ink, anchor="ra")
            draw.text((left + SIZE / 2, top + SIZE / 2 + 6), f"{node.f:.1f}", font=BIG, fill=ink, anchor="mm")

    if path:
        draw.line([(x * SIZE + SIZE / 2, y * SIZE + SIZE / 2) for x, y in path],
                  fill=(255, 190, 0), width=6, joint="curve")
    return image


frames = []
last = []


def on_step(forward, backward):
    last[:] = [forward, backward]
    frames.append(draw_frame(forward, backward))


actions, cost = bidirectional_astar(
    START, GOAL, neighbors, reverse_neighbors,
    lambda c: octile(c, GOAL), lambda c: octile(c, START),
    on_step=on_step,
)

path = [START]
for dx, dy in actions:
    path.append((path[-1][0] + dx, path[-1][1] + dy))
frames.append(draw_frame(last[0], last[1], path))

output = Path(__file__).parent / "output" / "astar_grid.gif"
output.parent.mkdir(exist_ok=True)
frames[0].save(output, save_all=True, append_images=frames[1:], loop=0,
               duration=[250] * (len(frames) - 1) + [3000])
print(f"GIF saved at {output}")
