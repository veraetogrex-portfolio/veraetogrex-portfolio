"""The rules. A maze is a tree rooted at the entrance; the pen walks from fork to fork."""
import random

COLS, ROWS = 18, 11
STEP = {"left": (-1, 0), "up": (0, -1), "down": (0, 1), "right": (1, 0)}
START, EXIT = (0, 0), (COLS - 1, ROWS - 1)
SPARE = 1.6  # ink for the shortest way, plus 60% for mistakes


class Maze:
    def __init__(self, number):
        """Same number, same maze. Seeds are tried until the way out takes 8 to 13 decisions."""
        for attempt in range(10_000):
            self._grow(random.Random(number * 10_007 + attempt))
            way = self.way(EXIT)
            forks = sum(self.is_fork(c) for c in way)
            if 8 <= forks <= 13 and 60 <= len(way) <= 105:
                break
        self.ink = round((len(way) - 1) * SPARE)

    def _grow(self, rnd):
        self.parent, self.children = {START: None}, {START: []}
        stack = [START]
        while stack:
            x, y = stack[-1]
            free = [(x + a, y + b) for a, b in STEP.values()
                    if 0 <= x + a < COLS and 0 <= y + b < ROWS and (x + a, y + b) not in self.parent]
            if not free or (x, y) == EXIT:
                stack.pop()
                continue
            nxt = rnd.choice(free)
            self.parent[nxt], self.children[nxt] = (x, y), []
            self.children[(x, y)].append(nxt)
            stack.append(nxt)

    def way(self, cell):
        out = []
        while cell:
            out.append(cell)
            cell = self.parent[cell]
        return out[::-1]

    def is_fork(self, cell):
        return len(self.children[cell]) > 1


def new_round(number):
    """The first stretch has no choice in it, so it is already drawn."""
    maze, path = Maze(number), [START]
    while not maze.is_fork(path[-1]):
        path.append(maze.children[path[-1]][0])
    return {"round": number, "ink": maze.ink - len(path) + 1, "closed": [], "at": list(path[-1]),
            "strokes": [{"by": None, "cells": [list(c) for c in path], "how": "start"}]}


def direction(a, b):
    return next(k for k, v in STEP.items() if v == (b[0] - a[0], b[1] - a[1]))


def options(state, maze):
    """{direction: "go" or "back"} at the fork where the pen stands."""
    at, closed = tuple(state["at"]), {tuple(c) for c in state["closed"]}
    out = {direction(at, c): "go" for c in maze.children[at] if c not in closed}
    if any(maze.is_fork(c) for c in maze.way(at)[:-1]):
        out[direction(at, maze.parent[at])] = "back"
    return out


def play(state, maze, way, by):
    """Moves the pen. Returns "fork", "dead end", "back", "out" (solved) or "dry" (no ink left)."""
    kind = options(state, maze)[way]
    at, closed = tuple(state["at"]), {tuple(c) for c in state["closed"]}
    cells, how = [at], "fork"

    def back_up(cell):
        cell = maze.parent[cell]
        while True:
            cells.append(cell)
            if maze.is_fork(cell):
                return cell
            cell = maze.parent[cell]

    if kind == "back":
        end, how = back_up(at), "back"
    else:
        first = end = (at[0] + STEP[way][0], at[1] + STEP[way][1])
        cells.append(end)
        while end != EXIT and len(maze.children[end]) == 1:
            end = maze.children[end][0]
            cells.append(end)
        if end == EXIT:
            how = "out"
        elif not maze.children[end]:
            how = "dead end"
            closed.add(first)
            end = back_up(end)
            # a fork with nothing left to try is a dead end too
            while all(c in closed for c in maze.children[end]):
                branch = end
                end = back_up(end)
                closed.add(next(c for c in maze.children[end] if c in maze.way(branch)))
    if len(cells) - 1 > state["ink"] or (len(cells) - 1 == state["ink"] and how != "out"):
        cells, how = cells[:state["ink"] + 1], "dry"
        end = cells[-1]
    state["ink"] -= len(cells) - 1
    state["at"], state["closed"] = list(end), sorted(map(list, closed))
    state["strokes"].append({"by": by, "cells": [list(c) for c in cells], "how": how, "way": way})
    return how
