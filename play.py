#!/usr/bin/env python3
"""Plays the moves guests sent as issues, redraws the profile, answers and closes the issues.

    python3 play.py            apply every open move, oldest first
    python3 play.py --answer   after the push: comment on the issues and close them
    python3 play.py --draw     redraw only

An issue title is the whole move: "maze 3.7 left" is maze 3, move 7, go left.
"""
import json
import os
import re
import sys
import urllib.request
from pathlib import Path

import draw
from game import Maze, new_round, options, play

ROOT = Path(__file__).parent
API = f"https://api.github.com/repos/{draw.USER}/{draw.USER}"
ANSWERS = Path(os.environ.get("RUNNER_TEMP", "/tmp")) / "answers.json"
TITLE = re.compile(r"maze (\d{1,6})\.(\d{1,4}) (left|up|down|right)")
PROFILE = f"https://github.com/{draw.USER}"


def api(path, method="GET", **body):
    req = urllib.request.Request(API + path, json.dumps(body).encode() if body else None, method=method, headers={
        "Authorization": f"Bearer {os.environ['GITHUB_TOKEN']}", "Accept": "application/vnd.github+json"})
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.load(r)


def save(state, total):
    for name, data in (("state", state), ("total", total)):
        (ROOT / "data" / f"{name}.json").write_text(json.dumps(data) + "\n")


def turn(state, total, title, by):
    """Returns (state, answer). The state is a new maze when this move ended the old one."""
    number, move, way = TITLE.fullmatch(title).groups()
    maze = Maze(state["round"])
    if (int(number), int(move)) != (state["round"], len(state["strokes"])):
        return state, f"Someone moved the pen before you. Pick a new direction: {PROFILE}"
    if way not in options(state, maze):
        return state, f"There is a wall there. Pick another direction: {PROFILE}"
    how = play(state, maze, way, by)
    if by not in total["players"]:
        total["players"].append(by)
    cm = len(state["strokes"][-1]["cells"]) - 1
    if how in ("out", "dry"):
        total["solved" if how == "out" else "lost"] += 1
        (ROOT / "assets" / f"done-{state['round']}.svg").write_text(draw.finished(state, maze))
        for old in sorted((ROOT / "assets").glob("done-*.svg"), key=lambda p: int(p.stem[5:]))[:-4]:
            old.unlink()
        state = new_round(state["round"] + 1)
        return state, (f"You found the way out! The maze is on the wall now, and a new one is open: {PROFILE}" if how == "out"
                       else f"That was the last of the ink. This maze stays unsolved, a new one is open: {PROFILE}")
    return state, {"fork": f"{cm} cm further. Look: {PROFILE}",
                   "back": f"Back at the last fork, {cm} cm spent. Look: {PROFILE}",
                   "dead end": f"Dead end. {cm} cm of ink wasted, but now everyone knows. Look: {PROFILE}"}[how]


def main():
    if "--answer" in sys.argv:
        for number, words in json.loads(ANSWERS.read_text()):
            api(f"/issues/{number}/comments", "POST", body=words)
            api(f"/issues/{number}", "PATCH", state="closed")
        return
    state = draw.load("state", None) or new_round(1)
    total = draw.load("total", {"solved": 0, "lost": 0, "players": []})
    answers = []
    if "--draw" not in sys.argv:
        for issue in api("/issues?state=open&sort=created&direction=asc&per_page=100"):
            if "pull_request" not in issue and TITLE.fullmatch(issue["title"].strip()):
                state, words = turn(state, total, issue["title"].strip(), issue["user"]["login"])
                answers.append([issue["number"], words])
        ANSWERS.write_text(json.dumps(answers))
    save(state, total)
    draw.render(state, total)
    print(f"maze {state['round']}, {len(state['strokes']) - 1} moves, {state['ink']} cm left, {len(answers)} answered")


if __name__ == "__main__":
    main()
