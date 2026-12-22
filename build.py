#!/usr/bin/env python3
"""Draws the profile, one sheet of paper cut into linked pieces: assets/*.svg and README.md.

Edit the text below, run `python3 build.py`, commit, push. Standard library only.
"""
import base64
import json
import random
from html import escape
from pathlib import Path

ROOT = Path(__file__).parent
USER = "veraetogrex-portfolio"
TELEGRAM = "https://t.me/veraetogrex"

W = 640
PAPER, INK, SOFT, RULE, RED = "#f2f4f3", "#15181c", "#5b636b", "#d5dadb", "#d8231f"
PENS = [RED, "#1c49c2", "#0b7a43", "#7a2bb0", "#c2570c", "#0a7486"]

b64 = lambda name: base64.b64encode((ROOT / "fonts" / f"{name}.woff2").read_bytes()).decode()
STYLE = "".join(f"@font-face{{font-family:{n};src:url(data:font/woff2;base64,{b64(f)})}}"
                for n, f in (("H", "geist-600"), ("T", "geist-400"), ("P", "pen"))) + (
    f".h{{font-family:H,sans-serif;fill:{INK}}}.t{{font-family:T,sans-serif;fill:{SOFT}}}.p{{font-family:P,cursive}}"
    ".s{fill:none;stroke-linecap:round;stroke-linejoin:round}")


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
    out = [WOBBLE, f'<path d="M36 .5H{W - 36}" stroke="{RULE}"/>' + text("h", 36, 58, 30, "Selected work", extra='letter-spacing="-.4"') if first else "",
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
    out += [text("p", 36, y, 36, MODE, RED)]
    return sheet(y + 26, "".join(out), "Stack. " + ". ".join(f"{a}: {b}" for a, b in STACK) + f". {MODE}.")


# (repository, name, what to do there, pen colour)
WALL = [("paint", "Paint", "drag the light", 4), ("market", "Market", "merge two baskets", 0),
        ("cinema", "Cinema", "try any seat", 0), ("room-fit", "Room Fit", "get the sofa in", 2),
        ("weather", "Weather", "watch the rain", 1), ("plants", "Plants", "move the sun", 2),
        ("rail", "Rail", "pick a train", 4), ("infra", "Infra", "check 24 servers", 1)]


def wall_head():
    out = [text("h", 36, 40, 30, "Go on, click one", extra='letter-spacing="-.4"'),
           text("t", 37, 72, 18, "Every picture opens the real thing. No sign-in, no install.")]
    return sheet(90, "".join(out), "Go on, click one. Every picture opens the real thing.")


def tile(i, item, drawn):
    """A pen sketch that keeps turning into the finished screen, one tile after another."""
    repo, name, todo, c = item
    colour, rnd = PENS[c], random.Random(i + 1)
    x0, y0, w = (36, 10, 268) if i % 2 == 0 else (16, 10, 268)
    k, h = w / 1440, w * .625
    at = lambda x, y, j=11: f"{x0 + (x + rnd.uniform(-j, j)) * k:.1f} {y0 + (y + rnd.uniform(-j, j)) * k:.1f}"
    d = ""
    for x, y, bw, bh, photo in drawn["boxes"]:
        d += f"M{at(x, y)}L{at(x + bw, y)}L{at(x + bw, y + bh)}L{at(x, y + bh)}L{at(x - 6, y - 10)}"
        if photo and bw > 110:
            d += f"M{at(x, y)}L{at(x + bw, y + bh)}M{at(x + bw, y)}L{at(x, y + bh)}"
    for x, y, x2 in drawn["lines"]:
        d += f"M{at(x, y, 5)}L{at(x2, y, 5)}"
    shot = base64.b64encode((ROOT / "photos" / f"{repo}.webp").read_bytes()).decode()
    ty = y0 + h + 27
    nx = x0 + width(name, "geist-600", 20) + 12
    body = (f'<path class="s" stroke="{colour}" stroke-width="1.3" d="{d}"/>'
            f'<image class="shot" x="{x0}" y="{y0}" width="{w}" height="{h}" href="data:image/webp;base64,{shot}"/>'
            + text("h", x0, round(ty, 1), 20, name) + text("p", round(nx, 1), round(ty, 1), 27, todo, colour))
    css = (f".shot{{animation:w 16s {i * .55 - 1:.2f}s cubic-bezier(.65,0,.2,1) infinite}}"
           "@keyframes w{0%,9%{clip-path:polygon(125% 0,125% 0,100% 100%,100% 100%)}"
           "20%,90%{clip-path:polygon(-25% 0,100% 0,100% 100%,-50% 100%)}"
           "100%{clip-path:polygon(-25% 0,-25% 0,-50% 100%,-50% 100%)}}"
           "@media (prefers-reduced-motion:reduce){.shot{animation:none}}")
    return sheet(round(ty + 26), body, f"{name}: {todo}", css, w=320)


def foot():
    out = (f'<path d="M36 10.5H{W - 36}" stroke="{RULE}"/>' + text("h", 36, 62, 25, "More screens")
           + text("p", 204, 62, 33, "in the library", BLUE)
           + f'<path class="s" stroke="{INK}" stroke-width="2.6" d="M586 62l15-15M590 46l12 0l0 12"/>')
    return sheet(104, out, "More screens in the library", bottom=True)


def build():
    assets = ROOT / "assets"
    assets.mkdir(exist_ok=True)
    pieces = []

    def put(name, svg, alt, url=None, size="100%"):
        (assets / f"{name}.svg").write_text(svg)
        img = f'<img src="assets/{name}.svg" width="{size}" align="top" alt="{escape(alt)}">'
        pieces.append(f'<a href="{url}">{img}</a>' if url else img)

    put("intro", intro(), about(), LIBRARY)
    put("wall", wall_head(), "Go on, click one. Every picture opens the real thing. No sign-in, no install.")
    drawn = json.loads((ROOT / "data" / "sketches.json").read_text())
    for i, item in enumerate(WALL):
        put(f"wall-{i + 1}", tile(i, item, drawn[item[0]]), f"{item[1]}: {item[2]}", f"{LIBRARY}vector-{item[0]}/", "50%")
    for i, item in enumerate(WORK):
        put(f"work-{i + 1}", work(i, item), f"{item[0]}: {item[1]}. {item[2]}", item[3])
    put("stack", stack(), "Stack. " + ". ".join(f"{a}: {b}" for a, b in STACK))
    put("foot", foot(), "More screens in the library", LIBRARY)
    (ROOT / "README.md").write_text(f"<p>{''.join(pieces)}</p>\n\n[All UI mocks]({LIBRARY}) · [Telegram]({TELEGRAM})\n")


if __name__ == "__main__":
    build()
