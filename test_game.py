import json
import random
import tempfile
import unittest
from pathlib import Path
from unittest import mock

import draw
import play as cli
from game import COLS, EXIT, ROWS, STEP, Maze, direction, new_round, options, play


class Game(unittest.TestCase):
    def test_every_maze_is_whole_and_repeatable(self):
        for n in range(1, 60):
            m = Maze(n)
            self.assertEqual(len(m.parent), COLS * ROWS)
            self.assertEqual(m.parent, Maze(n).parent)
            self.assertTrue(8 <= sum(m.is_fork(c) for c in m.way(EXIT)) <= 13)

    def test_a_careful_player_always_gets_out(self):
        for n in range(1, 60):
            m, s = Maze(n), new_round(n)
            way, how = m.way(EXIT), None
            while how != "out":
                at = tuple(s["at"])
                how = play(s, m, direction(at, way[way.index(at) + 1]), "a")
                self.assertNotEqual(how, "dry")

    def test_random_players_never_break_the_state(self):
        ends = {"out": 0, "dry": 0}
        for n in range(1, 400):
            rnd, m, s = random.Random(n), Maze(n % 50 + 1), new_round(n % 50 + 1)
            total, how = m.ink, None
            while how not in ends:
                can = options(s, m)
                self.assertTrue(can)
                at = tuple(s["at"])
                how = play(s, m, rnd.choice(sorted(can)), "a")
                line = [tuple(c) for c in s["strokes"][-1]["cells"]]
                self.assertEqual(line[0], at)
                self.assertEqual(line[-1], tuple(s["at"]))
                for a, b in zip(line, line[1:]):
                    self.assertTrue(m.parent[a] == b or m.parent[b] == a)
                self.assertGreaterEqual(s["ink"], 0)
                self.assertEqual(s["ink"] + sum(len(k["cells"]) - 1 for k in s["strokes"]), total)
            ends[how] += 1
        self.assertGreater(ends["dry"], 300)  # clicking at random should not work


class Issues(unittest.TestCase):
    def test_issues_become_moves_and_get_answers(self):
        m, s = Maze(1), new_round(1)
        way, wall = next(iter(options(s, m))), next(w for w in STEP if w not in options(s, m))
        issue = lambda n, title, by="ann", **k: {"number": n, "title": title, "user": {"login": by}, **k}
        inbox = [issue(1, f"maze 1.1 {wall}"), issue(2, f"maze 1.1 {way}", "x" * 39), issue(3, f"maze 1.1 {way}"),
                 issue(4, "maze 1.2 left; echo hi"), issue(5, "hello"), issue(6, f"maze 1.2 {way}", pull_request={})]
        sent = []

        def api(path, method="GET", **body):
            sent.append((method, path, body))
            return inbox
        with tempfile.TemporaryDirectory() as tmp:
            for d in ("data", "assets"):
                (Path(tmp) / d).mkdir()
            render = draw.render
            with mock.patch.multiple(cli, ROOT=Path(tmp), api=api, ANSWERS=Path(tmp) / "a.json"), \
                 mock.patch.multiple(draw, render=lambda st, t: render(st, t, tmp), load=lambda name, default: default):
                with mock.patch("sys.argv", ["play.py"]):
                    cli.main()
                state = json.loads((Path(tmp) / "data" / "state.json").read_text())
                with mock.patch("sys.argv", ["play.py", "--answer"]):
                    cli.main()
        self.assertEqual([k["by"] for k in state["strokes"]], [None, "x" * 39])
        self.assertEqual([p for meth, p, _ in sent if meth == "PATCH"], ["/issues/1", "/issues/2", "/issues/3"])
        words = [b["body"] for meth, _, b in sent if meth == "POST"]
        self.assertIn("wall", words[0])
        self.assertIn("before you", words[2])


if __name__ == "__main__":
    unittest.main()
