from __future__ import annotations

from collections.abc import Callable, Hashable, Iterable


INF = float("inf")


class SearchExhausted(Exception):
    pass


class Node[S: Hashable, A]:
    def __init__(self, state: S, parent: Node | None, action: A | None, g: float, h: float):
        self.state = state
        self.parent = parent
        self.action = action
        self.g = g
        self.h = h
        self.f = g + h


class Side[S: Hashable, A]:
    def __init__(self, root: S, neighbors, heuristic):
        self.neighbors = neighbors
        self.heuristic = heuristic
        self.open: list[Node[S, A]] = [Node(root, None, None, 0, heuristic(root))]
        self.known: dict[S, Node[S, A]] = {root: self.open[0]}


def insert_sorted(open_list: list[Node], node: Node) -> None:
    i = len(open_list)
    while i > 0 and (open_list[i - 1].f, open_list[i - 1].h) > (node.f, node.h):
        i -= 1
    open_list.insert(i, node)


def actions_to_root(node: Node) -> list:
    actions = []
    while node.parent is not None:
        actions.append(node.action)
        node = node.parent
    return actions


def bidirectional_astar[S: Hashable, A](
    start: S,
    goal: S,
    neighbors: Callable[[S], Iterable[tuple[A, S, float]]],
    reverse_neighbors: Callable[[S], Iterable[tuple[A, S, float]]],
    h_forward: Callable[[S], float],
    h_backward: Callable[[S], float],
    max_nodes: int | None = None,
    on_step: Callable[[Side, Side], None] | None = None,
) -> tuple[list[A], float]:
    forward = Side(start, neighbors, h_forward)
    backward = Side(goal, reverse_neighbors, h_backward)

    best_cost = INF
    best_meeting = None
    if start == goal:
        best_cost = 0
        best_meeting = (forward.open[0], backward.open[0])

    if on_step is not None:
        on_step(forward, backward)

    expanded = 0
    while forward.open and backward.open:
        # If our best path is no worse, it is optimal.
        if best_cost <= max(forward.open[0].f, backward.open[0].f):
            break

        # Choose the side with the most promising node.
        if forward.open[0].f <= backward.open[0].f:
            side, other = forward, backward
        else:
            side, other = backward, forward

        node = side.open.pop(0)
        expanded += 1
        if max_nodes is not None and expanded > max_nodes:
            raise SearchExhausted(f"node budget ({max_nodes}) exhausted")

        for action, next_state, cost in side.neighbors(node.state):
            g = node.g + cost

            # Is node already reach for cheaper?
            old = side.known.get(next_state)
            if old is not None and old.g <= g:
                continue

            # Found a cheaper way: the old node is obsolete.
            if old is not None and old in side.open:
                side.open.remove(old)

            new = Node(next_state, node, action, g, side.heuristic(next_state))
            side.known[next_state] = new
            insert_sorted(side.open, new)

            # Check if it reaches the other side.
            other_node = other.known.get(next_state)
            if other_node is not None and new.g + other_node.g < best_cost:
                best_cost = new.g + other_node.g
                if side is forward:
                    best_meeting = (new, other_node)
                else:
                    best_meeting = (other_node, new)

        if on_step is not None:
            on_step(forward, backward)

    if best_meeting is None:
        raise SearchExhausted("the two searches never met")

    forward_node, backward_node = best_meeting
    start_to_meeting = list(reversed(actions_to_root(forward_node)))
    meeting_to_goal = actions_to_root(backward_node)
    return start_to_meeting + meeting_to_goal, best_cost
