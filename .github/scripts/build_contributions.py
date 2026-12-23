#!/usr/bin/env python3
"""Draw BitBot scanning the contribution graph, in bityodha.in's style.

Fetches the last year of contributions from GitHub's GraphQL API and writes
one animated SVG: BitBot glides over the graph, its scan beam lights up each
week as it passes, and four metric tiles show the year's total, the current
and longest streaks, and the best day.

Runs daily in .github/workflows/contributions.yml, which publishes the SVG to
the `output` branch. Stdlib only.

Usage:
    GITHUB_TOKEN=... python3 .github/scripts/build_contributions.py \
        --user himanshu231204 --out dist/contributions.svg
    python3 .github/scripts/build_contributions.py --sample --out /tmp/c.svg
"""

import argparse
import datetime as dt
import json
import os
import random
import urllib.request
from pathlib import Path

from build_terminal_svgs import (
    BORDER, CYAN, ELEVATED, BORDER_ACTIVE, EMERALD, EMERALD_LIGHT, MONO,
    MUTED, STYLE, SURFACE, TEXT, TEXT_2, esc, mono_w, sprite, svg_open,
    tui_window,
)

QUERY = """
query($login: String!) {
  user(login: $login) {
    contributionsCollection {
      contributionCalendar {
        totalContributions
        weeks { contributionDays { date contributionCount contributionLevel } }
      }
    }
  }
}
"""

LEVELS = {"NONE": 0, "FIRST_QUARTILE": 1, "SECOND_QUARTILE": 2,
          "THIRD_QUARTILE": 3, "FOURTH_QUARTILE": 4}
SHADES = ["#18181b", "#064e3b", "#047857", "#10b981", "#6ee7b7"]

CELL, GAP = 11, 3
STEP = CELL + GAP
GRID_X = 58
GRID_Y = 140
BOT_W, BOT_H = 43, 60
LOOP = 9.0          # seconds per scan, including the pause at the end
SWEEP = 6.0         # seconds the beam takes to cross the graph


def fetch(user, token):
    body = json.dumps({"query": QUERY, "variables": {"login": user}}).encode()
    req = urllib.request.Request(
        "https://api.github.com/graphql", data=body,
        headers={"Authorization": f"bearer {token}",
                 "Content-Type": "application/json",
                 "User-Agent": "profile-contributions-card"})
    with urllib.request.urlopen(req, timeout=30) as resp:
        data = json.load(resp)
    if data.get("errors"):
        raise SystemExit(f"GraphQL error: {data['errors']}")
    cal = data["data"]["user"]["contributionsCollection"]["contributionCalendar"]
    weeks = [[(d["date"], d["contributionCount"], LEVELS[d["contributionLevel"]])
              for d in w["contributionDays"]] for w in cal["weeks"]]
    return weeks, cal["totalContributions"]


def sample():
    """Made-up data for local previews only."""
    rnd = random.Random(7)
    end = dt.date.today()
    start = end - dt.timedelta(days=end.weekday() + 1 + 52 * 7)
    weeks, week, total = [], [], 0
    day = start
    while day <= end:
        n = 0 if rnd.random() < 0.3 else rnd.choice([1, 2, 3, 5, 8, 13])
        lvl = 0 if n == 0 else min(4, 1 + n // 4)
        week.append((day.isoformat(), n, lvl))
        total += n
        if len(week) == 7:
            weeks.append(week)
            week = []
        day += dt.timedelta(days=1)
    if week:
        weeks.append(week)
    return weeks, total


def streaks(days):
    """Current streak (may end yesterday, since today may still be empty)
    and longest streak, in days."""
    longest = run = 0
    for _, n, _ in days:
        run = run + 1 if n else 0
        longest = max(longest, run)
    current = 0
    tail = list(days)
    if tail and tail[-1][1] == 0:
        tail = tail[:-1]
    for _, n, _ in reversed(tail):
        if not n:
            break
        current += 1
    return current, longest


def plural(n, word):
    return f"{n} {word}" if n == 1 else f"{n} {word}s"


def fmt_date(iso):
    d = dt.date.fromisoformat(iso)
    return f"{d.strftime('%b')} {d.day}"


def build(weeks, total, updated):
    days = [d for w in weeks for d in w]
    current, longest = streaks(days)
    best = max(days, key=lambda d: d[1])
    n_weeks = len(weeks)
    grid_w = n_weeks * STEP - GAP
    w = 840
    h = 348

    out = [svg_open(w, h), STYLE,
           f'<defs><linearGradient id="beam" x1="0" y1="0" x2="0" y2="1">'
           f'<stop offset="0" stop-color="{EMERALD_LIGHT}" stop-opacity=".9"/>'
           f'<stop offset="1" stop-color="{EMERALD}" stop-opacity=".05"/>'
           f'</linearGradient></defs>',
           *tui_window(w, h, "bitbot --scan contributions",
                       (f"synced {updated}", CYAN))]

    # weekday and month labels
    for row, label in ((1, "Mon"), (3, "Wed"), (5, "Fri")):
        out.append(f'<text x="22" y="{GRID_Y + row * STEP + 9}" '
                   f'font-family="{MONO}" font-size="9.5" fill="{MUTED}">'
                   f'{label}</text>')
    last_month, last_col = None, -9
    for c, week in enumerate(weeks):
        month = week[0][0][:7]
        if month != last_month and c - last_col >= 3 and c < n_weeks - 1:
            name = dt.date.fromisoformat(week[0][0]).strftime("%b")
            out.append(f'<text x="{GRID_X + c * STEP}" y="{GRID_Y - 8}" '
                       f'font-family="{MONO}" font-size="9.5" '
                       f'fill="{MUTED}">{name}</text>')
            last_col = c
        last_month = month

    # the graph: each week lights up as the beam reaches it
    start_x = GRID_X - 16
    span = grid_w + 24

    def t_at(x):
        return SWEEP * (x - start_x) / span

    def kt(t):
        return f"{max(0.0, min(1.0, t / LOOP)):.4f}"

    for c, week in enumerate(weeks):
        cx = GRID_X + c * STEP
        t = t_at(cx + CELL / 2)
        cells = "".join(
            f'<rect x="{cx}" y="{GRID_Y + dt.date.fromisoformat(d).isoweekday() % 7 * STEP}" '
            f'width="{CELL}" height="{CELL}" rx="2.5" fill="{SHADES[lvl]}"'
            f'{"" if lvl else f" stroke={chr(34)}{BORDER}{chr(34)}"}/>'
            for d, _, lvl in week)
        out.append(
            f'<g class="lit" opacity="1"><animate attributeName="opacity" '
            f'values=".22;.22;1;1" keyTimes="0;{kt(t - .05)};{kt(t + .25)};1" '
            f'dur="{LOOP}s" repeatCount="indefinite"/>{cells}</g>')

    # BitBot with its scan beam, gliding left to right, then resting
    bot_y = 52
    beam_top = bot_y + BOT_H - 4
    beam_h = GRID_Y + 7 * STEP - beam_top
    end_x = start_x + span
    out.append(
        f'<image class="still" x="{end_x - BOT_W / 2}" y="{bot_y}" '
        f'width="{BOT_W}" height="{BOT_H}" href="{sprite("bitbot-60.png")}"/>')
    out.append(
        f'<g class="anim"><animateTransform attributeName="transform" '
        f'type="translate" values="{start_x} 0;{end_x} 0;{end_x} 0" '
        f'keyTimes="0;{kt(SWEEP)};1" dur="{LOOP}s" repeatCount="indefinite"/>'
        f'<g><animate attributeName="opacity" values="1;1;0;0" '
        f'keyTimes="0;{kt(SWEEP - .2)};{kt(SWEEP + .3)};1" dur="{LOOP}s" '
        f'repeatCount="indefinite"/>'
        f'<rect x="-9" y="{beam_top}" width="18" height="{beam_h}" '
        f'fill="url(#beam)" opacity=".28"/>'
        f'<rect x="-1" y="{beam_top}" width="2" height="{beam_h}" '
        f'fill="url(#beam)"/></g>'
        f'<g><animateTransform attributeName="transform" type="translate" '
        f'values="0 0;0 -3;0 0" dur=".8s" repeatCount="indefinite"/>'
        f'<image x="{-BOT_W / 2}" y="{bot_y}" width="{BOT_W}" height="{BOT_H}" '
        f'href="{sprite("bitbot-60.png")}"/></g></g>')

    # "scan complete" bubble once BitBot reaches the end
    msg = f"scan complete · {current}-day streak"
    bw = mono_w(msg, 11) + 20
    bx, by = end_x - BOT_W / 2 - 10 - bw, bot_y + 14
    out.append(
        f'<g class="lit" opacity="0"><animate attributeName="opacity" '
        f'values="0;0;1;1" '
        f'keyTimes="0;{kt(SWEEP)};{kt(SWEEP + .3)};1" dur="{LOOP}s" '
        f'repeatCount="indefinite"/>'
        f'<rect x="{bx:.1f}" y="{by}" width="{bw:.1f}" height="24" rx="7" '
        f'fill="{ELEVATED}" stroke="{BORDER_ACTIVE}"/>'
        f'<text x="{bx + 10:.1f}" y="{by + 16}" font-family="{MONO}" '
        f'font-size="11" fill="{TEXT}">{esc(msg)}</text></g>')

    # legend
    ly = GRID_Y + 7 * STEP + 8
    lx = GRID_X + grid_w - (5 * STEP - GAP) - mono_w("more", 9.5) - 6
    out.append(f'<text x="{lx - mono_w("less ", 9.5):.1f}" y="{ly + 9}" '
               f'font-family="{MONO}" font-size="9.5" fill="{MUTED}">less'
               f'</text>')
    for i, shade in enumerate(SHADES):
        out.append(f'<rect x="{lx + i * STEP:.1f}" y="{ly}" width="{CELL}" '
                   f'height="{CELL}" rx="2.5" fill="{shade}"'
                   f'{f" stroke={chr(34)}{BORDER}{chr(34)}" if i == 0 else ""}/>')
    out.append(f'<text x="{lx + 5 * STEP + 2:.1f}" y="{ly + 9}" '
               f'font-family="{MONO}" font-size="9.5" fill="{MUTED}">more'
               f'</text>')

    # metric tiles
    tiles = [
        (f"{total:,}", "contributions · last year", EMERALD),
        (plural(current, "day"), "current streak", EMERALD_LIGHT),
        (plural(longest, "day"), "longest streak", CYAN),
        (f"{best[1]}", f"best day · {fmt_date(best[0])}", TEXT),
    ]
    gap = 12
    tw = (w - 40 - gap * 3) / 4
    ty = h - 76
    for i, (value, label, color) in enumerate(tiles):
        x = 20 + i * (tw + gap)
        out.append(
            f'<rect x="{x + .5:.1f}" y="{ty + .5}" width="{tw - 1:.1f}" '
            f'height="58" rx="10" fill="{SURFACE}" stroke="{BORDER}"/>'
            f'<text x="{x + 16:.1f}" y="{ty + 28}" font-size="20" '
            f'font-weight="700" fill="{color}">{esc(value)}</text>'
            f'<text x="{x + 16:.1f}" y="{ty + 46}" font-family="{MONO}" '
            f'font-size="10.5" fill="{TEXT_2}">{esc(label)}</text>')
    out.append("</svg>")
    return "\n".join(out) + "\n"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--user", default="himanshu231204")
    ap.add_argument("--out", required=True)
    ap.add_argument("--sample", action="store_true",
                    help="use made-up data for a local preview")
    args = ap.parse_args()
    if args.sample:
        weeks, total = sample()
    else:
        token = os.environ.get("GITHUB_TOKEN")
        if not token:
            raise SystemExit("GITHUB_TOKEN is not set")
        weeks, total = fetch(args.user, token)
    updated = dt.datetime.now(dt.timezone.utc).date().isoformat()
    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(build(weeks, total, updated), encoding="utf-8")
    print(f"wrote {out} ({total} contributions)")


if __name__ == "__main__":
    main()
