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
# "ship an AI app": BitBot runs the whole AI engineering lifecycle. Each stage
# throws its classic problem in the way; BitBot jumps it, grabs the stage's
# check, the lifecycle bar lights up and the terminal prints the stage's
# command. One loop is LOOP seconds and every animation shares it, so the
# jumps stay in step with the obstacles forever.
LOOP = 16.0
GROUND = 262
BOT_X = 104                  # left edge of the 69x96 sprite
BOT_W, BOT_H = 69, 96
BOT_CX = BOT_X + BOT_W / 2
SPAWN_X, EXIT_X = 900, -90
TRAVEL = 4.0                 # seconds to cross the field
SPEED = (SPAWN_X - EXIT_X) / TRAVEL
JUMP = 74                    # jump height in px
AIR = 0.76                   # seconds in the air
GAME_H = 304

# stage, its classic problem (the obstacle), colour, command, result
STAGES = [
    ("data", "dirty data", AMBER,
     "python ingest.py --chunk 512", "chunks embedded"),
    ("spec", "vague spec", VIOLET,
     'claude "plan this from spec.md"', "tasks planned"),
    ("code", "merge conflict", AMBER,
     'git commit -m "feat: rag agent"', "committed"),
    ("test", "flaky test", CYAN,
     "pytest -q", "all tests passed"),
    ("eval", "hallucination", VIOLET,
     "openagent-eval run --suite rag", "evals passed"),
    ("deploy", "429", AMBER,
     "docker push && vercel deploy", "live in prod"),
]
SPAWN_EVERY = 1.9
FIRST_SPAWN = 0.4

CODE_GLYPHS = ["def", "{ }", "</>", "=>", "import", "async", "λ", "[ ]",
               "0101", "#", "fn()", "await", "::", "yield", "->", "@tool"]


def spawn_at(i):
    return FIRST_SPAWN + i * SPAWN_EVERY


def arrival(spawn):
    """Seconds into the loop when an obstacle's centre reaches BitBot."""
    return spawn + (SPAWN_X - BOT_CX) / SPEED


def kt(t):
    return f"{max(0.0, min(1.0, t / LOOP)):.4f}"


def window(start, end, base=0):
    """Discrete opacity animation: visible between start and end."""
    if start <= 0:
        vals, times = "1;0", f"0;{kt(end)}"
    elif end >= LOOP:
        vals, times = "0;1", f"0;{kt(start)}"
    else:
        vals, times = "0;1;0", f"0;{kt(start)};{kt(end)}"
    return (f'<animate attributeName="opacity" values="{vals}" '
            f'keyTimes="{times}" calcMode="discrete" dur="{LOOP}s" '
            f'repeatCount="indefinite"/>')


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


def lifecycle_bar(w, lit_from):
    """The stage pills along the top. `lit_from` gives, per stage, the time
    it lights up (None: always lit, for the still scene)."""
    out = [f'<text x="22" y="66" font-family="{MONO}" font-size="10.5" '
           f'fill="{MUTED}">ai lifecycle</text>']
    x = 22 + mono_w("ai lifecycle", 10.5) + 14
    for i, (stage, *_rest) in enumerate(STAGES):
        pw = mono_w("✓ " + stage, 10.5) + 18
        out.append(
            f'<rect x="{x:.1f}" y="52" width="{pw:.1f}" height="20" rx="10" '
            f'fill="{TERMINAL}" stroke="{BORDER_ACTIVE}"/>'
            f'<text x="{x + pw / 2:.1f}" y="66" font-family="{MONO}" '
            f'font-size="10.5" fill="{MUTED}" text-anchor="middle">{stage}'
            f'</text>')
        t = lit_from[i]
        anim = "" if t is None else window(t, LOOP)
        out.append(
            f'<g opacity="{1 if t is None else 0}">{anim}'
            f'<rect x="{x:.1f}" y="52" width="{pw:.1f}" height="20" rx="10" '
            f'fill="{TERMINAL}"/>'
            f'<rect x="{x:.1f}" y="52" width="{pw:.1f}" height="20" rx="10" '
            f'fill="{EMERALD}" fill-opacity=".16" stroke="{EMERALD}"/>'
            f'<text x="{x + pw / 2:.1f}" y="66" font-family="{MONO}" '
            f'font-size="10.5" fill="{EMERALD_LIGHT}" text-anchor="middle">'
            f'✓ {stage}</text></g>')
        x += pw
        if i < len(STAGES) - 1:
            out.append(f'<text x="{x + 5:.1f}" y="66" font-family="{MONO}" '
                       f'font-size="10" fill="{BORDER_ACTIVE}">→</text>')
            x += 18
    return out


def terminal_box(w):
    """Box for the per-stage command log, top right."""
    bx, by, bw, bh = w - 22 - 300, 86, 300, 56
    return bx, by, bw, bh, (
        f'<rect x="{bx}" y="{by}" width="{bw}" height="{bh}" rx="8" '
        f'fill="{TERM_BAR}" stroke="{BORDER}"/>'
        f'<text x="{bx + 12}" y="{by + 15}" font-family="{MONO}" '
        f'font-size="9" fill="{MUTED}">bitbot@lab:~</text>')


def build_game():
    w, h = WIDTH, GAME_H
    spawns = [spawn_at(i) for i in range(len(STAGES))]
    arrivals = [arrival(s) for s in spawns]
    out = [
        svg_open(w, h),
        STYLE,
        f'<defs>{dot_grid()}<clipPath id="field"><rect x="1" y="37" '
        f'width="{w - 2}" height="{h - 38}" rx="13"/></clipPath>'
        f'<radialGradient id="halo"><stop offset="0" stop-color="{EMERALD}" '
        f'stop-opacity=".22"/><stop offset="1" stop-color="{EMERALD}" '
        f'stop-opacity="0"/></radialGradient></defs>',
        *tui_window(w, h, "bitbot --play ship-an-ai-app", ("live", EMERALD)),
        f'<g clip-path="url(#field)"><rect y="37" width="{w}" '
        f'height="{h - 37}" fill="url(#dots)"/>',
    ]
    out.append(f'<line x1="0" y1="{GROUND + .5}" x2="{w}" '
               f'y2="{GROUND + .5}" stroke="{BORDER_ACTIVE}"/>')
    still = build_game_still(w)
    out.append('<g class="anim">')

    # drifting code in the background (parallax: slower than the lane)
    import random
    rnd = random.Random(42)
    glyphs = []
    for copy in (0, w):
        for k in range(14):
            gx = copy + k * (w / 14) + rnd.uniform(-12, 12)
            gy = rnd.uniform(156, 236)
            g = CODE_GLYPHS[(k * 5 + (copy > 0) * 3) % len(CODE_GLYPHS)]
            glyphs.append(f'<text x="{gx:.0f}" y="{gy:.0f}" '
                          f'font-family="{MONO}" font-size="12" '
                          f'fill="{MUTED}" opacity=".22">{esc(g)}</text>')
    out.append(f'<g>{"".join(glyphs)}<animateTransform '
               f'attributeName="transform" type="translate" from="0 0" '
               f'to="-{w} 0" dur="24s" repeatCount="indefinite"/></g>')

    # scrolling lane markers
    dash_period = 48
    marks = "".join(
        f'<rect x="{x}" y="{GROUND + 12}" width="20" height="2" rx="1" '
        f'fill="{BORDER}"/>' for x in range(0, w + dash_period, dash_period))
    out.append(
        f'<g>{marks}<animateTransform attributeName="transform" '
        f'type="translate" from="0 0" to="-{dash_period} 0" '
        f'dur="{dash_period / SPEED:.3f}s" repeatCount="indefinite"/></g>')

    # lifecycle bar: each stage lights up when BitBot clears it
    out += lifecycle_bar(w, arrivals)

    # terminal: the current stage's command, then its result on clearing
    bx, by, bw, bh, box = terminal_box(w)
    out.append(box)
    for i, (stage, _, _, cmd, result) in enumerate(STAGES):
        start = 0 if i == 0 else arrivals[i - 1] + 0.9
        end = arrivals[i] + 0.9 if i < len(STAGES) - 1 else LOOP
        line = f"$ {cmd}"
        if mono_w(line, 10.5) > bw - 24:
            raise SystemExit(f"terminal line too long: {line}")
        out.append(
            f'<g opacity="{1 if i == 0 else 0}">{window(start, end)}'
            f'<text x="{bx + 12}" y="{by + 32}" font-family="{MONO}" '
            f'font-size="10.5" fill="{TEXT}" xml:space="preserve">'
            f'<tspan fill="{EMERALD}">$ </tspan>{esc(cmd)}</text>'
            f'<g opacity="0">{window(arrivals[i], end)}'
            f'<text x="{bx + 12}" y="{by + 47}" font-family="{MONO}" '
            f'font-size="10.5" fill="{EMERALD_LIGHT}">✓ {esc(result)}</text>'
            f'</g></g>')

    # obstacles, each carrying the stage's check above it
    for (stage, problem, color, _, _), spawn, arr in zip(
            STAGES, spawns, arrivals):
        exit_t = spawn + TRAVEL
        lw = mono_w(problem, 10.5) + 14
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
            f'fill="{color}" text-anchor="middle">{esc(problem)}</text>'
            f'<g opacity="1"><animate attributeName="opacity" values="1;0;1" '
            f'keyTimes="0;{kt(arr - 0.05)};{kt(exit_t)}" calcMode="discrete" '
            f'dur="{LOOP}s" repeatCount="indefinite"/>'
            f'<circle cy="{token_y}" r="10" fill="{EMERALD}" '
            f'fill-opacity=".15" stroke="{EMERALD}" stroke-width="1.5"/>'
            f'<path d="M-4.5 {token_y} l3 3.2 6-6.4" stroke="{EMERALD_LIGHT}" '
            f'stroke-width="2" fill="none" stroke-linecap="round" '
            f'stroke-linejoin="round"/></g></g>')
        out.append(
            f'<text x="{BOT_X + BOT_W + 8}" y="{token_y - 14}" '
            f'font-family="{MONO}" font-size="11" fill="{EMERALD}" '
            f'opacity="0">+ {esc(stage)}'
            f'<animate attributeName="opacity" values="0;0;1;0;0" '
            f'keyTimes="0;{kt(arr - .05)};{kt(arr + .05)};{kt(arr + .9)};1" '
            f'dur="{LOOP}s" repeatCount="indefinite"/>'
            f'<animateTransform attributeName="transform" type="translate" '
            f'values="0 0;0 0;0 -22;0 -22" keyTimes="0;{kt(arr)};'
            f'{kt(arr + .9)};1" dur="{LOOP}s" repeatCount="indefinite"/>'
            f'</text>')

    # BitBot: jumps every obstacle, bobs while running
    keys, vals, splines = ["0"], ["0 0"], []
    for arr in arrivals:
        keys += [kt(arr - AIR / 2), kt(arr), kt(arr + AIR / 2)]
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
    say = "let's ship an AI app!"
    sw = mono_w(say, 11.5) + 20
    sx, sy = BOT_X + BOT_W - 6, GROUND - BOT_H - 22
    out.append(
        f'<g opacity="1">{window(0, 1.7)}'
        f'<rect x="{sx}" y="{sy}" width="{sw:.1f}" height="24" rx="7" '
        f'fill="{ELEVATED}" stroke="{BORDER_ACTIVE}"/>'
        f'<text x="{sx + 10}" y="{sy + 16}" font-family="{MONO}" '
        f'font-size="11.5" fill="{TEXT}">{esc(say)}</text></g>')
    toast_at = arrivals[-1] + 0.9
    out.append(f'<g opacity="0"><animate attributeName="opacity" '
               f'values="0;0;1;1" keyTimes="0;{kt(toast_at)};'
               f'{kt(toast_at + .25)};1" dur="{LOOP}s" '
               f'repeatCount="indefinite"/>{shipped_toast(w)}</g>')
    out.append("</g>")   # .anim
    out.append(still)
    out.append("</g></svg>")
    write("bitbot-game", out)


def shipped_toast(w):
    toast = "✓ data → deploy · AI app shipped"
    tw = mono_w(toast, 13) + 36
    tx, ty = 200, 160
    return (
        f'<rect x="{tx:.1f}" y="{ty}" width="{tw:.1f}" height="36" rx="10" '
        f'fill="{EMERALD}" fill-opacity=".12" stroke="{EMERALD}" '
        f'stroke-opacity=".5"/>'
        f'<text x="{tx + tw / 2:.1f}" y="{ty + 23}" font-family="{MONO}" '
        f'font-size="13" font-weight="600" fill="{EMERALD_LIGHT}" '
        f'text-anchor="middle">{esc(toast)}</text>')


def build_game_still(w):
    """The finished run, shown instead of the animation for visitors who
    prefer reduced motion: every stage done, BitBot on the line."""
    marks = "".join(
        f'<rect x="{x}" y="{GROUND + 12}" width="20" height="2" rx="1" '
        f'fill="{BORDER}"/>' for x in range(0, w, 48))
    bx, by, bw, bh, box = terminal_box(w)
    _, _, _, cmd, result = STAGES[-1]
    return (
        f'<g class="still">{marks}'
        + "".join(lifecycle_bar(w, [None] * len(STAGES))) + box +
        f'<text x="{bx + 12}" y="{by + 32}" font-family="{MONO}" '
        f'font-size="10.5" fill="{TEXT}" xml:space="preserve">'
        f'<tspan fill="{EMERALD}">$ </tspan>{esc(cmd)}</text>'
        f'<text x="{bx + 12}" y="{by + 47}" font-family="{MONO}" '
        f'font-size="10.5" fill="{EMERALD_LIGHT}">✓ {esc(result)}</text>'
        f'<ellipse cx="{BOT_CX}" cy="{GROUND + 3}" rx="30" ry="4" '
        f'fill="#000" opacity=".6"/>'
        f'<image x="{BOT_X}" y="{GROUND - BOT_H + 4}" width="{BOT_W}" '
        f'height="{BOT_H}" href="{sprite("bitbot-96.png")}"/>'
        + shipped_toast(w) + '</g>')


# ------------------------------------------------------------------ cards ---
# Each project card pairs a small animated illustration of what the project
# does with its name, summary and tags. Illustrations use CSS animation only,
# so the reduced-motion rule stills them.
CARD_W, CARD_H = 412, 176
ART = 128            # the illustration panel is ART x (CARD_H - 32)
SUMMARY_CHARS = 36   # Inter 12.5px in the ~240px text column

CARD_CSS = (
    "<style>"
    ".spin{transform-box:fill-box;transform-origin:50% 100%;"
    "animation:sw 3.2s ease-in-out infinite}"
    "@keyframes sw{0%,100%{transform:rotate(-55deg)}55%{transform:rotate(48deg)}}"
    ".blinkc{animation:bc 1.8s steps(1) infinite}"
    "@keyframes bc{50%{opacity:.25}}"
    ".draw{stroke-dasharray:240;animation:dr 2.6s linear infinite}"
    "@keyframes dr{from{stroke-dashoffset:240}to{stroke-dashoffset:0}}"
    ".rise{animation:ri 3s ease-in-out infinite}"
    "@keyframes ri{0%,100%{transform:translateY(0)}50%{transform:translateY(-6px)}}"
    ".wave{transform-box:fill-box;transform-origin:0 50%;"
    "animation:wv 1.6s ease-out infinite}"
    "@keyframes wv{0%{opacity:.9;transform:scale(.6)}100%{opacity:0;transform:scale(1.25)}}"
    ".hop{animation:hp 2.4s ease-in-out infinite}"
    "@keyframes hp{0%,100%{transform:translateX(0)}50%{transform:translateX(4px)}}"
    "@media (prefers-reduced-motion:reduce){*{animation:none!important}}"
    "</style>"
)


def art_eval(cx, cy):
    """openagent-eval: a score gauge whose needle sweeps, plus a checklist."""
    r = 34
    ticks = "".join(
        f'<line x1="{cx + (r - 6) * c:.1f}" y1="{cy - (r - 6) * s:.1f}" '
        f'x2="{cx + r * c:.1f}" y2="{cy - r * s:.1f}" stroke="{BORDER_ACTIVE}" '
        f'stroke-width="2"/>'
        for c, s in ((-1, 0), (-.71, .71), (0, 1), (.71, .71), (1, 0)))
    return (
        f'<path d="M{cx - r} {cy} A{r} {r} 0 0 1 {cx + r} {cy}" fill="none" '
        f'stroke="{ELEVATED}" stroke-width="8" stroke-linecap="round"/>'
        f'<path d="M{cx - r} {cy} A{r} {r} 0 0 1 {cx + r * .71:.1f} '
        f'{cy - r * .71:.1f}" fill="none" stroke="{EMERALD}" stroke-width="8" '
        f'stroke-linecap="round" opacity=".85"/>{ticks}'
        f'<line class="spin" x1="{cx}" y1="{cy}" x2="{cx}" y2="{cy - r + 8}" '
        f'stroke="{AMBER}" stroke-width="3" stroke-linecap="round"/>'
        f'<circle cx="{cx}" cy="{cy}" r="5" fill="{AMBER}"/>'
        + "".join(
            f'<g transform="translate({cx - 30} {cy + 18 + i * 14})">'
            f'<rect width="9" height="9" rx="2" fill="{EMERALD}" '
            f'fill-opacity=".2" stroke="{EMERALD}"/>'
            f'<path d="M2 4.5l2 2 3-4" stroke="{EMERALD_LIGHT}" fill="none" '
            f'stroke-width="1.4"/><rect x="15" y="3" width="{44 - i * 10}" '
            f'height="3" rx="1.5" fill="{BORDER_ACTIVE}"/></g>'
            for i in range(2)))


def art_bitbot(cx, cy):
    """bitbot: BitBot talking, with voice waves coming off it."""
    waves = "".join(
        f'<path class="wave" style="animation-delay:{i * .5}s" '
        f'd="M{cx + 26 + i * 8} {cy - 30} q10 14 0 28" fill="none" '
        f'stroke="{EMERALD_LIGHT}" stroke-width="2" stroke-linecap="round"/>'
        for i in range(3))
    return (
        f'<g class="rise"><image x="{cx - 34}" y="{cy - 58}" width="48" '
        f'height="67" href="{sprite("bitbot-96.png")}"/></g>{waves}'
        f'<rect x="{cx - 44}" y="{cy + 22}" width="88" height="20" rx="10" '
        f'fill="{EMERALD}" fill-opacity=".12" stroke="{EMERALD}" '
        f'stroke-opacity=".5"/>'
        f'<text x="{cx}" y="{cy + 36}" font-family="{MONO}" font-size="10" '
        f'fill="{EMERALD_LIGHT}" text-anchor="middle">"hey bitbot"</text>')


def art_memory(cx, cy):
    """localmem-mcp: a memory chip whose cells light up as it remembers."""
    out = [f'<rect x="{cx - 38}" y="{cy - 34}" width="76" height="60" rx="6" '
           f'fill="{TERMINAL}" stroke="{VIOLET}" stroke-opacity=".6"/>']
    for i in range(7):   # pins
        for side in (-1, 1):
            out.append(f'<rect x="{cx - 33 + i * 11}" '
                       f'y="{cy - 40 if side < 0 else cy + 26}" width="5" '
                       f'height="6" fill="{BORDER_ACTIVE}"/>')
    for r in range(4):
        for c in range(6):
            on = (r * 6 + c) % 3 != 1
            delay = ((r * 6 + c) * 37 % 17) / 10
            cls = (f' class="blinkc" style="animation-delay:{delay}s"'
                   if on else "")
            out.append(
                f'<rect{cls} x="{cx - 30 + c * 10.5:.1f}" y="{cy - 26 + r * 12}" '
                f'width="7" height="8" rx="1.5" '
                f'fill="{VIOLET if on else ELEVATED}"/>')
    out.append(f'<text x="{cx}" y="{cy + 48}" font-family="{MONO}" '
               f'font-size="10" fill="{MUTED}" text-anchor="middle">'
               f'0 API calls</text>')
    return "".join(out)


def art_dock(cx, cy):
    """modeldock: model packages sliding into a dock."""
    out = [f'<rect x="{cx - 44}" y="{cy + 18}" width="88" height="8" rx="3" '
           f'fill="{BORDER_ACTIVE}"/>']
    boxes = [(-30, CYAN, "q4"), (0, VIOLET, "gguf"), (30, EMERALD, "8b")]
    for i, (dx, color, label) in enumerate(boxes):
        out.append(
            f'<g class="hop" style="animation-delay:{i * .3}s">'
            f'<rect x="{cx + dx - 13}" y="{cy - 10}" width="26" height="28" '
            f'rx="4" fill="{color}" fill-opacity=".15" stroke="{color}"/>'
            f'<line x1="{cx + dx - 13}" y1="{cy - 2}" x2="{cx + dx + 13}" '
            f'y2="{cy - 2}" stroke="{color}" stroke-opacity=".6"/>'
            f'<text x="{cx + dx}" y="{cy + 12}" font-family="{MONO}" '
            f'font-size="8.5" fill="{color}" text-anchor="middle">{label}'
            f'</text></g>')
    out.append(f'<text x="{cx}" y="{cy - 26}" font-family="{MONO}" '
               f'font-size="10" fill="{MUTED}" text-anchor="middle">'
               f'ollama · lm studio</text>')
    out.append(f'<text x="{cx}" y="{cy + 44}" font-family="{MONO}" '
               f'font-size="10" fill="{MUTED}" text-anchor="middle">'
               f'llama.cpp</text>')
    return "".join(out)


def art_migrate(cx, cy):
    """prompt-migrate: a version timeline, upgrade forward and back."""
    xs = [cx - 36, cx, cx + 36]
    out = [f'<line x1="{xs[0]}" y1="{cy}" x2="{xs[2]}" y2="{cy}" '
           f'stroke="{BORDER_ACTIVE}" stroke-width="2"/>',
           f'<line class="draw" x1="{xs[0]}" y1="{cy}" x2="{xs[2]}" '
           f'y2="{cy}" stroke="{CYAN}" stroke-width="2"/>']
    for i, x in enumerate(xs):
        color = CYAN if i < 2 else EMERALD
        out.append(f'<circle cx="{x}" cy="{cy}" r="9" fill="{TERMINAL}" '
                   f'stroke="{color}" stroke-width="2"/>'
                   f'<text x="{x}" y="{cy + 3.5}" font-family="{MONO}" '
                   f'font-size="9" fill="{color}" text-anchor="middle">'
                   f'v{i + 1}</text>')
    out.append(
        f'<text x="{cx}" y="{cy - 24}" font-family="{MONO}" font-size="10" '
        f'fill="{EMERALD}" text-anchor="middle">upgrade →</text>'
        f'<text x="{cx}" y="{cy + 32}" font-family="{MONO}" font-size="10" '
        f'fill="{AMBER}" text-anchor="middle">← downgrade</text>')
    return "".join(out)


def art_heart(cx, cy):
    """repo-heart: a heartbeat line running across the repo."""
    pts = (f"M{cx - 46} {cy} h20 l6 -14 l8 30 l8 -36 l7 26 l5 -6 h38")
    return (
        f'<path d="{pts}" fill="none" stroke="{ELEVATED}" stroke-width="3"/>'
        f'<path class="draw" d="{pts}" fill="none" stroke="#f472b6" '
        f'stroke-width="2.5" stroke-linejoin="round" stroke-linecap="round"/>'
        f'<path class="blinkc" d="M{cx} {cy + 40} c-12 -8 -14 -18 -6 -21 '
        f'c4 -1.5 6 1 6 3 c0 -2 2 -4.5 6 -3 c8 3 6 13 -6 21z" '
        f'fill="#f472b6" opacity=".85"/>'
        f'<text x="{cx}" y="{cy - 30}" font-family="{MONO}" font-size="10" '
        f'fill="{MUTED}" text-anchor="middle">24/7 · actions</text>')


PROJECTS = [
    {
        "name": "openagent-eval", "owner": "OpenAgentHQ",
        "badge": ("flagship", AMBER), "art": art_eval,
        "summary": ["Local-first evaluation for RAG",
                    "systems and AI agents. 18+",
                    "metrics, CLI and SDK."],
        "tags": ["evals", "rag", "agents"],
    },
    {
        "name": "bitbot", "owner": "himanshu231204",
        "badge": ("building now", EMERALD), "art": art_bitbot,
        "summary": ["Voice-first assistant for Windows",
                    "that sees your screen and talks",
                    "back. Gemini Live + Google ADK."],
        "tags": ["voice", "gemini-live", "adk"],
    },
    {
        "name": "localmem-mcp", "owner": "OpenAgentHQ",
        "badge": ("mcp server", VIOLET), "art": art_memory,
        "summary": ["Persistent, private memory for",
                    "AI agents that runs entirely on",
                    "your machine. No API keys."],
        "tags": ["mcp", "memory", "local-first"],
    },
    {
        "name": "modeldock", "owner": "OpenAgentHQ",
        "badge": ("good first issues", CYAN), "art": art_dock,
        "summary": ["The package manager for local",
                    "LLMs: discover, download, verify",
                    "and load models."],
        "tags": ["local-llms", "ollama"],
    },
    {
        "name": "prompt-migrate", "owner": "himanshu231204",
        "badge": ("cli", VIOLET), "art": art_migrate,
        "summary": ["Alembic-style migrations for LLM",
                    "prompts and agent configs, with",
                    "drift checks per environment."],
        "tags": ["prompts", "llmops"],
    },
    {
        "name": "repo-heart", "owner": "OpenAgentHQ",
        "badge": ("github actions", CYAN), "art": art_heart,
        "summary": ["AI agents that triage issues,",
                    "review PRs and repair CI inside",
                    "GitHub Actions. No server."],
        "tags": ["agents", "ci"],
    },
]


def build_card(p):
    w, h = CARD_W, CARD_H
    for line in p["summary"]:
        if len(line) > SUMMARY_CHARS:
            raise SystemExit(f"card {p['name']}: '{line}' is {len(line)} "
                             f"chars, max is {SUMMARY_CHARS}")
    ax, ay, ah = 16, 16, h - 32
    tx = ax + ART + 18
    out = [
        svg_open(w, h), CARD_CSS,
        f'<defs>{dot_grid("adots")}</defs>',
        f'<rect x=".5" y=".5" width="{w - 1}" height="{h - 1}" rx="12" '
        f'fill="{SURFACE}" stroke="{BORDER}"/>',
        # illustration panel
        f'<rect x="{ax}" y="{ay}" width="{ART}" height="{ah}" rx="9" '
        f'fill="{TERMINAL}" stroke="{BORDER}"/>'
        f'<rect x="{ax}" y="{ay}" width="{ART}" height="{ah}" rx="9" '
        f'fill="url(#adots)"/>',
        p["art"](ax + ART / 2, ay + ah / 2 + 4),
    ]
    label, color = p["badge"]
    _, badge = pill(tx, 18, label, color, size=9, pad=6, h=17, upper=True)
    out.append(badge)
    out.append(
        f'<text x="{tx}" y="{56}" font-family="{MONO}" font-size="10.5" '
        f'fill="{MUTED}">{esc(p["owner"])} /</text>'
        f'<text x="{tx}" y="{76}" font-family="{MONO}" font-size="16" '
        f'font-weight="700" fill="{TEXT}">{esc(p["name"])}</text>')
    if tx + mono_w(p["name"], 16) > w - 14:
        raise SystemExit(f"card {p['name']}: title overflows")
    y = 98
    for line in p["summary"]:
        out.append(f'<text x="{tx}" y="{y}" font-size="12.5" '
                   f'fill="{TEXT_2}">{esc(line)}</text>')
        y += 18
    x = tx
    for tag in p["tags"]:
        tw = mono_w("#" + tag, 10) + 12
        out.append(
            f'<text x="{x + 6:.1f}" y="{h - 20}" font-family="{MONO}" '
            f'font-size="10" fill="{CYAN}">#{esc(tag)}</text>')
        x += tw
    out.append(
        f'<text x="{w - 16}" y="{h - 20}" font-family="{MONO}" '
        f'font-size="11" fill="{MUTED}" text-anchor="end">↗</text>')
    out.append("</svg>")
    write(f"card-{p['name']}", out)


# ---------------------------------------------------------------- writing ---
# Writing and notes as small documents with a folded corner, three to a row.
DOC_W, DOC_H = 268, 132

WRITING = [
    ("writing-builders-brief", "newsletter", VIOLET, "Builder's Brief",
     ["Building and shipping", "AI systems, every issue."]),
    ("writing-articles", "articles", CYAN, "bityodha.in/writing",
     ["Agents, RAG and", "developer tooling."]),
    ("writing-adk-notes", "visual notes · 96 pages", AMBER,
     "Google ADK 2.x Notes", ["Production agents with", "Google's ADK."]),
    ("writing-system-design", "runnable repo", EMERALD,
     "system-design-fundamentals",
     ["16 demos and a RAG API", "across six scaling stages."]),
    ("writing-prompt-engineering", "course repo", EMERALD,
     "prompt-engineering-mastery",
     ["7 modules: reasoning,", "RAG, security, evaluation."]),
    ("writing-ml-mastery", "learning repo", EMERALD, "ml-mastery",
     ["Math-first ML with", "notebooks and guides."]),
]


def build_doc(name, kind, color, title, lines):
    w, h, fold = DOC_W, DOC_H, 18
    out = [
        svg_open(w, h),
        f'<path d="M.5 10.5a10 10 0 0 1 10-10H{w - fold - .5}L{w - .5} '
        f'{fold + .5}V{h - 10.5}a10 10 0 0 1-10 10H10.5a10 10 0 0 1-10-10z" '
        f'fill="{SURFACE}" stroke="{BORDER}"/>',
        f'<path d="M{w - fold - .5} .5V{fold - 4}a4 4 0 0 0 4 4H{w - .5}" '
        f'fill="{ELEVATED}" stroke="{BORDER}"/>',
        f'<rect x="0" y="18" width="3" height="28" fill="{color}"/>',
        f'<text x="18" y="30" font-family="{MONO}" font-size="9.5" '
        f'fill="{color}" letter-spacing=".08em">{esc(kind.upper())}</text>',
        f'<text x="18" y="56" font-family="{MONO}" font-size="13" '
        f'font-weight="700" fill="{TEXT}">{esc(title)}</text>',
    ]
    if 18 + mono_w(title, 13) > w - 12:
        raise SystemExit(f"doc {name}: title overflows")
    y = 80
    for line in lines:
        out.append(f'<text x="18" y="{y}" font-size="12" fill="{TEXT_2}">'
                   f'{esc(line)}</text>')
        y += 17
    out.append(f'<text x="{w - 16}" y="{h - 14}" font-family="{MONO}" '
               f'font-size="11" fill="{MUTED}" text-anchor="end">read ↗</text>')
    out.append("</svg>")
    write(name, out)


# ------------------------------------------------------------ open source ---
# Open-source repos as commit-graph cards: a branch line with commit dots
# merging into the repo's main line, then the repo, my role and my work.
OSS_W, OSS_H = 412, 104

OSS = [
    ("oss-openwiki", "langchain-ai", "openwiki", "contributor", CYAN,
     "Env parsing, secret redaction, CLI fixes", 4),
    ("oss-deepagents", "langchain-ai", "deepagents", "contributor", CYAN,
     "Windows update guidance", 1),
    ("oss-openagent-eval", "OpenAgentHQ", "openagent-eval", "maintainer",
     EMERALD, "Reviews and releases, 30+ contributors", 5),
    ("oss-modeldock", "OpenAgentHQ", "modeldock", "contributor", VIOLET,
     "LM Studio runtime adapter, CI/CD fixes", 3),
]


def build_oss(name, org, repo, role, color, work, commits):
    w, h = OSS_W, OSS_H
    out = [svg_open(w, h),
           f'<rect x=".5" y=".5" width="{w - 1}" height="{h - 1}" rx="12" '
           f'fill="{SURFACE}" stroke="{BORDER}"/>']
    # commit graph: main line on the left, a branch with N commits merging
    mx, top, bot = 26, 18, h - 18
    bx = mx + 22
    out.append(f'<line x1="{mx}" y1="{top}" x2="{mx}" y2="{bot}" '
               f'stroke="{BORDER_ACTIVE}" stroke-width="2"/>')
    by0, by1 = top + 14, bot - 14
    out.append(
        f'<path d="M{mx} {top + 4} C{mx} {by0} {bx} {top + 4} {bx} {by0} '
        f'V{by1} C{bx} {bot - 4} {mx} {by1} {mx} {bot - 4}" fill="none" '
        f'stroke="{color}" stroke-width="2"/>')
    n = max(1, min(commits, 5))
    for i in range(n):
        cy = by0 + (by1 - by0) * (i + .5) / n
        out.append(f'<circle cx="{bx}" cy="{cy:.1f}" r="3.5" fill="{SURFACE}" '
                   f'stroke="{color}" stroke-width="2"/>')
    out.append(f'<circle cx="{mx}" cy="{bot - 4}" r="4.5" fill="{color}"/>')
    tx = bx + 24
    out.append(
        f'<text x="{tx}" y="34" font-family="{MONO}" font-size="10.5" '
        f'fill="{MUTED}">{esc(org)} /</text>'
        f'<text x="{tx}" y="56" font-family="{MONO}" font-size="15" '
        f'font-weight="700" fill="{TEXT}">{esc(repo)}</text>'
        f'<text x="{tx}" y="80" font-size="12" fill="{TEXT_2}">'
        f'{esc(work)}</text>')
    _, badge = pill(w - 16 - (mono_w(role.upper(), 9) + 12), 18, role, color,
                    size=9, pad=6, h=17, upper=True)
    out.append(badge)
    if tx + len(work) * 6.3 > w - 12:
        raise SystemExit(f"oss {name}: work line overflows")
    out.append("</svg>")
    write(name, out)


# ------------------------------------------------------------------- keys ---
# Social links as mechanical keycaps, one SVG per key so each one links.
# The keys press themselves in turn, like someone typing across the row.
KEY_H = 88
KEY_W = 160
TYPE_LOOP = 7.2      # seconds for one pass of typing across all keys

KEYS = [  # file, glyph, label, call to action, colour, wide
    ("key-linkedin", "in", "linkedin", "connect", CYAN, False),
    ("key-x", "X", "x", "follow", TEXT, False),
    ("key-youtube", "▶", "youtube", "watch", AMBER, False),
    ("key-devto", "DEV", "dev.to", "read", TEXT, False),
    ("key-newsletter", "BB", "brief", "subscribe", VIOLET, False),
    ("key-gumroad", "$", "gumroad", "notes", AMBER, False),
    ("key-pypi", "py", "pypi", "packages", CYAN, False),
    ("key-email", "@", "email", "say hi", EMERALD, False),
    ("key-bityodha", "↵", "bityodha.in", "projects · writing · bitbot",
     EMERALD, True),
]


def build_key(i, name, glyph, label, handle, color, wide):
    w = KEY_W * 2 + 10 if wide else KEY_W
    h = KEY_H
    delay = i * TYPE_LOOP / (len(KEYS) + 2)
    css = (
        "<style>"
        f".cap{{animation:press {TYPE_LOOP}s ease-in-out infinite;"
        f"animation-delay:{delay:.2f}s}}"
        "@keyframes press{0%,6%,100%{transform:translateY(0)}"
        "2%{transform:translateY(4px)}}"
        f".lit{{animation:lit {TYPE_LOOP}s ease-in-out infinite;"
        f"animation-delay:{delay:.2f}s;opacity:.0}}"
        "@keyframes lit{0%,100%{opacity:0}2%{opacity:1}12%{opacity:0}}"
        "@media (prefers-reduced-motion:reduce){*{animation:none!important}}"
        "</style>")
    out = [
        svg_open(w, h), css,
        f'<defs><linearGradient id="top" x1="0" y1="0" x2="0" y2="1">'
        f'<stop offset="0" stop-color="#26262b"/>'
        f'<stop offset="1" stop-color="{ELEVATED}"/></linearGradient>'
        f'<radialGradient id="glow"><stop offset="0" stop-color="{color}" '
        f'stop-opacity=".45"/><stop offset="1" stop-color="{color}" '
        f'stop-opacity="0"/></radialGradient></defs>',
        # key well and the cap's skirt
        f'<rect x="2" y="6" width="{w - 4}" height="{h - 8}" rx="12" '
        f'fill="{TERM_BAR}" stroke="{BORDER}"/>',
        f'<ellipse class="lit" cx="{w / 2}" cy="{h / 2 + 4}" rx="{w / 2}" '
        f'ry="{h / 2}" fill="url(#glow)"/>',
        f'<g class="cap">'
        f'<rect x="6" y="4" width="{w - 12}" height="{h - 14}" rx="10" '
        f'fill="{SURFACE}" stroke="{BORDER_ACTIVE}"/>'
        f'<rect x="12" y="7" width="{w - 24}" height="{h - 26}" rx="8" '
        f'fill="url(#top)" stroke="{BORDER}"/>'
        f'<rect x="12" y="{h - 22}" width="{w - 24}" height="3" rx="1.5" '
        f'fill="{color}" opacity=".55"/>'
        f'<text x="24" y="38" font-family="{MONO}" font-size="20" '
        f'font-weight="700" fill="{color}">{esc(glyph)}</text>'
        f'<text x="{w - 22}" y="30" font-family="{MONO}" font-size="12" '
        f'font-weight="600" fill="{TEXT}" text-anchor="end">{esc(label)}'
        f'</text>'
        f'<text x="{w - 22}" y="50" font-family="{MONO}" font-size="9.5" '
        f'fill="{MUTED}" text-anchor="end">{esc(handle)}</text>'
        f'</g>',
    ]
    if 24 + mono_w(glyph, 20) + 10 > w - 22 - max(mono_w(label, 12),
                                                  mono_w(handle, 9.5)):
        raise SystemExit(f"key {name}: legends collide")
    out.append("</svg>")
    write(name, out)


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


# ----------------------------------------------------------------- secret ---
# The easter egg behind `sudo bitbot --secret`: BitBot in sunglasses, with a
# dev joke that changes every few seconds.
JOKES = [
    ("Why do programmers prefer dark mode?", "Because light attracts bugs."),
    ("My code works and I don't know why.", "My code broke and I don't know why."),
    ("I asked the agent to fix one bug.", "It opened a PR with 47 files."),
    ("There are 10 kinds of people.", "Those who read binary and those who don't."),
    ("It works on my machine.", "Then we'll ship your machine."),
]


def build_secret():
    w, h = WIDTH, 230
    n = len(JOKES)
    period = n * 4
    css = ["<style>.joke{opacity:0;animation:jk %ds infinite}" % period,
           "@keyframes jk{0%%,%.1f%%{opacity:1}%.1f%%,100%%{opacity:0}}"
           % (100 / n - 2, 100 / n),
           "@media (prefers-reduced-motion:reduce){.joke{animation:none}"
           ".joke0{opacity:1}}</style>"]
    out = [svg_open(w, h), STYLE, "".join(css),
           f"<defs>{dot_grid()}</defs>",
           *tui_window(w, h, "sudo bitbot --secret", ("access granted", AMBER))]
    # BitBot in sunglasses
    s = 120 / 355
    bx, by = 44, 72
    bw = 257 * s
    out.append(f'<g transform="translate({bx} {by})"><g class="bob">'
               f'<image width="{bw:.1f}" height="120" '
               f'href="{sprite("bitbot-180.png")}"/>'
               f'<path d="M{70 * s:.1f} {150 * s:.1f} h{126 * s:.1f} '
               f'v{20 * s:.1f} q-4 {22 * s:.1f} -{24 * s:.1f} {22 * s:.1f} '
               f'h-{18 * s:.1f} q-{18 * s:.1f} 0 -{24 * s:.1f} -{20 * s:.1f} '
               f'h-{14 * s:.1f} q-{6 * s:.1f} {20 * s:.1f} -{24 * s:.1f} '
               f'{20 * s:.1f} h-{18 * s:.1f} q-{20 * s:.1f} 0 -{24 * s:.1f} '
               f'-{22 * s:.1f} z" fill="#050505" stroke="{AMBER}" '
               f'stroke-width="1"/>'
               f'<rect x="{80 * s:.1f}" y="{154 * s:.1f}" width="{14 * s:.1f}" '
               f'height="{4 * s:.1f}" rx="1" fill="#ffffff" opacity=".7"/>'
               f'</g></g>')
    tx = 200
    out.append(f'<text x="{tx}" y="76" font-family="{MONO}" font-size="12" '
               f'fill="{AMBER}">[sudo] password for visitor: ********</text>'
               f'<text x="{tx}" y="98" font-family="{MONO}" font-size="12" '
               f'fill="{EMERALD}">✓ access granted. you found the secret room.'
               f'</text>')
    for i, (q, a) in enumerate(JOKES):
        out.append(f'<g class="joke joke{i}" style="animation-delay:{i * 4}s">'
                   f'<text x="{tx}" y="140" font-family="{MONO}" '
                   f'font-size="13" fill="{TEXT}">&gt; {esc(q)}</text>'
                   f'<text x="{tx}" y="164" font-family="{MONO}" '
                   f'font-size="13" fill="{CYAN}">&gt; {esc(a)}</text></g>')
    out.append(f'<text x="{tx}" y="204" font-family="{MONO}" '
               f'font-size="10.5" fill="{MUTED}">psst: view this README\'s '
               f'source for one more secret</text>')
    out.append("</svg>")
    write("secret", out)


if __name__ == "__main__":
    print("building assets")
    build_hero()
    build_focus()
    build_game()
    for project in PROJECTS:
        build_card(project)
    for doc in WRITING:
        build_doc(*doc)
    for item in OSS:
        build_oss(*item)
    for i, key in enumerate(KEYS):
        build_key(i, *key)
    build_stack()
    build_status()
    build_secret()
