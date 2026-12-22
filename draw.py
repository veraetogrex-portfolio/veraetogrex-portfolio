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


NAME, ROLE = "Vyacheslav Larionov", "AI engineer, systems analyst"
HEAD = [("My AI agents", ""), ("build ", "interfaces.")]   # the second part is underlined
COUNT = "74 UI mocks in 8 weeks"
CASE = "From a brief to a screen you can click, built by agents I set up."
MODE = "right now: wiring LLMs into real workflows"
STACK = [("AI / LLM", "Claude API, OpenAI, Gemini, Whisper"), ("agents", "Claude Code, Codex CLI, n8n"),
         ("backend", "Python, FastAPI, TypeScript, Node.js"), ("data", "PostgreSQL, Qdrant, ClickHouse, Redis"),
         ("ops", "Docker, Traefik, MinIO, Grafana, Metabase")]
_GH = f"https://github.com/{USER}"
# title, what it is, pen note, link (None when the repo is private), doodle in a 56 x 56 box
WORK = [
    ("Browser Agent", "Claude CLI drives your Chrome via MV3 extension", "TypeScript", f"{_GH}/extension",
     "M4 9h48v38h-48zM4 19h48M10 14h1M16 14h1M27 26l15 13l-8 1l5 9l-5 2l-4-9l-5 5z"),
    ("Meeting Recorder", "Meet, Telemost, Discord to diarized transcripts", "self-hosted", None,
     "M21 9q7-7 14 0v18q-7 7-14 0zM13 23q0 17 15 17t15-17M28 40v11M18 51h20"),
    ("RAG Chat Agent", "Two-level semantic search, Qdrant, Claude", "live chat", None,
     "M4 8h48v30h-26l-11 11v-11h-11zM31 17a7 7 0 1 0 .1 0M36 28l6 6"),
    ("Agent Console", "VS Code extension for Claude Code and Codex", "TypeScript", None,
     "M4 9h48v38h-48zM12 20l9 8l-9 8M27 37h15"),
    ("Support Triage", "Rules, one LLM call, validated JSON", "Python", f"{_GH}/support-triage-agent",
     "M28 52v-22M28 30q0-9-18-14M28 30q0-9 18-14M28 30v-24M23 12l5-6l5 6M10 23v-8l8-2M46 23v-8l-8-2"),
    ("Lead Enrichment", "Apollo, Perplexity and Gemini in one pipeline", "40 min to 2 min", None,
     "M5 7h46l-18 21v17l-10 6v-23zM14 14h28"),
    ("n8n Workflows", "RAG bot, vision classification state machine", "500+ requests a day", f"{_GH}/n8n-portfolio",
     "M10 21a7 7 0 1 0 .1 0M45 6a7 7 0 1 0 .1 0M45 36a7 7 0 1 0 .1 0M17 26q12-1 21-11M17 30q12 1 21 11"),
    ("News Autoposter", "YouTube, Whisper, LLM, Telegram channel", "n8n", f"{_GH}/news-autoposter",
     "M3 27L53 6L40 49L24 35zM53 6L24 35v15l7-9"),
    ("Support Ops", "AI rollout, QA, KPI. CSAT from 20% to 85%", "-45% cost per ticket", None,
     "M9 31q-1-24 19-24t19 24M6 29h9v15h-9zM41 29h9v15h-9zM46 44q0 9-14 8"),
]
LIBRARY = f"https://{USER}.github.io/"
BLUE = PENS[1]
WIDTHS = json.loads((ROOT / "fonts" / "widths.json").read_text())


def width(s, font, size):
    return sum(WIDTHS[font].get(c, .5) for c in s) * size


def about():
    return f"{NAME}. {ROLE}. {' '.join(x + y for x, y in HEAD)} {COUNT}. {CASE}"


# The screen in photos/screen.webp as a pen would sketch it, in its own 1440 x 900 pixels.
BOXES = [(20, 20, 1400, 860), (253, 91, 754, 544), (1025, 91, 372, 260), (1025, 369, 372, 337), (1025, 724, 372, 136),
         (253, 653, 188, 206), (459, 653, 324, 206), (801, 653, 206, 206), (1044, 156, 105, 138), (1159, 156, 105, 138),
         (1273, 156, 105, 138), (776, 38, 232, 36), (439, 42, 229, 28), (37, 101, 179, 42), (288, 175, 684, 432)]
LINES = [(236, 24, 236, 876), (619, 175, 619, 607), (288, 418, 619, 418), (747, 175, 747, 320), (619, 320, 860, 320),
         (450, 418, 450, 607), (459, 653, 783, 859), (783, 653, 459, 859), (60, 164, 190, 164), (60, 208, 175, 208),
         (60, 252, 185, 252), (60, 340, 150, 340), (60, 382, 165, 382), (272, 118, 372, 118), (278, 56, 400, 56),
         *[(1048, y, 1230, y) for y in range(440, 690, 42)], (285, 720, 350, 720), (376, 720, 420, 720),
         *[(284 + i * 17, 832, 284 + i * 17, 832 - h) for i, h in enumerate((14, 22, 18, 40, 58, 36, 48, 30))]]


def sketch(k, y0):
    """Every line a little off, the way a hand draws it."""
    rnd, out = random.Random(3), []
    at = lambda x, y, j=7: (36 + (x + rnd.uniform(-j, j)) * k, y0 + (y + rnd.uniform(-j, j)) * k)

    def side(x1, y1, x2, y2):
        return [at(x1 + (x2 - x1) * t, y1 + (y2 - y1) * t, 4) for t in (0, .33, .66, 1)]
    for x, y, w, h in BOXES:
        pts = [*side(x, y, x + w, y), *side(x + w, y, x + w, y + h), *side(x + w, y + h, x, y + h), *side(x, y + h, x - 3, y - 9)]
        out.append("M" + "L".join(f"{a:.1f} {b:.1f}" for a, b in pts))
    out += [smooth(side(*l)) for l in LINES]
    return "".join(f'<path class="s ink" pathLength="1" stroke="{BLUE}" stroke-width="1.9" d="{d}" '
                   f'style="animation-delay:{.3 + i * .025:.2f}s"/>' for i, d in enumerate(out))


def intro():
    right = W - 36
    size = 568 / max(width(x + y, "geist-600", 1) for x, y in HEAD) * 1.05
    track = -size * .026
    y1, y2 = 74 + size * .95, 74 + size * 1.93
    big = f'letter-spacing="{track:.2f}"'
    out = [text("h", 36, 58, 21, NAME), text("t", right, 58, 17, ROLE, extra='text-anchor="end"')]
    out += [text("h", 33, round(y, 1), round(size, 1), x + z, extra=big) for y, (x, z) in ((y1, HEAD[0]), (y2, HEAD[1]))]
    first, second = HEAD[1]
    a = 33 + width(first, "geist-600", size) + track * len(first)
    e = a + width(second, "geist-600", size) + track * len(second)
    under = [(a - 4, y2 + 19), (a + 90, y2 + 15), (e - 60, y2 + 12), (e + 6, y2 + 10), (e - 40, y2 + 18), (a + 110, y2 + 25), (a + 70, y2 + 28)]
    out.append(f'<path class="s go" pathLength="1" stroke="{RED}" stroke-width="5" d="{smooth(under)}"/>')
    top, k = round(y2 + 62), 568 / 1440
    high = 900 * k
    shot = base64.b64encode((ROOT / "photos" / "screen.webp").read_bytes()).decode()
    out.append(sketch(k, top))
    out.append(f'<image class="shot" x="36" y="{top}" width="568" height="{high:.1f}" href="data:image/webp;base64,{shot}"/>')
    y = top + high + 62
    out.append(text("p in", 35, round(y, 1), 58, COUNT, BLUE))
    out.append(text("t", 37, round(y + 36, 1), 18, CASE, INK))
    h = round(y + 74)
    out.append(f'<path d="M36 {h - 1}.5H{right}" stroke="{RULE}"/>')
    css = (".go,.ink{stroke-dasharray:1;animation:d .55s .1s cubic-bezier(.6,0,.2,1) backwards}@keyframes d{from{stroke-dashoffset:1}}"
           f".in{{stroke:{BLUE};stroke-width:.9;stroke-linejoin:round}}"
           # sketch, then the finished screen, then both side by side
           ".shot{clip-path:polygon(52% 0,100% 0,100% 100%,34% 100%);animation:w 5s 2s cubic-bezier(.65,0,.2,1) backwards}"
           "@keyframes w{0%{clip-path:polygon(118% 0,118% 0,100% 100%,100% 100%)}"
           "35%,68%{clip-path:polygon(0% 0,100% 0,100% 100%,-18% 100%)}}"
           "@media (prefers-reduced-motion:reduce){.go,.ink,.shot{animation:none}}")
    return sheet(h, "".join(out), about(), css, top=True)


WOBBLE = ('<filter id="w" x="-10%" y="-10%" width="120%" height="120%"><feTurbulence type="fractalNoise" baseFrequency=".022" '
          'numOctaves="1" seed="4"/><feDisplacementMap in="SourceGraphic" scale="9"/></filter>')


def work(i, item):
    title, what, note, url, doodle = item
    colour, first = PENS[i % 4], 74 if i == 0 else 0
    out = [WOBBLE, text("h", 36, 58, 30, "Selected work", extra='letter-spacing="-.4"') if first else "",
           f'<g transform="translate(36 {first + 16}) scale(1.08)"><path class="s" filter="url(#w)" stroke="{colour}" stroke-width="3" d="{doodle}"/></g>',
           text("h", 122, first + 40, 25, title, extra='letter-spacing="-.3"'), text("t", 122, first + 67, 18, what)]
    x = 122 + width(title, "geist-600", 25) - .3 * len(title) + 20
    out.append(text("p", round(x), first + 39, 29, note, colour, f'transform="rotate(-2 {round(x)} {first + 39})"'))
    if url:  # an arrow says it opens
        out.append(f'<path class="s" stroke="{INK}" stroke-width="2.6" d="M586 {first + 48}l15-15M590 {first + 32}l12 0l0 12"/>')
    return sheet(first + 94, "".join(out), f"{title}: {what}. {note}")


def stack():
    out = [f'<path d="M36 18.5H{W - 36}" stroke="{RULE}"/>', text("h", 36, 74, 30, "Stack", extra='letter-spacing="-.4"')]
    for i, (name, tools) in enumerate(STACK):
        y = 118 + i * 38
        out += [text("p", 36, y, 32, name, PENS[i % 4]), text("t", 158, y - 1, 20, tools, INK)]
    y = 118 + len(STACK) * 38 + 22
    out += [text("p", 36, y, 36, MODE, RED), f'<path d="M36 {y + 37}.5H{W - 36}" stroke="{RULE}"/>']
    return sheet(y + 38, "".join(out), "Stack. " + ". ".join(f"{a}: {b}" for a, b in STACK) + f". {MODE}.")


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
    (assets / "stack.svg").write_text(stack())
    done = ""
    for i, item in enumerate(WORK):
        (assets / f"work-{i + 1}.svg").write_text(work(i, item))
        pic = f'<img src="assets/work-{i + 1}.svg" width="100%" align="top" alt="{escape(f"{item[0]}: {item[1]}. {item[2]}")}">'
        done += f'<a href="{item[3]}">{pic}</a>' if item[3] else pic
    done += f'<img src="assets/stack.svg" width="100%" align="top" alt="{escape("Stack. " + ". ".join(f"{a}: {b}" for a, b in STACK))}">'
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
    (Path(root) / "README.md").write_text(f"""<p><a href="{LIBRARY}"><img src="assets/intro.svg" width="100%" align="top" alt="{escape(who)}"></a>{done}{img("board", alt)}{pad}{img("score", "")}</p>

Pick a direction, press the green button on the next page, and the pen runs to the next fork in your colour. \
Dead ends burn ink both ways. When the ink is gone, so is the maze.

[All UI mocks]({LIBRARY}) · [Telegram]({TELEGRAM}) · [How the maze works]({REPO}/blob/main/play.py)
{wall}""")


def load(name, default):
    p = ROOT / "data" / f"{name}.json"
    return json.loads(p.read_text()) if p.exists() else default
