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
HEAD, JAZZ = "Agents, bots, RAG", "and all that jazz"
MODE = "right now: wiring LLMs into real workflows"
STACK = [("AI / LLM", "Claude API, OpenAI, Gemini, Whisper"), ("agents", "Claude Code, Codex CLI, n8n"),
         ("backend", "Python, FastAPI, TypeScript, Node.js"), ("data", "PostgreSQL, Qdrant, ClickHouse, Redis"),
         ("ops", "Docker, Traefik, MinIO, Grafana, Metabase")]
_GH = f"https://github.com/{USER}"
# title, what it is, pen note, link (None when the repo is private), doodle in a 56 x 56 box
WORK = [
    ("Telegram Bots", "Take payments, sell access, sit in on your calls", "whole products", None,
     "M3 27L53 6L40 49L24 35zM53 6L24 35v15l7-9"),
    ("RAG Chat Agent", "Two-level semantic search, Qdrant, Claude", "live chat", None,
     "M4 8h48v30h-26l-11 11v-11h-11zM31 17a7 7 0 1 0 .1 0M36 28l6 6"),
    ("Browser Agent", "Claude CLI drives your Chrome via MV3 extension", "TypeScript", f"{_GH}/extension",
     "M4 9h48v38h-48zM4 19h48M10 14h1M16 14h1M27 26l15 13l-8 1l5 9l-5 2l-4-9l-5 5z"),
    ("Agent Console", "VS Code extension for Claude Code and Codex", "TypeScript", None,
     "M4 9h48v38h-48zM12 20l9 8l-9 8M27 37h15"),
    ("Meeting Recorder", "Meet, Telemost, Discord to diarized transcripts", "self-hosted", None,
     "M21 9q7-7 14 0v18q-7 7-14 0zM13 23q0 17 15 17t15-17M28 40v11M18 51h20"),
    ("UI Mocks", "From a brief to a screen you can click", "74 in 8 weeks", f"https://{USER}.github.io/",
     "M4 8h48v40h-48zM4 18h48M18 18v30M25 26h20v8h-20zM25 41h12"),
    ("Support Triage", "Rules, one LLM call, validated JSON", "Python", f"{_GH}/support-triage-agent",
     "M28 52v-22M28 30q0-9-18-14M28 30q0-9 18-14M28 30v-24M23 12l5-6l5 6M10 23v-8l8-2M46 23v-8l-8-2"),
    ("n8n Workflows", "RAG bot, vision classification state machine", "500+ requests a day", f"{_GH}/n8n-portfolio",
     "M10 21a7 7 0 1 0 .1 0M45 6a7 7 0 1 0 .1 0M45 36a7 7 0 1 0 .1 0M17 26q12-1 21-11M17 30q12 1 21 11"),
    ("News Autoposter", "YouTube, Whisper, LLM, Telegram channel", "n8n", f"{_GH}/news-autoposter",
     "M6 10h36v38h-36zM42 20h8v22q0 6-8 6M13 18h22v9h-22zM13 34h22M13 41h16"),
    ("Lead Enrichment", "Apollo, Perplexity and Gemini in one pipeline", "40 min to 2 min", None,
     "M5 7h46l-18 21v17l-10 6v-23zM14 14h28"),
]
BLUE = PENS[1]
WIDTHS = json.loads((ROOT / "fonts" / "widths.json").read_text())


def width(s, font, size):
    return sum(WIDTHS[font].get(c, .5) for c in s) * size


def about():
    return f"{NAME}. {ROLE}. {HEAD} {JAZZ}."


# The trumpeter, in a 568 x 270 box: (colour, width, path)
ROBOT = [
    (INK, 3.4, "M72 74h84v58h-84zM104 132v12M124 132v12M80 144h70v62h-70zM92 162h22M92 174h14M94 206v34h-18M134 206v34h20"),
    (INK, 3.4, "M60 72h108M80 71v-24q34-9 68 0v24M114 42v-15M114 27a5 5 0 1 0-.1 0"),
    (INK, 3.4, "M72 96l-9-2M156 96l9-2"),
    (BLUE, 3.4, "M150 156q34 6 58-14M80 156q-22 12-20 34"),
]
SHADES = "M82 90h28v7q-3 9-14 9t-14-9zM118 90h28v7q-3 9-14 9t-14-9zM110 92h8"
TRUMPET = "M156 121L286 103M286 103q26-4 38-28M287 110q28 2 48 26M324 75q16 26 11 61q-15-26-11-61M184 117q-14 27 12 27l62-8q23-5 15-31M206 113v-15M220 111v-15M234 109v-15M201 98h10M215 96h10M229 94h10"
STAFF = [(-26, -58), (-13, -29), (0, 0), (13, 29), (26, 58)]
# what comes out of the trumpet: (x, y, scale, colour, path in a 56 x 56 box)
NOTES = [(356, 92, .62, BLUE, "M3 27L53 6L40 49L24 35zM53 6L24 35v15l7-9"),
         (404, 38, .66, "#0b7a43", "M4 8h48v30h-26l-11 11v-11h-11zM14 19h28M14 28h18"),
         (420, 128, .66, RED, "M18 44a8 6 0 1 0-.1 0M50 38a8 6 0 1 0-.1 0M26 46v-34l32-6v34M26 20l32-6"),
         (474, 74, .7, "#c2570c", "M18 12L4 28l14 16M40 12l14 16l-14 16M34 6L24 50"),
         (486, 160, .66, "#7a2bb0", "M24 6a17 17 0 1 0 .1 0M37 36l15 15"),
         (528, 22, .62, "#1c49c2", "M4 30l15 17L52 8")]


def intro():
    right = W - 36
    size = 568 / width(HEAD, "geist-600", 1) * 1.055
    y1 = 72 + size * .97
    jazz = 520 / width(JAZZ, "pen", 1)
    y2 = y1 + jazz * .78
    out = [text("h", 36, 58, 21, NAME), text("t", right, 58, 17, ROLE, extra='text-anchor="end"'),
           text("h", 33, round(y1, 1), round(size, 1), HEAD, extra=f'letter-spacing="{-size * .031:.2f}"'),
           text("p jazz", 40, round(y2, 1), round(jazz, 1), JAZZ, RED)]
    top = y2 + 24
    path = lambda c, w, d, cls="": f'<path class="s {cls}" stroke="{c}" stroke-width="{w}" d="{d}"/>'
    staff = "".join(path("#aab2b8", 1.6, f"M338 {105 + a}C390 {80 + a + b * .3} 420 {150 + a + b * .6} 480 {112 + b}S550 {84 + b} 572 {96 + b * 1.1}", "staff")
                    for a, b in STAFF)
    notes = "".join(f'<g transform="translate({x} {y}) scale({k})"><g class="note" style="animation-delay:{-i * .37:.2f}s">'
                    f'<path class="s" stroke="{PAPER}" stroke-width="13" d="{d}"/>{path(c, 4.6, d)}</g></g>'
                    for i, (x, y, k, c, d) in enumerate(NOTES))
    legs = "".join(path(*p) for p in ROBOT)
    out.append(f'{WOBBLE}<g transform="translate(36 {top:.0f})"><g filter="url(#w)">{staff}</g>{notes}'
               f'<g class="sway" filter="url(#w)">{legs}<path d="{SHADES}" fill="{INK}" stroke="{INK}" stroke-width="3"/>'
               f'{path(RED, 4, TRUMPET)}</g><path class="s" stroke="{RULE}" stroke-width="2" d="M30 243h270"/></g>')
    h = round(top + 276)
    css = (f".jazz{{stroke:{RED};stroke-width:1.2;stroke-linejoin:round;animation:j 1.1s .2s cubic-bezier(.5,0,.3,1) backwards}}"
           "@keyframes j{from{clip-path:inset(-20% 100% -20% 0)}to{clip-path:inset(-20% -5% -20% 0)}}"
           ".sway{transform-origin:115px 243px;animation:s 1.5s ease-in-out infinite alternate}"
           "@keyframes s{from{transform:rotate(-1.6deg)}to{transform:rotate(2.2deg)}}"
           ".note{transform-origin:28px 28px;animation:n 1.5s ease-in-out infinite alternate}"
           "@keyframes n{from{transform:translateY(7px) rotate(-7deg)}to{transform:translateY(-9px) rotate(7deg)}}"
           "@media (prefers-reduced-motion:reduce){.jazz,.sway,.note{animation:none}}")
    return sheet(h, "".join(out), about(), css, top=True)


def arrow_up(x, y):
    return f'<path class="s" stroke="{INK}" stroke-width="2.6" d="M{x - 18} {y}l15-15M{x - 14} {y - 16}l12 0l0 12"/>'


def feature(title, note, lines, colour):
    """The shared top of a big project: rule, name, pen note, two lines of text."""
    x = 36 + width(title, "geist-600", 40) - .8 * len(title) + 22
    return (f'<path d="M36 .5H{W - 36}" stroke="{RULE}"/>' + text("h", 35, 66, 40, title, extra='letter-spacing="-.8"')
            + text("p", round(x), 64, 33, note, colour, f'transform="rotate(-2 {round(x)} 64)"') + arrow_up(W - 36, 62)
            + "".join(text("t", 37, 102 + i * 27, 19.5, t, INK) for i, t in enumerate(lines)))


def solo():
    lines = ["Coding agents love to say \"done\". Here they have to prove it:", "the change runs for real, then a second agent reviews it."]
    steps = [("spec", BLUE, "M14 6h28v44h-28zM21 17h14M21 26h14M21 35h8"),
             ("code", BLUE, "M18 12L4 28l14 16M38 12l14 16l-14 16M33 6L23 50"),
             ("run it", BLUE, "M14 7l32 21l-32 21z"),
             ("2nd agent", RED, "M8 16h40v28h-40zM28 16v-9M28 7a2 2 0 1 0-.1 0M19 27v5M37 27v5M20 38h16"),
             ("done", "#0b7a43", "M5 30l16 18L52 8")]
    out, y = [WOBBLE, feature("solo-sdd", "on PyPI and npm", lines, BLUE)], 172
    for i, (word, c, d) in enumerate(steps):
        x = 40 + i * 126
        out.append(f'<g class="st" style="animation-delay:{i * .9:.1f}s"><path class="s" filter="url(#w)" stroke="{c}" stroke-width="3.2" transform="translate({x} {y})" d="{d}"/>'
                   + text("p", x + 28, y + 88, 30, word, c, 'text-anchor="middle"') + "</g>")
        if i < 4:
            out.append(f'<path class="s" filter="url(#w)" stroke="{INK}" stroke-width="2.4" d="M{x + 70} {y + 29}h36m-9-7l10 7l-10 7"/>')
    # a failed review goes back to code
    out.append(f'<path class="s" stroke="{RED}" stroke-width="2.6" stroke-dasharray="7 7" d="M446 {y + 100}C440 {y + 142} 206 {y + 142} 197 {y + 108}"/><path class="s" stroke="{RED}" stroke-width="2.6" d="M187 {y + 117}l9-14l11 12"/>')
    out.append(text("p", 322, y + 160, 30, "not yet, go fix it", RED, 'text-anchor="middle"'))
    css = (".st{animation:p 4.5s ease-in-out infinite;transform-box:fill-box;transform-origin:center}"
           "@keyframes p{0%,18%,100%{transform:none}8%{transform:scale(1.14)}}"
           "@media (prefers-reduced-motion:reduce){.st{animation:none}}")
    return sheet(y + 192, "".join(out), " ".join(["solo-sdd.", *lines]), css)


# Osen's window in its own 2200 x 1440 pixels
OSEN_BOXES = [(8, 8, 2184, 1424), (15, 252, 136, 106), (565, 84, 248, 72), (1311, 17, 275, 42), (192, 256, 450, 240), (192, 514, 450, 238),
              (717, 316, 832, 202), (717, 544, 832, 202), (717, 832, 832, 160), (717, 1018, 832, 214), (1177, 1042, 180, 58), (2027, 279, 136, 58)]
OSEN_LINES = [(167, 8, 167, 1430), (167, 173, 2190, 173), (667, 173, 667, 1430), (1600, 173, 1600, 1430), (232, 40, 1280, 40), (232, 120, 545, 120),
              (290, 296, 455, 296), (290, 350, 600, 350), (290, 554, 455, 554), (290, 608, 600, 608), (746, 368, 1090, 368), (746, 430, 1490, 430),
              (746, 472, 1270, 472), (746, 596, 1090, 596), (746, 658, 1500, 658), (746, 700, 1230, 700), (746, 884, 1090, 884), (746, 946, 1510, 946),
              (812, 1062, 1064, 1062), (812, 1105, 1080, 1105), (1636, 582, 2160, 582), (1636, 624, 2110, 624), (1636, 666, 2115, 666), (1636, 708, 2070, 708),
              (204, 1354, 630, 1354)]


def osen():
    lines = ["Claude, Codex and other models argue over one answer", "until every one of them signs it."]
    rnd, k, y0 = random.Random(3), 568 / 2200, 156
    at = lambda x, y, j=11: f"{36 + (x + rnd.uniform(-j, j)) * k:.1f} {y0 + (y + rnd.uniform(-j, j)) * k:.1f}"
    d = "".join(f"M{at(x, y)}L{at(x + w, y)}L{at(x + w, y + h)}L{at(x, y + h)}L{at(x - 5, y - 12)}" for x, y, w, h in OSEN_BOXES)
    d += "".join(f"M{at(a, b)}L{at(c, e)}" for a, b, c, e in OSEN_LINES)
    shot, high = b64_photo("osen"), 1440 * k
    body = (feature("Osen", "a macOS app, free", lines, "#c2570c")
            + f'<path class="s" stroke="#c2570c" stroke-width="1.8" d="{d}"/>'
            + f'<image class="shot" x="36" y="{y0}" width="568" height="{high:.1f}" href="data:image/webp;base64,{shot}"/>')
    css = (".shot{clip-path:polygon(52% 0,100% 0,100% 100%,34% 100%);animation:w 9s cubic-bezier(.65,0,.2,1) infinite}"
           "@keyframes w{0%,18%,100%{clip-path:polygon(52% 0,100% 0,100% 100%,34% 100%)}"
           "38%,80%{clip-path:polygon(0% 0,100% 0,100% 100%,-18% 100%)}}"
           "@media (prefers-reduced-motion:reduce){.shot{animation:none}}")
    return sheet(round(y0 + high + 40), body, " ".join(["Osen.", *lines]), css)


def b64_photo(name):
    return base64.b64encode((ROOT / "photos" / f"{name}.webp").read_bytes()).decode()


WOBBLE = ('<filter id="w" x="-10%" y="-10%" width="120%" height="120%"><feTurbulence type="fractalNoise" baseFrequency=".022" '
          'numOctaves="1" seed="4"/><feDisplacementMap in="SourceGraphic" scale="9"/></filter>')


def work(i, item):
    title, what, note, url, doodle = item
    colour, first = PENS[i % 4], 74 if i == 0 else 0
    out = [WOBBLE, f'<path d="M36 .5H{W - 36}" stroke="{RULE}"/>' + text("h", 36, 58, 30, "The rest of the band", extra='letter-spacing="-.4"') if first else "",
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


def foot():
    out = (f'<path d="M36 10.5H{W - 36}" stroke="{RULE}"/>' + text("h", 36, 72, 34, "Want to jam?", extra='letter-spacing="-.5"')
           + text("p", 262, 72, 38, "@veraetogrex on Telegram", BLUE))
    return sheet(118, out, "Want to jam? @veraetogrex on Telegram", bottom=True)


def build():
    assets = ROOT / "assets"
    assets.mkdir(exist_ok=True)
    pieces = []

    def put(name, svg, alt, url=None):
        (assets / f"{name}.svg").write_text(svg)
        img = f'<img src="assets/{name}.svg" width="100%" align="top" alt="{escape(alt)}">'
        pieces.append(f'<a href="{url}">{img}</a>' if url else img)

    put("intro", intro(), about())
    put("solo-sdd", solo(), "solo-sdd: coding agents prove a change works before they call it done", f"{_GH}/solo-sdd")
    put("osen", osen(), "Osen: models argue over one answer until all of them sign it", "https://github.com/seasons-ai/Osen")
    for i, item in enumerate(WORK):
        put(f"work-{i + 1}", work(i, item), f"{item[0]}: {item[1]}. {item[2]}", item[3])
    put("stack", stack(), "Stack. " + ". ".join(f"{a}: {b}" for a, b in STACK))
    put("foot", foot(), "Want to jam? @veraetogrex on Telegram", TELEGRAM)
    (ROOT / "README.md").write_text(f"<p>{''.join(pieces)}</p>\n")


if __name__ == "__main__":
    build()
