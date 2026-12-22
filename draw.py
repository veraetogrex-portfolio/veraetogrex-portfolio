"""Draws the sheet of paper: assets/*.svg and README.md. Standard library only."""
import base64
import json
import random
import zlib
from html import escape
from pathlib import Path
from urllib.parse import quote

from game import COLS, ROWS, STEP, EXIT, Maze, options

ROOT = Path(__file__).parent
USER = "veraetogrex-portfolio"
REPO = f"https://github.com/{USER}/{USER}"
TELEGRAM = "https://t.me/veraetogrex"

W, CELL, LEFT, TOP = 640, 31.2, 39, 162
PAPER, INK, SOFT, RULE, RED = "#f2f4f3", "#15181c", "#5b636b", "#d5dadb", "#d8231f"
PENS = [RED, "#1c49c2", "#0b7a43", "#7a2bb0", "#c2570c", "#0a7486"]  # a guest keeps one colour

b64 = lambda name: base64.b64encode((ROOT / "fonts" / f"{name}.woff2").read_bytes()).decode()
STYLE = "".join(f"@font-face{{font-family:{n};src:url(data:font/woff2;base64,{b64(f)})}}"
                for n, f in (("H", "geist-600"), ("T", "geist-400"), ("P", "pen"))) + (
    f".h{{font-family:H,sans-serif;fill:{INK}}}.t{{font-family:T,sans-serif;fill:{SOFT}}}.p{{font-family:P,cursive}}"
    ".s{fill:none;stroke-linecap:round;stroke-linejoin:round}")


def pen(name):
    return INK if name is None else PENS[zlib.crc32(name.lower().encode()) % len(PENS)]


def smooth(points):
    d = f"M{points[0][0]:.1f} {points[0][1]:.1f}"
    for (x0, y0), (x1, y1) in zip(points[1:], points[2:] + [points[-1]]):
        d += f"Q{x0:.1f} {y0:.1f} {(x0 + x1) / 2:.1f} {(y0 + y1) / 2:.1f}"
    return d


crisp = ' shape-rendering="crispEdges"'  # no hairlines between the pieces


def sheet(h, body, label, css="", w=W, top=False, bottom=False):
    rnd = random.Random(h)
    torn = lambda xs, y, s: "".join(f"L{x} {y + s * rnd.uniform(0, 7):.1f}" for x in xs)
    xs = range(0, w + 1, 8)
    up = torn(xs, 1, 1) if top else f"L0 0L{w} 0"
    down = torn(reversed(xs), h - 1, -1) if bottom else f"L{w} {h}L0 {h}"
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img" '
            f'aria-label="{escape(label)}"><style>{STYLE}{css}</style>'
            f'<path fill="{PAPER}"{"" if top or bottom else crisp} d="M{(up + down)[1:]}Z"/>{body}</svg>\n')


def text(cls, x, y, size, s, fill="", extra=""):
    paint = f' style="fill:{fill}"' if fill else ""
    return f'<text class="{cls}" x="{x}" y="{y}" font-size="{size}"{paint} {extra}>{escape(s)}</text>'


def spot(cell, rnd=None):
    j = (lambda: rnd.uniform(-3.2, 3.2)) if rnd else (lambda: 0)
    return LEFT + (cell[0] + .5) * CELL + j(), TOP + (cell[1] + .5) * CELL + j()


def walls(maze):
    d, x1, y1 = "", LEFT + COLS * CELL, TOP + ROWS * CELL
    for x in range(COLS):
        for y in range(ROWS):
            for way in ("right", "down"):
                n = (x + STEP[way][0], y + STEP[way][1])
                if n not in maze.parent or maze.parent[n] == (x, y) or maze.parent[(x, y)] == n:
                    continue
                a, b = LEFT + x * CELL, TOP + y * CELL
                d += (f"M{a + CELL:.1f} {b:.1f}v{CELL}" if way == "right" else f"M{a:.1f} {b + CELL:.1f}h{CELL}")
    d += (f"M{LEFT} {TOP + CELL}V{y1:.1f}H{x1:.1f}M{LEFT} {TOP}H{x1:.1f}V{y1 - CELL:.1f}")  # gaps are the way in and out
    return f'<path class="s" stroke="{INK}" stroke-width="2.6" d="{d}"/>'


def line(state):
    out, last = [], len(state["strokes"]) - 1
    tail = None
    for i, s in enumerate(state["strokes"]):
        rnd = random.Random(state["round"] * 1000 + i)
        pts = [spot(c, rnd) for c in s["cells"]]
        if i == 0:
            pts.insert(0, (LEFT - 22, TOP + CELL / 2 + 3))
        if tail:
            pts[0] = tail
        if s["how"] == "out":
            x, y = spot(EXIT)
            pts += [(x + CELL * .9, y - 2), (x + CELL * 1.25, y - 12)]
        tail = pts[-1]
        colour = pen(s["by"])
        if s["how"] == "dead end":  # the pen goes right up to the wall before it turns
            far = max(range(len(s["cells"])), key=lambda k: _depth(s["cells"], k))
            pts[far:far + 1] = [pts[far]] * 3
        out.append(f'<path class="s{" now" if i == last and i else ""}" pathLength="1" stroke="{colour}" '
                   f'stroke-width="3.4" d="{smooth(pts)}"/>')
        if s["how"] == "dead end":
            x, y = pts[far]
            out.append(f'<path class="s" stroke="{colour}" stroke-width="3" d="M{x-6:.1f} {y-6:.1f}l12 12m0-12l-12 12"/>')
    return "".join(out), tail


def _depth(cells, k):
    """The turning point of a there-and-back walk is the first cell with the same neighbour on both sides."""
    return 1 if 0 < k < len(cells) - 1 and cells[k - 1] == cells[k + 1] else 0


def arrow(way, x, y, r, colour, width=4):
    dx, dy = STEP[way]
    p = lambda a, b: (x + dx * a * r - dy * b * r, y + dy * a * r + dx * b * r)
    pts = [p(-.9, .06), p(-.2, -.05), p(.9, 0)]
    head = [p(.3, -.55), p(.92, 0), p(.34, .58)]
    return (f'<path class="s" stroke="{colour}" stroke-width="{width}" d="{smooth(pts)}'
            + "M" + "L".join(f"{a:.1f} {b:.1f}" for a, b in head) + '"/>')


def said(stroke):
    """One line of the log."""
    cm = len(stroke["cells"]) - 1
    by = stroke["by"]
    who = f"@{by if len(by) < 19 else by[:17] + '..'}"
    return {"fork": f"{who} went {stroke.get('way')}, {cm} cm",
            "back": f"{who} turned back, {cm} cm",
            "dead end": f"{who} went {stroke.get('way')}: dead end, {cm} cm wasted",
            "out": f"{who} found the way out!",
            "dry": f"{who} ran out of ink"}[stroke["how"]]


NAME, ROLE = "Vyacheslav Larionov", "Systems analyst, AI engineer"
HEAD = ["I put AI agents", "to work."]
CASE = "Support for a product with 10M+ users, before me and after:"
FACTS = [("0%", "80%", "of tickets handled by AI"),
         ("1 hour+", "2 min", "response time"),
         ("65%", "85%", "customer satisfaction")]
TOOLS = "Python, TypeScript, n8n, RAG, Claude Code, Codex"
BLUE = PENS[1]
WIDTHS = json.loads((ROOT / "fonts" / "widths.json").read_text())


def width(s, font, size):
    return sum(WIDTHS[font].get(c, .5) for c in s) * size


def about():
    facts = ", ".join(f"{new} {what} (was {old})" for old, new, what in FACTS)
    return f"{NAME}. {ROLE}. {' '.join(HEAD)} {CASE} {facts}. {TOOLS}."


def intro():
    rnd, right = random.Random(12), W - 36
    size = 568 / width(HEAD[0], "geist-600", 1) * 1.045     # the line fills the sheet, tracking takes the rest
    big = f'letter-spacing="{-size * .045 / 1.9:.2f}"'
    y1, y2 = 74 + size, 74 + size * 1.98
    out = [text("h", 36, 58, 21, NAME), text("t", right, 58, 17, ROLE, extra='text-anchor="end"'),
           text("h", 33, round(y1, 1), round(size, 1), HEAD[0], extra=big),
           text("h", 33, round(y2, 1), round(size, 1), HEAD[1], extra=big)]
    # one confident stroke under "to work."
    end = 36 + width(HEAD[1], "geist-600", size) * .95
    under = [(30, y2 + 20), (120, y2 + 15), (end * .7, y2 + 13), (end + 14, y2 + 10), (end - 30, y2 + 19), (150, y2 + 27), (112, y2 + 30)]
    out.append(f'<path class="s go" pathLength="1" stroke="{RED}" stroke-width="5" d="{smooth(under)}"/>')
    y = y2 + 78
    out.append(text("t", 37, round(y, 1), 18, CASE, INK))
    for i, (old, new, what) in enumerate(FACTS):
        x, at = 36 + i * 198, 1 + i * .55
        w = width(old, "geist-600", 25)
        out.append(text("h", x, round(y + 48, 1), 25, old, "#8a9199"))
        cross = [(x - 5, y + 42 + rnd.uniform(-2, 2)), (x + w * .5, y + 38), (x + w + 8, y + 36 + rnd.uniform(-2, 2))]
        out.append(f'<path class="s go" pathLength="1" stroke="{RED}" stroke-width="3.4" d="{smooth(cross)}" style="animation-delay:{at:.2f}s"/>')
        out.append(text("p in", x - 2, round(y + 114, 1), 84, new, BLUE).replace('fill:', f'animation-delay:{at + .35:.2f}s;fill:', 1))
        out.append(text("t", x, round(y + 142, 1), 16, what))
    h = round(y + 222)
    out.append(text("t", 37, h - 36, 17, TOOLS))
    out.append(f'<path d="M36 {h - 1}.5H{right}" stroke="{RULE}"/>')
    css = (".go{stroke-dasharray:1;animation:d .55s .35s cubic-bezier(.6,0,.2,1) backwards}@keyframes d{from{stroke-dashoffset:1}}"
           f".in{{stroke:{BLUE};stroke-width:1.3;stroke-linejoin:round}}" ".in{animation:n .2s ease-out backwards}@keyframes n{from{opacity:0}}"
           "@media (prefers-reduced-motion:reduce){.go,.in{animation:none}}")
    return sheet(h, "".join(out), about(), css, top=True)


def board(state, maze):
    strokes, (x, y) = line(state)
    out = [text("h", 36, 58, 30, "Guests are drawing one line", extra='letter-spacing="-.4"'),
           text("h", 36, 94, 30, "through this maze. Your turn.", extra='letter-spacing="-.4"'),
           text("t", 37, 126, 17, "I left the pen here. Each guest takes it to the next fork."),
           walls(maze), strokes,
           f'<circle class="tip" cx="{x:.1f}" cy="{y:.1f}" r="7" fill="{pen(state["strokes"][-1]["by"])}"/>']
    base = TOP + ROWS * CELL
    out.append(text("p", LEFT + COLS * CELL - 26, base + 26, 30, "out", INK))
    # the ink: a ballpoint refill
    full, have = maze.ink, state["ink"]
    y0, long = base + 46, 300
    out.append(f'<path class="s" stroke="{INK}" stroke-width="2" d="M36 {y0}h{long}q4 0 4 4v4h12l7 3l-7 3h-12v4q0 4 -4 4h-{long}z"/>'
               f'<rect x="39" y="{y0 + 3}" width="{max(0, (long - 2) * have / full):.1f}" height="16" fill="{pen(state["strokes"][-1]["by"])}"/>')
    out.append(text("t", 372, y0 + 17, 17, f"{have} of {full} cm of ink left"))
    moves = [s for s in state["strokes"] if s["by"]][-3:]
    for i, s in enumerate(reversed(moves)):
        out.append(text("p", 38, y0 + 64 + i * 34, 32, said(s), pen(s["by"])))
    if not moves:
        out.append(text("p", 38, y0 + 64, 32, "nobody has moved yet. be the first", INK))
    css = (".now{stroke-dasharray:1;animation:d 1.6s .4s cubic-bezier(.45,0,.3,1) backwards}@keyframes d{from{stroke-dashoffset:1}}"
           ".tip{transform-box:fill-box;transform-origin:center;animation:t 1.6s 2s ease-in-out infinite}@keyframes t{50%{transform:scale(1.55);opacity:.45}}"
           "@media (prefers-reduced-motion:reduce){.now,.tip{animation:none}}")
    h = int(y0 + 82 + max(1, len(moves)) * 34 - 14)
    return sheet(h, "".join(out), f"Maze {state['round']}. {have} of {full} cm of ink left.", css)


def button(way, kind, colour):
    """A quarter of the row: a hand-drawn ring with an arrow, or empty paper with a dash."""
    rnd = random.Random(way)
    if not kind:
        return sheet(128, f'<path class="s" stroke="{RULE}" stroke-width="3" d="M68 52h24"/>', f"{way}: wall", w=160)
    import math
    ring = [(80 + (38 + rnd.uniform(-1.5, 1.5) + a * .5) * math.cos(a - 2), 50 + (36 + rnd.uniform(-1.5, 1.5) + a * .5) * math.sin(a - 2))
            for a in [k * .42 for k in range(17)]]
    word = "back" if kind == "back" else way
    body = (f'<path class="s" stroke="{INK}" stroke-width="3" d="{smooth(ring)}"/>' + arrow(way, 80, 50, 21, INK)
            + text("p", 80, 119, 32, word, INK, 'text-anchor="middle"'))
    return sheet(128, body, f"go {word}", w=160)


def score(total):
    n = len(total["players"])
    s = (f"{total['solved']} solved, {total['lost']} out of ink, {n} {'player' if n == 1 else 'players'} so far"
         if total["solved"] + total["lost"] or n else "maze number one")
    return sheet(86, f'<path d="M36 .5H{W-36}" stroke="{RULE}"/>' + text("t", 37, 42, 17, s), s, bottom=True)


def finished(state, maze):
    """A played maze without the interface, for the wall of old ones."""
    strokes, _ = line(state)
    h = ROWS * CELL + 60
    end = state["strokes"][-1]
    body = (f'<g transform="translate(0 {28 - TOP})">{walls(maze)}{strokes}</g>'
            + text("p", 38, h - 1, 34, f"no. {state['round']}: {said(end)}", pen(end["by"])))
    return sheet(int(h + 24), body, f"Maze {state['round']}: {said(end)}")


def move_link(state, way):
    title = quote(f"maze {state['round']}.{len(state['strokes'])} {way}")
    note = quote("Press the green button and the pen moves. It takes about half a minute, then reload the profile.")
    return f"{REPO}/issues/new?title={title}&body={note}"


def render(state, total, root=ROOT):
    maze, assets = Maze(state["round"]), Path(root) / "assets"
    assets.mkdir(exist_ok=True)
    can, tag = options(state, maze), f"{state['round']}-{len(state['strokes'])}"
    # a new name for every move, or browsers keep showing the old picture
    for old in assets.glob("now-*.svg"):
        old.unlink()
    files = {"board": board(state, maze), "score": score(total),
             **{w: button(w, can.get(w), INK) for w in STEP}}
    (assets / "intro.svg").write_text(intro())
    for name, svg in files.items():
        (assets / f"now-{tag}-{name}.svg").write_text(svg)
    img = lambda name, alt, w="100%": f'<img src="assets/now-{tag}-{name}.svg" width="{w}" align="top" alt="{escape(alt)}">'
    pad = "".join(f'<a href="{move_link(state, w)}">{img(w, "back" if can[w] == "back" else w, "25%")}</a>'
                  if w in can else img(w, "", "25%") for w in STEP)
    who = about()
    alt = f"Maze {state['round']}, {state['ink']} cm of ink left. The pen can go: {', '.join(can)}."
    old = sorted(assets.glob("done-*.svg"), key=lambda p: int(p.stem.split("-")[1]))[-4:][::-1]
    wall = ("\n### Already drawn\n\n<p>" + "".join(f'<img src="assets/{p.name}" width="50%" align="top" alt="Maze {p.stem[5:]}">'
                                                     for p in old) + "</p>\n") if old else ""
    (Path(root) / "README.md").write_text(f"""<p><img src="assets/intro.svg" width="100%" align="top" alt="{escape(who)}">{img("board", alt)}{pad}{img("score", "")}</p>

Pick a direction, press the green button on the next page, and the pen runs to the next fork in your colour. \
Dead ends burn ink both ways. When the ink is gone, so is the maze.

[Telegram]({TELEGRAM}) · [How it works]({REPO}/blob/main/play.py)
{wall}""")


def load(name, default):
    p = ROOT / "data" / f"{name}.json"
    return json.loads(p.read_text()) if p.exists() else default
