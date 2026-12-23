#!/usr/bin/env python3
"""Generate every SVG the profile README shows.

The look follows bityodha.in's "Agentic TUI & Obsidian" design system: a
#09090b canvas with a 24px dot grid, #121215 surfaces, hairline #27272a
borders, Inter for prose, JetBrains Mono for terminal text and metadata, and
emerald / cyan / violet / amber accents.

Everything is a self-contained SVG in assets/ (the BitBot sprite is embedded
as a data URI), so the page never depends on a third-party image service.
GitHub shows README images through <img>, which runs CSS and SMIL animation
but no scripts: BitBot's game plays itself on a fixed loop.

Usage: python3 .github/scripts/build_terminal_svgs.py
"""

import base64
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "assets"
SPRITES = Path(__file__).resolve().parent / "sprites"

# ------------------------------------------------- bityodha.in design tokens --
CANVAS = "#09090b"
SURFACE = "#121215"
ELEVATED = "#18181b"
TERMINAL = "#0c0c0f"
TERM_BAR = "#070709"
BORDER = "#27272a"
BORDER_ACTIVE = "#3f3f46"
TEXT = "#f4f4f5"
TEXT_2 = "#a1a1aa"
MUTED = "#71717a"
EMERALD = "#10b981"
EMERALD_LIGHT = "#6ee7b7"
CYAN = "#06b6d4"
VIOLET = "#8b5cf6"
AMBER = "#f59e0b"
DOT = "rgba(255,255,255,0.055)"

SANS = "Inter, -apple-system, BlinkMacSystemFont, 'Segoe UI', Helvetica, Arial, sans-serif"
MONO = ("'JetBrains Mono', 'Fira Code', ui-monospace, SFMono-Regular, Menlo, "
        "Consolas, 'DejaVu Sans Mono', monospace")
MONO_W = 0.6  # monospace advance as a fraction of font size

WIDTH = 840

ESCAPES = {"&": "&amp;", "<": "&lt;", ">": "&gt;"}


def esc(s):
    for k, v in ESCAPES.items():
        s = s.replace(k, v)
    return s


def mono_w(text, size):
    return len(text) * size * MONO_W


def sprite(name):
    data = (SPRITES / name).read_bytes()
    return "data:image/png;base64," + base64.b64encode(data).decode()


def svg_open(w, h, extra=""):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" '
            f'xmlns:xlink="http://www.w3.org/1999/xlink" width="{w}" '
            f'height="{h}" viewBox="0 0 {w} {h}" font-family="{SANS}"{extra}>')


def dot_grid(pid="dots"):
    return (f'<pattern id="{pid}" width="24" height="24" '
            f'patternUnits="userSpaceOnUse"><circle cx="12" cy="12" r="1" '
            f'fill="{DOT}"/></pattern>')


def write(name, parts):
    OUT.mkdir(exist_ok=True)
    svg = "\n".join(parts) + "\n"
    (OUT / f"{name}.svg").write_text(svg, encoding="utf-8")
    print(f"  assets/{name}.svg  {len(svg) / 1024:.1f} KB")


def pill(x, y, label, color, size=10.5, pad=8, h=20, fill_opacity=".1",
         mono=True, upper=False):
    """Soft status pill like the site's badges: tinted fill, tinted text."""
    text = label.upper() if upper else label
    w = mono_w(text, size) + 2 * pad
    font = f' font-family="{MONO}"' if mono else ""
    return w, (
        f'<rect x="{x:.1f}" y="{y}" width="{w:.1f}" height="{h}" rx="6" '
        f'fill="{color}" fill-opacity="{fill_opacity}" stroke="{color}" '
        f'stroke-opacity=".4"/>'
        f'<text x="{x + w / 2:.1f}" y="{y + h / 2 + size * 0.36:.1f}"{font} '
        f'font-size="{size}" fill="{color}" text-anchor="middle" '
        f'letter-spacing="{".06em" if upper else "0"}">{esc(text)}</text>'
    )


def tui_window(w, h, title, status=None):
    """Terminal window: #0c0c0f body, #070709 header bar, hairline border."""
    out = [
        f'<rect x=".5" y=".5" width="{w - 1}" height="{h - 1}" rx="14" '
        f'fill="{TERMINAL}" stroke="{BORDER}"/>',
        f'<path d="M1 14a13 13 0 0 1 13-13h{w - 28}a13 13 0 0 1 13 13v22H1z" '
        f'fill="{TERM_BAR}"/>',
        f'<line x1="1" y1="36.5" x2="{w - 1}" y2="36.5" stroke="{BORDER}"/>',
        f'<text x="20" y="23" font-family="{MONO}" font-size="12" '
        f'fill="{TEXT_2}" xml:space="preserve"><tspan fill="{EMERALD}">❯ '
        f'</tspan>{esc(title)}</text>',
    ]
    if status:
        label, color = status
        pw = mono_w(label, 10.5) + 30
        x = w - 16 - pw
        out.append(
            f'<rect x="{x:.1f}" y="8" width="{pw:.1f}" height="20" rx="10" '
            f'fill="{color}" fill-opacity=".12" stroke="{color}" '
            f'stroke-opacity=".4"/>'
            f'<circle class="pulse" cx="{x + 12:.1f}" cy="18" r="3.5" '
            f'fill="{color}"/>'
            f'<text x="{x + 21:.1f}" y="22" font-family="{MONO}" '
            f'font-size="10.5" fill="{color}">{esc(label)}</text>'
        )
    return out


STYLE = ("<style>"
         ".blink{animation:b 1.06s steps(1) infinite}"
         "@keyframes b{50%{opacity:0}}"
         ".pulse{animation:p 2.4s ease-in-out infinite}"
         "@keyframes p{0%,100%{opacity:1}50%{opacity:.3}}"
         ".bob{animation:bob 3.2s ease-in-out infinite}"
         "@keyframes bob{0%,100%{transform:translateY(0)}"
         "50%{transform:translateY(-6px)}}"
         ".glow{animation:g 2.4s ease-in-out infinite}"
         "@keyframes g{0%,100%{opacity:.35}50%{opacity:.95}}"
         ".eyes{animation:e 4.6s steps(1) infinite}"
         "@keyframes e{0%{opacity:0}92%{opacity:1}96%{opacity:0}}"
         ".still{display:none}"
         # CSS can't pause SMIL, so reduced motion swaps the moving scene
         # (.anim) for a still one (.still) and pins SMIL-faded parts (.lit)
         "@media (prefers-reduced-motion:reduce){*{animation:none!important}"
         ".anim{display:none!important}.still{display:inline!important}"
         ".lit{opacity:1!important}}"
         "</style>")


# ------------------------------------------------------------------- hero ---
# BitBot sprite: idle-static.png from bityodha.in, cropped to (80, 28, 337, 383)
# and scaled to 180px tall. Eye boxes below are in that 180px sprite's pixels.
HERO_SCALE = 180 / 355
EYES = [(82, 147, 21, 35), (163, 147, 20, 35)]   # x, y, w, h in the crop
ANTENNA = (144, 19)                               # antenna ball centre


def build_hero():
    w, h = WIDTH, 318
    left_w = 512
    out = [
        svg_open(w, h),
        STYLE,
        f'<defs>{dot_grid()}'
        f'<linearGradient id="tag" x1="0" y1="0" x2="1" y2="0">'
        f'<stop offset="0" stop-color="{CYAN}"/>'
        f'<stop offset=".5" stop-color="{EMERALD}"/>'
        f'<stop offset="1" stop-color="{VIOLET}"/></linearGradient>'
        f'<radialGradient id="halo"><stop offset="0" stop-color="{EMERALD}" '
        f'stop-opacity=".28"/><stop offset="1" stop-color="{EMERALD}" '
        f'stop-opacity="0"/></radialGradient></defs>',
        f'<rect width="{w}" height="{h}" rx="16" fill="{CANVAS}"/>',
        f'<rect width="{w}" height="{h}" rx="16" fill="url(#dots)"/>',
        # identity card
        f'<rect x="12.5" y="12.5" width="{left_w}" height="{h - 25}" '
        f'rx="14" fill="{SURFACE}" stroke="{BORDER}"/>',
    ]
    chip = "Applied AI Engineer · AI Agents, RAG & LLM Infra · Open Source"
    cw = mono_w(chip, 10.5) + 22
    out.append(
        f'<rect x="36" y="36" width="{cw:.1f}" height="24" rx="6" '
        f'fill="{TERMINAL}" stroke="{BORDER}"/>'
        f'<text x="47" y="52" font-family="{MONO}" font-size="10.5" '
        f'fill="{TEXT_2}">{esc(chip)}</text>'
    )
    out += [
        f'<text x="36" y="110" font-size="34" font-weight="700" '
        f'letter-spacing="-.02em" fill="{TEXT}">Build. Learn. Ship. Repeat.'
        f'</text>',
        f'<text x="36" y="145" font-size="21" font-weight="700" '
        f'letter-spacing="-.01em" fill="url(#tag)">AI agents, retrieval '
        f'systems &amp;</text>',
        f'<text x="36" y="172" font-size="21" font-weight="700" '
        f'letter-spacing="-.01em" fill="url(#tag)">local-first developer '
        f'tools.</text>',
    ]
    prose = [
        [("Hey, I'm ", TEXT_2), ("Himanshu Kumar", TEXT),
         (", AI Engineer at Britcore.ai", TEXT_2)],
        [("and founder of OpenAgentHQ. I build retrieval systems,", TEXT_2)],
        [("MCP servers, model routers and terminal-native dev tools.", TEXT_2)],
    ]
    y = 206
    BOLD = ' font-weight="600"'
    for line in prose:
        spans = "".join(
            f'<tspan fill="{c}"{BOLD if c == TEXT else ""}>{esc(t)}</tspan>'
            for t, c in line)
        out.append(f'<text x="36" y="{y}" font-size="14">{spans}</text>')
        y += 22
    # status line, like the site's mono footer row
    out.append(
        f'<text x="36" y="{h - 36}" font-family="{MONO}" font-size="11.5" '
        f'fill="{MUTED}" xml:space="preserve"><tspan class="pulse" '
        f'fill="{EMERALD}">●</tspan><tspan fill="{TEXT_2}"> open to '
        f'collaborate</tspan>   ⌥ @himanshu231204   ↗ bityodha.in</text>'
    )

    # BitBot panel
    px, pw = 12 + left_w + 12, w - (12 + left_w + 12) - 12
    out.append(
        f'<rect x="{px + .5}" y="12.5" width="{pw}" height="{h - 25}" '
        f'rx="14" fill="{TERMINAL}" stroke="{BORDER}"/>'
    )
    sw, sh = round(257 * HERO_SCALE), 180
    sx = px + (pw - sw) / 2
    sy = 70
    cx = px + pw / 2
    out.append(f'<ellipse cx="{cx}" cy="{sy + 95}" rx="120" ry="110" '
               f'fill="url(#halo)"/>')
    out.append(f'<ellipse cx="{cx}" cy="{sy + sh + 14}" rx="46" ry="6" '
               f'fill="#000" opacity=".55"/>')
    eyes = "".join(
        f'<rect x="{ex * HERO_SCALE - 1:.1f}" y="{ey * HERO_SCALE - 1:.1f}" '
        f'width="{ew * HERO_SCALE + 2:.1f}" height="{eh * HERO_SCALE + 2:.1f}" '
        f'rx="3" fill="#0f1914"/>'
        f'<rect x="{ex * HERO_SCALE:.1f}" '
        f'y="{(ey + eh / 2) * HERO_SCALE - 1:.1f}" '
        f'width="{ew * HERO_SCALE:.1f}" height="2.2" rx="1.1" '
        f'fill="{EMERALD_LIGHT}"/>'
        for ex, ey, ew, eh in EYES)
    ax, ay = ANTENNA[0] * HERO_SCALE, ANTENNA[1] * HERO_SCALE
    out.append(
        f'<g transform="translate({sx:.1f} {sy})"><g class="bob">'
        f'<image width="{sw}" height="{sh}" href="{sprite("bitbot-180.png")}"/>'
        f'<circle class="glow" cx="{ax:.1f}" cy="{ay:.1f}" r="11" '
        f'fill="{EMERALD_LIGHT}" opacity=".35" filter="blur(4px)"/>'
        f'<g class="eyes" opacity="0">{eyes}</g></g></g>'
    )
    # speech bubble
    bubble = "hi! I'm BitBot."
    bw = mono_w(bubble, 12) + 24
    bx, by = px + 16, 30
    out.append(
        f'<rect x="{bx}" y="{by}" width="{bw:.1f}" height="28" rx="8" '
        f'fill="{ELEVATED}" stroke="{BORDER_ACTIVE}"/>'
        f'<path d="M{bx + 26} {by + 27.5}l6 8 6-8" fill="{ELEVATED}" '
        f'stroke="{BORDER_ACTIVE}"/>'
        f'<rect x="{bx + 25}" y="{by + 25}" width="14" height="3" '
        f'fill="{ELEVATED}"/>'
        f'<text x="{bx + 12}" y="{by + 18.5}" font-family="{MONO}" '
        f'font-size="12" fill="{TEXT}">{esc(bubble)}</text>'
    )
    out.append(
        f'<text x="{cx}" y="{h - 36}" font-family="{MONO}" font-size="11" '
        f'fill="{MUTED}" text-anchor="middle">scroll down, I\'m shipping a '
        f'release ↓</text>'
    )
    out.append("</svg>")
    write("hero", out)


# ------------------------------------------------------------------ focus ---
FOCUS = [  # same verified copy as the "Building now" strip on bityodha.in
    ("Retrieval systems", "RAG pipelines & embeddings", EMERALD),
    ("Agentic infrastructure", "LangGraph & MCP servers", CYAN),
    ("Developer tooling", "Local-first CLIs & proxies", VIOLET),
]


def build_focus():
    w, h, gap = WIDTH, 58, 12
    tw = (w - 2 * gap) / 3
    out = [svg_open(w, h)]
    for i, (title, detail, color) in enumerate(FOCUS):
        x = i * (tw + gap)
        out.append(
            f'<rect x="{x + .5:.1f}" y=".5" width="{tw - 1:.1f}" '
            f'height="{h - 1}" rx="10" fill="{SURFACE}" stroke="{BORDER}"/>'
            f'<circle cx="{x + 20:.1f}" cy="{h / 2}" r="4" fill="{color}"/>'
            f'<text x="{x + 34:.1f}" y="25" font-family="{MONO}" '
            f'font-size="12" font-weight="600" fill="{TEXT}">{esc(title)}'
            f'</text>'
            f'<text x="{x + 34:.1f}" y="42" font-family="{MONO}" '
            f'font-size="11" fill="{TEXT_2}">{esc(detail)}</text>'
        )
    out.append("</svg>")
    write("focus", out)


# ------------------------------------------------------------------- game ---
# "ship it": BitBot runs a release, jumps the bugs, collects passing tests and
# ships. One loop is LOOP seconds; every animation shares that duration, so
# the jumps stay in step with the obstacles forever.
LOOP = 12.0
GROUND = 244
BOT_X = 104                  # left edge of the 69x96 sprite
BOT_W, BOT_H = 69, 96
BOT_CX = BOT_X + BOT_W / 2
SPAWN_X, EXIT_X = 900, -90
TRAVEL = 4.0                 # seconds to cross the field
SPEED = (SPAWN_X - EXIT_X) / TRAVEL
JUMP = 74                    # jump height in px
AIR = 0.76                   # seconds in the air

OBSTACLES = [  # spawn time, label, colour
    (0.4, "bug", AMBER),
    (2.2, "429", VIOLET),
    (4.1, "flaky test", AMBER),
    (5.8, "null", CYAN),
]


def arrival(spawn):
    """Seconds into the loop when an obstacle's centre reaches BitBot."""
    return spawn + (SPAWN_X - BOT_CX) / SPEED


def kt(t):
    return f"{max(0.0, min(1.0, t / LOOP)):.4f}"


def bug_sprite(color):
    """A little bug: body, head, six legs, two feelers. Centred on (0, 0)."""
    legs = "".join(
        f'<path d="M{s * 9} {y0} l{s * 7} {dy}"/>'
        for s in (-1, 1) for y0, dy in ((-5, -5), (2, 0), (9, 5))
    )
    return (
        f'<g stroke="{color}" stroke-width="2" stroke-linecap="round" '
        f'fill="none">{legs}<path d="M-4 -12 l-5 -7 M4 -12 l5 -7"/></g>'
        f'<ellipse cx="0" cy="2" rx="11" ry="13" fill="{color}" '
        f'fill-opacity=".22" stroke="{color}" stroke-width="2"/>'
        f'<line x1="0" y1="-10" x2="0" y2="14" stroke="{color}" '
        f'stroke-width="1.5" opacity=".7"/>'
        f'<circle cx="0" cy="-12" r="5" fill="{color}"/>'
    )


def build_game():
    w, h = WIDTH, 286
    out = [
        svg_open(w, h),
        STYLE,
        f'<defs>{dot_grid()}<clipPath id="field"><rect x="1" y="37" '
        f'width="{w - 2}" height="{h - 38}" rx="13"/></clipPath>'
        f'<radialGradient id="halo"><stop offset="0" stop-color="{EMERALD}" '
        f'stop-opacity=".22"/><stop offset="1" stop-color="{EMERALD}" '
        f'stop-opacity="0"/></radialGradient></defs>',
        *tui_window(w, h, "bitbot --play ship-it", ("live", EMERALD)),
        f'<g clip-path="url(#field)"><rect y="37" width="{w}" '
        f'height="{h - 37}" fill="url(#dots)"/>',
    ]

    # ground and scrolling lane markers
    out.append(f'<line x1="0" y1="{GROUND + .5}" x2="{w}" '
               f'y2="{GROUND + .5}" stroke="{BORDER_ACTIVE}"/>')
    still = build_game_still(w)
    out.append('<g class="anim">')
    dash_period = 48
    marks = "".join(
        f'<rect x="{x}" y="{GROUND + 12}" width="20" height="2" rx="1" '
        f'fill="{BORDER}"/>' for x in range(0, w + dash_period, dash_period))
    out.append(
        f'<g>{marks}<animateTransform attributeName="transform" '
        f'type="translate" from="0 0" to="-{dash_period} 0" '
        f'dur="{dash_period / SPEED:.3f}s" repeatCount="indefinite"/></g>')

    # HUD
    out.append(f'<text x="22" y="64" font-family="{MONO}" font-size="11" '
               f'fill="{MUTED}">release <tspan fill="{TEXT}">v1.0</tspan>'
               f'  ·  dodge bugs, collect passing tests</text>')
    arrivals = [arrival(s) for s, _, _ in OBSTACLES]
    n = len(OBSTACLES)
    for i in range(n + 1):
        start = 0 if i == 0 else arrivals[i - 1]
        end = arrivals[i] if i < n else LOOP
        done = i == n
        label = f"tests {i}/{n}"
        color = EMERALD if done else TEXT
        vals, times = ("1;0", f"0;{kt(end)}") if i == 0 else (
            ("0;1", f"0;{kt(start)}") if done else
            ("0;1;0", f"0;{kt(start)};{kt(end)}"))
        hud_x = w - 22 - mono_w("passing " + label, 11)
        out.append(
            f'<text x="{hud_x:.1f}" y="64" font-family="{MONO}" font-size="11" '
            f'fill="{color}" opacity="{1 if i == 0 else 0}" '
            f'xml:space="preserve"><tspan fill="{MUTED}">passing </tspan>{label}'
            f'<animate attributeName="opacity" values="{vals}" '
            f'keyTimes="{times}" calcMode="discrete" dur="{LOOP}s" '
            f'repeatCount="indefinite"/></text>')

    # obstacles, each carrying a passing-test token above it
    for (spawn, label, color), arr in zip(OBSTACLES, arrivals):
        exit_t = spawn + TRAVEL
        lw = mono_w(label, 10.5) + 14
        token_y = GROUND - 24 - JUMP + 8
        out.append(
            f'<g transform="translate({SPAWN_X} 0)">'
            f'<animateTransform attributeName="transform" type="translate" '
            f'values="{SPAWN_X} 0;{SPAWN_X} 0;{EXIT_X} 0;{EXIT_X} 0" '
            f'keyTimes="0;{kt(spawn)};{kt(exit_t)};1" dur="{LOOP}s" '
            f'repeatCount="indefinite"/>'
            f'<g transform="translate(0 {GROUND - 15})">{bug_sprite(color)}'
            f'</g>'
            f'<rect x="{-lw / 2:.1f}" y="{GROUND - 58}" width="{lw:.1f}" '
            f'height="17" rx="4" fill="{color}" fill-opacity=".1" '
            f'stroke="{color}" stroke-opacity=".45"/>'
            f'<text y="{GROUND - 46}" font-family="{MONO}" font-size="10.5" '
            f'fill="{color}" text-anchor="middle">{esc(label)}</text>'
            f'<g opacity="1"><animate attributeName="opacity" values="1;0;1" '
            f'keyTimes="0;{kt(arr - 0.05)};{kt(exit_t)}" calcMode="discrete" '
            f'dur="{LOOP}s" repeatCount="indefinite"/>'
            f'<circle cy="{token_y}" r="10" fill="{EMERALD}" '
            f'fill-opacity=".15" stroke="{EMERALD}" stroke-width="1.5"/>'
            f'<path d="M-4.5 {token_y} l3 3.2 6-6.4" stroke="{EMERALD_LIGHT}" '
            f'stroke-width="2" fill="none" stroke-linecap="round" '
            f'stroke-linejoin="round"/></g></g>')
        # "+1 passing" floats up where the token was collected
        out.append(
            f'<text x="{BOT_X + BOT_W + 8}" y="{token_y - 14}" font-family="{MONO}" '
            f'font-size="11" fill="{EMERALD}" opacity="0">+1 passing'
            f'<animate attributeName="opacity" values="0;0;1;0;0" '
            f'keyTimes="0;{kt(arr - .05)};{kt(arr + .05)};{kt(arr + .9)};1" '
            f'dur="{LOOP}s" repeatCount="indefinite"/>'
            f'<animateTransform attributeName="transform" type="translate" '
            f'values="0 0;0 0;0 -22;0 -22" keyTimes="0;{kt(arr)};'
            f'{kt(arr + .9)};1" dur="{LOOP}s" repeatCount="indefinite"/>'
            f'</text>')

    # BitBot: jumps over every obstacle, bobs while running
    keys, vals, splines = ["0"], ["0 0"], []
    for arr in arrivals:
        up, top, down = arr - AIR / 2, arr, arr + AIR / 2
        keys += [kt(up), kt(top), kt(down)]
        vals += ["0 0", f"0 -{JUMP}", "0 0"]
        splines += ["0 0 1 1", ".2 .7 .4 1", ".6 0 .8 .3"]
    keys.append("1")
    vals.append("0 0")
    splines.append("0 0 1 1")
    out.append(f'<ellipse cx="{BOT_CX}" cy="{GROUND + 3}" rx="30" ry="4" '
               f'fill="#000" opacity=".6"/>')
    out.append(f'<circle cx="{BOT_CX}" cy="{GROUND - 50}" r="70" '
               f'fill="url(#halo)"/>')
    out.append(
        f'<g><animateTransform attributeName="transform" type="translate" '
        f'values="{";".join(vals)}" keyTimes="{";".join(keys)}" '
        f'calcMode="spline" keySplines="{";".join(splines)}" '
        f'dur="{LOOP}s" repeatCount="indefinite"/>'
        f'<g><animateTransform attributeName="transform" type="translate" '
        f'values="0 0;0 -3;0 0" dur=".36s" repeatCount="indefinite"/>'
        f'<image x="{BOT_X}" y="{GROUND - BOT_H + 4}" width="{BOT_W}" '
        f'height="{BOT_H}" href="{sprite("bitbot-96.png")}"/></g></g>')

    # opening line and the closing toast
    say = "let's ship it!"
    sw = mono_w(say, 11.5) + 20
    sx, sy = BOT_X + BOT_W - 6, GROUND - BOT_H - 22
    out.append(
        f'<g opacity="1"><animate attributeName="opacity" values="1;0;1" '
        f'keyTimes="0;{kt(1.7)};{kt(LOOP - .01)}" calcMode="discrete" '
        f'dur="{LOOP}s" repeatCount="indefinite"/>'
        f'<rect x="{sx}" y="{sy}" width="{sw:.1f}" height="24" rx="7" '
        f'fill="{ELEVATED}" stroke="{BORDER_ACTIVE}"/>'
        f'<text x="{sx + 10}" y="{sy + 16}" font-family="{MONO}" '
        f'font-size="11.5" fill="{TEXT}">{esc(say)}</text></g>')
    toast_at = arrivals[-1] + 0.9
    toast = "✓ all tests passing · v1.0 shipped"
    tw = mono_w(toast, 13) + 36
    tx, ty = (w - tw) / 2, 112
    out.append(
        f'<g opacity="0"><animate attributeName="opacity" '
        f'values="0;0;1;1" keyTimes="0;{kt(toast_at)};{kt(toast_at + .25)};1"'
        f' dur="{LOOP}s" repeatCount="indefinite"/>'
        f'<rect x="{tx:.1f}" y="{ty}" width="{tw:.1f}" height="36" rx="10" '
        f'fill="{EMERALD}" fill-opacity=".12" stroke="{EMERALD}" '
        f'stroke-opacity=".5"/>'
        f'<text x="{w / 2}" y="{ty + 23}" font-family="{MONO}" '
        f'font-size="13" font-weight="600" fill="{EMERALD_LIGHT}" '
        f'text-anchor="middle">{esc(toast)}</text></g>')
    out.append("</g>")   # .anim
    out.append(still)
    out.append("</g></svg>")
    write("bitbot-game", out)


def build_game_still(w):
    """The finished run, shown instead of the animation for visitors who
    prefer reduced motion: BitBot on the line, release shipped."""
    marks = "".join(
        f'<rect x="{x}" y="{GROUND + 12}" width="20" height="2" rx="1" '
        f'fill="{BORDER}"/>' for x in range(0, w, 48))
    hud = "passing tests 4/4"
    toast = "✓ all tests passing · v1.0 shipped"
    tw = mono_w(toast, 13) + 36
    tx, ty = (w - tw) / 2, 112
    return (
        f'<g class="still">{marks}'
        f'<text x="22" y="64" font-family="{MONO}" font-size="11" '
        f'fill="{MUTED}">release <tspan fill="{TEXT}">v1.0</tspan></text>'
        f'<text x="{w - 22 - mono_w(hud, 11):.1f}" y="64" '
        f'font-family="{MONO}" font-size="11" fill="{EMERALD}">{hud}</text>'
        f'<ellipse cx="{BOT_CX}" cy="{GROUND + 3}" rx="30" ry="4" '
        f'fill="#000" opacity=".6"/>'
        f'<image x="{BOT_X}" y="{GROUND - BOT_H + 4}" width="{BOT_W}" '
        f'height="{BOT_H}" href="{sprite("bitbot-96.png")}"/>'
        f'<rect x="{tx:.1f}" y="{ty}" width="{tw:.1f}" height="36" rx="10" '
        f'fill="{EMERALD}" fill-opacity=".12" stroke="{EMERALD}" '
        f'stroke-opacity=".5"/>'
        f'<text x="{w / 2}" y="{ty + 23}" font-family="{MONO}" '
        f'font-size="13" font-weight="600" fill="{EMERALD_LIGHT}" '
        f'text-anchor="middle">{esc(toast)}</text></g>')


# ------------------------------------------------------------------ cards ---
CARD_W, CARD_H = 412, 176
SUMMARY_CHARS = 52   # Inter 13px fits ~52 characters in the card's 372px

PROJECTS = [
    {
        "name": "openagent-eval", "owner": "OpenAgentHQ",
        "badge": ("flagship", AMBER),
        "summary": ["Local-first evaluation for RAG systems and AI",
                    "agents. 18+ metrics, CLI and SDK, framework-",
                    "agnostic. The pytest of AI evaluation."],
        "tags": ["evals", "rag", "agents"],
    },
    {
        "name": "bitbot", "owner": "himanshu231204",
        "badge": ("building now", EMERALD),
        "summary": ["Open-source, voice-first assistant for Windows",
                    "that sees your screen and talks back. Gemini",
                    "Live, Google ADK, Electron and Python."],
        "tags": ["voice", "gemini-live", "adk"],
    },
    {
        "name": "localmem-mcp", "owner": "OpenAgentHQ",
        "badge": ("mcp server", VIOLET),
        "summary": ["Persistent, private memory for AI agents that",
                    "runs entirely on your machine. No cloud calls,",
                    "no API keys."],
        "tags": ["mcp", "memory", "local-first"],
    },
    {
        "name": "modeldock", "owner": "OpenAgentHQ",
        "badge": ("good first issues", CYAN),
        "summary": ["The package manager for local LLMs. Discover,",
                    "download, verify and load models through",
                    "Ollama, LM Studio and llama.cpp adapters."],
        "tags": ["local-llms", "ollama", "python"],
    },
    {
        "name": "prompt-migrate", "owner": "himanshu231204",
        "badge": ("cli", VIOLET),
        "summary": ["Alembic-style migrations for LLM prompts and",
                    "agent configs. Versioned, reversible, with",
                    "per-environment state and drift checks."],
        "tags": ["prompts", "llmops", "stdlib-only"],
    },
    {
        "name": "repo-heart", "owner": "OpenAgentHQ",
        "badge": ("github actions", CYAN),
        "summary": ["AI agents that triage issues, review PRs,",
                    "repair CI and keep docs fresh, entirely in",
                    "GitHub Actions. No server, any provider."],
        "tags": ["agents", "ci", "automation"],
    },
]


def build_card(p):
    w, h = CARD_W, CARD_H
    for line in p["summary"]:
        if len(line) > SUMMARY_CHARS:
            raise SystemExit(f"card {p['name']}: '{line}' is {len(line)} "
                             f"chars, max is {SUMMARY_CHARS}")
    out = [
        svg_open(w, h),
        f'<rect x=".5" y=".5" width="{w - 1}" height="{h - 1}" rx="10" '
        f'fill="{SURFACE}" stroke="{BORDER}"/>',
    ]
    label, color = p["badge"]
    _, badge = pill(20, 18, label, color, size=9.5, pad=6, h=18, upper=True)
    out.append(badge)
    owner = f'{p["owner"]}/'
    out.append(
        f'<text x="20" y="60" font-family="{MONO}" font-size="14" '
        f'font-weight="600" xml:space="preserve"><tspan fill="{MUTED}" '
        f'font-weight="400">{esc(owner)}</tspan><tspan fill="{TEXT}">'
        f'{esc(p["name"])}</tspan></text>')
    if 20 + mono_w(owner + p["name"], 14) > w - 20:
        raise SystemExit(f"card {p['name']}: title overflows")
    y = 86
    for line in p["summary"]:
        out.append(f'<text x="20" y="{y}" font-size="13" fill="{TEXT_2}">'
                   f'{esc(line)}</text>')
        y += 20
    x = 20
    for tag in p["tags"]:
        tw = mono_w(tag, 10.5) + 14
        out.append(
            f'<rect x="{x:.1f}" y="{h - 34}" width="{tw:.1f}" height="20" '
            f'rx="6" fill="{TERMINAL}" stroke="{BORDER}"/>'
            f'<text x="{x + tw / 2:.1f}" y="{h - 20.2}" font-family="{MONO}" '
            f'font-size="10.5" fill="{TEXT_2}" text-anchor="middle">'
            f'{esc(tag)}</text>')
        x += tw + 6
    out.append(
        f'<text x="{w - 20}" y="{h - 20}" font-family="{MONO}" '
        f'font-size="11" fill="{MUTED}" text-anchor="end">open ↗</text>')
    out.append("</svg>")
    write(f"card-{p['name']}", out)


# ------------------------------------------------------------------ stack ---
# The agentic loop drawn on top, then the stack as physical layers.
LOOP_STEPS = ["spec.md", "plan", "agents build", "evals", "review", "ship"]
HARNESSES = ["Claude Code", "Codex", "DeepSeek", "MCP", "agent skills"]

LAYERS = [  # top of the stack first
    ("agents & ai", CYAN,
     ["LLM agents", "RAG", "MCP servers", "LangGraph", "LangChain",
      "Google ADK", "evals", "tool calling"]),
    ("models", VIOLET,
     ["OpenAI", "Anthropic", "Gemini", "DeepSeek", "Ollama", "llama.cpp",
      "Hugging Face", "PyTorch"]),
    ("frontend", EMERALD,
     ["Next.js", "React", "TypeScript", "Tailwind CSS", "Electron"]),
    ("backend & data", AMBER,
     ["Python", "FastAPI", "Node.js", "PostgreSQL", "Supabase", "Redis",
      "ChromaDB", "Drizzle"]),
    ("ship & observe", TEXT_2,
     ["Docker", "GitHub Actions", "Vercel", "Langfuse", "OpenTelemetry",
      "pytest", "Vitest", "Playwright"]),
]


def build_stack():
    w = WIDTH
    out_body = []

    # ── 1. spec-driven agentic development loop ──
    y0 = 52
    out_body.append(
        f'<text x="24" y="{y0 + 12}" font-family="{MONO}" font-size="12" '
        f'fill="{MUTED}">// spec-driven agentic development</text>')
    nodes_y = y0 + 30
    gap = 22
    widths = [mono_w(s, 11.5) + 24 for s in LOOP_STEPS]
    total = sum(widths) + gap * (len(widths) - 1)
    x = (w - total) / 2
    centers = []
    token_at = len(out_body)   # the running token goes under the nodes
    for i, (step, nw) in enumerate(zip(LOOP_STEPS, widths)):
        color = CYAN if i == 0 else (EMERALD if i == len(LOOP_STEPS) - 1
                                    else TEXT)
        out_body.append(
            f'<rect x="{x:.1f}" y="{nodes_y}" width="{nw:.1f}" height="28" '
            f'rx="8" fill="{TERMINAL}" stroke="{BORDER_ACTIVE}"/>'
            f'<text x="{x + nw / 2:.1f}" y="{nodes_y + 18}" '
            f'font-family="{MONO}" font-size="11.5" fill="{color}" '
            f'text-anchor="middle">{esc(step)}</text>')
        centers.append((x, x + nw))
        if i < len(LOOP_STEPS) - 1:
            ax = x + nw + 3
            out_body.append(
                f'<path d="M{ax:.1f} {nodes_y + 14} h{gap - 8}" '
                f'stroke="{BORDER_ACTIVE}" stroke-width="1.5"/>'
                f'<path d="M{ax + gap - 10:.1f} {nodes_y + 10} l5 4 -5 4" '
                f'fill="none" stroke="{BORDER_ACTIVE}" stroke-width="1.5"/>')
        x += nw + gap
    # feedback arc: review loops back to plan
    (p0, p1), (r0, r1) = centers[1], centers[4]
    px, rx = (p0 + p1) / 2, (r0 + r1) / 2
    arc_y = nodes_y + 28
    out_body.append(
        f'<path d="M{rx:.1f} {arc_y} v10 H{px:.1f} v-8" fill="none" '
        f'stroke="{VIOLET}" stroke-opacity=".6" stroke-dasharray="3 3"/>'
        f'<path d="M{px - 4:.1f} {arc_y + 6} l4 -5 4 5" fill="none" '
        f'stroke="{VIOLET}" stroke-opacity=".6"/>'
        f'<text x="{(px + rx) / 2:.1f}" y="{arc_y + 22}" font-family="{MONO}" '
        f'font-size="10" fill="{VIOLET}" text-anchor="middle">'
        f'iterate until the evals pass</text>')
    # a token running through the loop (hidden for reduced motion)
    start, end = centers[0][0], centers[-1][1]
    out_body.insert(token_at,
        f'<g class="anim"><circle cy="{nodes_y + 14}" r="3" '
        f'fill="{EMERALD_LIGHT}"><animate attributeName="cx" '
        f'values="{start:.0f};{end:.0f}" dur="4s" repeatCount="indefinite"/>'
        f'<animate attributeName="opacity" values="0;1;1;0" '
        f'keyTimes="0;.08;.92;1" dur="4s" repeatCount="indefinite"/>'
        f'</circle></g>')
    # harness chips
    hy = arc_y + 34
    label = "harness"
    chips_w = [mono_w(hn, 11) + 20 for hn in HARNESSES]
    total = mono_w(label, 11) + 12 + sum(chips_w) + 8 * (len(chips_w) - 1)
    x = (w - total) / 2
    out_body.append(f'<text x="{x:.1f}" y="{hy + 15}" font-family="{MONO}" '
                    f'font-size="11" fill="{MUTED}">{label}</text>')
    x += mono_w(label, 11) + 12
    for hn, cw in zip(HARNESSES, chips_w):
        out_body.append(
            f'<rect x="{x:.1f}" y="{hy}" width="{cw:.1f}" height="22" '
            f'rx="11" fill="{CYAN}" fill-opacity=".1" stroke="{CYAN}" '
            f'stroke-opacity=".45"/>'
            f'<text x="{x + cw / 2:.1f}" y="{hy + 15}" font-family="{MONO}" '
            f'font-size="11" fill="{CYAN}" text-anchor="middle">{esc(hn)}'
            f'</text>')
        x += cw + 8

    # ── 2. the stack, drawn as stacked slabs ──
    sy = hy + 48
    out_body.append(
        f'<text x="24" y="{sy}" font-family="{MONO}" font-size="12" '
        f'fill="{MUTED}">// ai engineering + full stack</text>')
    slab_h, lip, step = 40, 7, 50
    x0, x1 = 24, w - 24
    for i, (name, color, items) in enumerate(LAYERS):
        y = sy + 14 + i * step
        # top face (a thin skewed lip) makes each layer read as a slab
        out_body.append(
            f'<polygon points="{x0 + lip},{y} {x1 + lip},{y} {x1},{y + lip} '
            f'{x0},{y + lip}" fill="{ELEVATED}" stroke="{BORDER}"/>'
            f'<polygon points="{x1},{y + lip} {x1 + lip},{y} '
            f'{x1 + lip},{y + slab_h} {x1},{y + slab_h + lip}" '
            f'fill="{TERM_BAR}" stroke="{BORDER}"/>'
            f'<rect x="{x0}" y="{y + lip}" width="{x1 - x0}" '
            f'height="{slab_h}" fill="{SURFACE}" stroke="{BORDER}"/>'
            f'<rect x="{x0}" y="{y + lip}" width="3" height="{slab_h}" '
            f'fill="{color}"/>'
            f'<text x="{x0 + 16}" y="{y + lip + 25}" font-family="{MONO}" '
            f'font-size="11.5" font-weight="600" fill="{color}">'
            f'{esc(name)}</text>')
        cx = x0 + 150
        for item in items:
            iw = mono_w(item, 10.5) + 16
            out_body.append(
                f'<rect x="{cx:.1f}" y="{y + lip + 9}" width="{iw:.1f}" '
                f'height="22" rx="5" fill="{TERMINAL}" stroke="{BORDER}"/>'
                f'<text x="{cx + iw / 2:.1f}" y="{y + lip + 24}" '
                f'font-family="{MONO}" font-size="10.5" fill="{TEXT_2}" '
                f'text-anchor="middle">{esc(item)}</text>')
            cx += iw + 6
        if cx > x1 - 6:
            raise SystemExit(f"stack layer '{name}' overflows ({cx:.0f}px)")
    h = sy + 14 + len(LAYERS) * step + 22
    out = [svg_open(w, h), STYLE, *tui_window(w, h, "stack --explain")]
    out += out_body
    out.append("</svg>")
    write("stack", out)


# ----------------------------------------------------------------- status ---
def build_status():
    w, h = WIDTH, 150
    out = [svg_open(w, h), STYLE, *tui_window(w, h, "echo $STATUS")]
    lines = [
        (70, [("Open to collaborating on agent infrastructure, LLM evals "
               "and devtools.", TEXT)]),
        (94, [("New contributors are welcome at OpenAgentHQ: pick a good "
               "first issue.", TEXT_2)]),
        (126, [("himanshu", EMERALD), ("@", MUTED), ("bityodha", CYAN),
               (":~$ ", MUTED)]),
    ]
    for y, segs in lines:
        spans = "".join(f'<tspan fill="{c}">{esc(t)}</tspan>'
                        for t, c in segs)
        out.append(f'<text x="22" y="{y}" font-family="{MONO}" '
                   f'font-size="13" xml:space="preserve">{spans}</text>')
    cx = 22 + mono_w("himanshu@bityodha:~$ ", 13)
    out.append(f'<rect class="blink" x="{cx:.1f}" y="114" width="8" '
               f'height="16" fill="{EMERALD}"/>')
    out.append("</svg>")
    write("status", out)


if __name__ == "__main__":
    print("building assets")
    build_hero()
    build_focus()
    build_game()
    for project in PROJECTS:
        build_card(project)
    build_stack()
    build_status()
