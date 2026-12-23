#!/usr/bin/env python3
"""Build the profile's live cards. Runs hourly in profile-live.yml.

  bitbot-now.svg      BitBot's mood (from the last week of contributions)
                      and a day or night scene by the time in India
  last-shipped.svg    the latest public commit, typed out like `git log`
  latest-article.svg  the newest DEV article
  latest-short.svg    the newest YouTube Short

A card whose source can't be reached falls back to a plain link card, so
one flaky API never breaks the profile. Stdlib only.

Usage:
    GITHUB_TOKEN=... python3 .github/scripts/build_live.py --out dist
    python3 .github/scripts/build_live.py --sample --out /tmp/live
"""

import argparse
import datetime as dt
import json
import os
import re
import textwrap
import urllib.request
import xml.etree.ElementTree as ET
from pathlib import Path

from build_contributions import fetch as fetch_calendar, sample, streaks
from build_terminal_svgs import (
    AMBER, BORDER, BORDER_ACTIVE, CYAN, ELEVATED, EMERALD, EMERALD_LIGHT,
    MONO, MUTED, STYLE, SURFACE, TERM_BAR, TERMINAL, TEXT, TEXT_2, VIOLET,
    dot_grid, esc, mono_w, sprite, svg_open, tui_window,
)

USER = "himanshu231204"
DEV_USER = "himanshu231204"
YOUTUBE_CHANNEL = "UCx9ZIibgks2SXqO1lxINEHA"
IST = dt.timezone(dt.timedelta(hours=5, minutes=30))
AWAKE = (8, 23)      # Hk's day in India: 08:00 to 23:00

# BitBot sprite (96px tall crop of the site's idle-static.png) geometry
SCALE = 96 / 355
EYES = [(82, 147, 21, 35), (163, 147, 20, 35)]
ANTENNA = (144, 19)
BOT_W, BOT_H = 69, 96

MOODS = {
    "shipping": ("shipping mode", AMBER, "on a roll: the antenna is glowing"),
    "happy": ("happy", EMERALD, "streak alive, all tests green"),
    "chill": ("chill", CYAN, "thinking before the next build"),
    "sleepy": ("sleepy", VIOLET, "quiet few days, recharging"),
}


# ----------------------------------------------------------------- fetch ---
def get_json(url, token=None):
    headers = {"User-Agent": "profile-live-cards",
               "Accept": "application/json"}
    if token:
        headers["Authorization"] = f"Bearer {token}"
    req = urllib.request.Request(url, headers=headers)
    with urllib.request.urlopen(req, timeout=30) as resp:
        return json.load(resp)


def last_commit(token):
    """Latest commit from the newest public push: (repo, sha, message, when)."""
    events = get_json(
        f"https://api.github.com/users/{USER}/events/public?per_page=50",
        token)
    for ev in events:
        if ev.get("type") != "PushEvent":
            continue
        repo = ev["repo"]["name"]
        sha = ev["payload"].get("head")
        # skip the profile repo itself, or the card would show its own refresh
        if not sha or repo == f"{USER}/{USER}":
            continue
        commit = get_json(f"https://api.github.com/repos/{repo}/commits/{sha}",
                          token)
        message = commit["commit"]["message"].splitlines()[0]
        if message.startswith("Merge "):
            continue
        return repo, sha[:7], message, ev["created_at"]
    return None


def latest_article():
    items = get_json(
        f"https://dev.to/api/articles?username={DEV_USER}&per_page=1")
    if not items:
        return None
    a = items[0]
    return (a["title"], a.get("readable_publish_date", ""),
            a.get("reading_time_minutes"))


def latest_short():
    req = urllib.request.Request(
        f"https://www.youtube.com/feeds/videos.xml?channel_id={YOUTUBE_CHANNEL}",
        headers={"User-Agent": "profile-live-cards"})
    with urllib.request.urlopen(req, timeout=30) as resp:
        root = ET.parse(resp).getroot()
    ns = {"a": "http://www.w3.org/2005/Atom"}
    entry = root.find("a:entry", ns)
    if entry is None:
        return None
    title = entry.findtext("a:title", default="", namespaces=ns)
    published = entry.findtext("a:published", default="", namespaces=ns)
    when = ""
    if published:
        d = dt.datetime.fromisoformat(published.replace("Z", "+00:00"))
        when = f"{d.strftime('%b')} {d.day}"
    return title, when


# ------------------------------------------------------------------ mood ---
def pick_mood(days):
    """days: [(date, count, level)] oldest first."""
    last7 = sum(n for _, n, _ in days[-7:])
    last3 = sum(n for _, n, _ in days[-3:])
    current, _ = streaks(days)
    if last7 >= 50 or current >= 14:
        mood = "shipping"
    elif current >= 3:
        mood = "happy"
    elif last3 == 0:
        mood = "sleepy"
    else:
        mood = "chill"
    return mood, last7, current


def bot(x, y, mood, asleep):
    """BitBot at (x, y) with eyes and antenna set by mood and time."""
    parts = [f'<image x="{x}" y="{y}" width="{BOT_W}" height="{BOT_H}" '
             f'href="{sprite("bitbot-96.png")}"/>']
    closed = asleep or mood == "sleepy"
    if closed:
        for ex, ey, ew, eh in EYES:
            parts.append(
                f'<rect x="{x + ex * SCALE - 1:.1f}" y="{y + ey * SCALE - 1:.1f}" '
                f'width="{ew * SCALE + 2:.1f}" height="{eh * SCALE + 2:.1f}" '
                f'rx="2" fill="#0f1914"/>'
                f'<path d="M{x + ex * SCALE:.1f} {y + (ey + eh * .55) * SCALE:.1f} '
                f'q{ew * SCALE / 2:.1f} 3 {ew * SCALE:.1f} 0" fill="none" '
                f'stroke="{EMERALD_LIGHT}" stroke-width="1.6" '
                f'stroke-linecap="round"/>')
    ax, ay = x + ANTENNA[0] * SCALE, y + ANTENNA[1] * SCALE
    glow = AMBER if mood == "shipping" and not asleep else EMERALD_LIGHT
    parts.append(f'<circle class="pulse" cx="{ax:.1f}" cy="{ay:.1f}" r="7" '
                 f'fill="{glow}" opacity=".45"/>')
    return "".join(parts)


def build_now(days, now):
    mood, last7, current = pick_mood(days)
    label, color, why = MOODS[mood]
    hour = now.hour
    asleep = not (AWAKE[0] <= hour < AWAKE[1])
    w, h = 840, 196
    out = [svg_open(w, h), STYLE,
           f'<defs>{dot_grid()}</defs>',
           *tui_window(w, h, "bitbot --status",
                       ("asleep" if asleep else "awake",
                        VIOLET if asleep else EMERALD))]
    # scene
    sx, sy, sw, sh = 20, 50, 250, h - 70
    sky = "#0b0b1a" if asleep else TERMINAL
    out.append(f'<rect x="{sx}" y="{sy}" width="{sw}" height="{sh}" rx="10" '
               f'fill="{sky}" stroke="{BORDER}"/>'
               f'<rect x="{sx}" y="{sy}" width="{sw}" height="{sh}" rx="10" '
               f'fill="url(#dots)"/>')
    bx, by = sx + 60, sy + sh - BOT_H - 8
    if asleep:
        out.append(
            f'<circle cx="{sx + sw - 40}" cy="{sy + 30}" r="13" '
            f'fill="#e4e4e7"/><circle cx="{sx + sw - 34}" cy="{sy + 26}" '
            f'r="12" fill="{sky}"/>')
        for i, (stx, sty) in enumerate(((40, 22), (120, 40), (170, 18),
                                        (90, 60), (200, 70))):
            out.append(f'<circle class="pulse" style="animation-delay:'
                       f'{i * .4:.1f}s" cx="{sx + stx}" cy="{sy + sty}" '
                       f'r="1.6" fill="#e4e4e7"/>')
        out.append(bot(bx, by, mood, True))
        for i, (zx, zy, fs) in enumerate(((78, -8, 12), (92, -22, 15),
                                          (108, -38, 18))):
            out.append(f'<text class="pulse" style="animation-delay:{i * .5}s" '
                       f'x="{bx + zx}" y="{by + zy + 30}" font-family="{MONO}" '
                       f'font-size="{fs}" font-weight="700" fill="{VIOLET}">z'
                       f'</text>')
    else:
        out.append(bot(bx, by, mood, False))
        # laptop in front of BitBot
        lx, ly = bx + 54, by + 48
        out.append(
            f'<rect x="{lx}" y="{ly}" width="78" height="46" rx="4" '
            f'fill="{ELEVATED}" stroke="{BORDER_ACTIVE}"/>'
            f'<rect x="{lx - 8}" y="{ly + 46}" width="94" height="6" rx="2" '
            f'fill="{BORDER_ACTIVE}"/>')
        for i, (lw, c) in enumerate(((44, EMERALD), (58, CYAN), (36, VIOLET),
                                     (50, TEXT_2))):
            out.append(
                f'<rect class="pulse" style="animation-delay:{i * .35:.2f}s" '
                f'x="{lx + 8}" y="{ly + 8 + i * 9}" width="{lw}" height="4" '
                f'rx="2" fill="{c}" opacity=".8"/>')
        if mood == "shipping":
            out.append(f'<text x="{sx + 20}" y="{sy + 30}" font-family="{MONO}" '
                       f'font-size="11" fill="{AMBER}">⚡ shipping</text>')
    # readout
    tx = sx + sw + 28
    clock = now.strftime("%H:%M")
    rows = [
        ("mood", label, color),
        ("why", why, TEXT),
        ("week", f"{last7} contributions in 7 days · {current}-day streak",
         TEXT),
        ("clock", f"{clock} IST · " + ("Hk is offline, building tomorrow"
                                        if asleep else "Hk is building"),
         VIOLET if asleep else EMERALD_LIGHT),
    ]
    for i, (k, v, c) in enumerate(rows):
        y = sy + 26 + i * 28
        out.append(f'<text x="{tx}" y="{y}" font-family="{MONO}" '
                   f'font-size="12" xml:space="preserve"><tspan '
                   f'fill="{MUTED}">{k.ljust(7)}</tspan><tspan fill="{c}">'
                   f'{esc(v)}</tspan></text>')
    out.append(f'<text x="{w - 20}" y="{h - 16}" font-family="{MONO}" '
               f'font-size="9.5" fill="{MUTED}" text-anchor="end">updates '
               f'every hour</text>')
    out.append("</svg>")
    return "\n".join(out) + "\n"


# ---------------------------------------------------------- last shipped ---
def ago(iso, now):
    then = dt.datetime.fromisoformat(iso.replace("Z", "+00:00"))
    mins = int((now - then).total_seconds() // 60)
    if mins < 60:
        return f"{max(mins, 1)} min ago"
    if mins < 60 * 24:
        return f"{mins // 60} h ago"
    return f"{mins // (60 * 24)} d ago"


def build_shipped(info, now):
    w, h = 840, 132
    out = [svg_open(w, h), STYLE, *tui_window(w, h, "git log -1 — bitbot")]
    out.append(f'<text x="22" y="64" font-family="{MONO}" font-size="12.5" '
               f'xml:space="preserve"><tspan fill="{EMERALD}">$ </tspan>'
               f'<tspan fill="{TEXT}">git log -1 --oneline</tspan></text>')
    if info:
        repo, sha, message, when = info
        line = f"{sha} {message}"
        max_chars = int((w - 44) / (12.5 * .6))
        if len(line) > max_chars:
            line = line[:max_chars - 1] + "…"
        lw = mono_w(line, 12.5)
        steps = max(len(line), 1)
        out.append(
            f'<style>.cover{{transform:translateX({lw + 12:.0f}px);'
            f'animation:type 9s steps({steps}) infinite}}'
            f'@keyframes type{{0%{{transform:translateX(0)}}'
            f'35%,100%{{transform:translateX({lw + 12:.0f}px)}}}}'
            f'@media (prefers-reduced-motion:reduce){{.cover{{animation:none}}}}'
            f'</style>')
        out.append(f'<text x="22" y="88" font-family="{MONO}" '
                   f'font-size="12.5" xml:space="preserve"><tspan '
                   f'fill="{AMBER}">{esc(sha)}</tspan><tspan fill="{TEXT}">'
                   f'{esc(line[len(sha):])}</tspan></text>')
        out.append(f'<rect class="cover" x="20" y="74" width="{lw + 14:.0f}" '
                   f'height="20" fill="{TERMINAL}"/>')
        out.append(f'<text x="22" y="112" font-family="{MONO}" '
                   f'font-size="11" fill="{MUTED}">→ {esc(repo)} · '
                   f'{ago(when, now)}</text>')
    else:
        out.append(f'<text x="22" y="88" font-family="{MONO}" '
                   f'font-size="12.5" fill="{TEXT_2}">no public pushes in the '
                   f'last 90 days</text>')
    out.append("</svg>")
    return "\n".join(out) + "\n"


# --------------------------------------------------------- writing cards ---
def wrap(text, width, lines=2):
    out = textwrap.wrap(text, width) or [""]
    if len(out) > lines:
        out = out[:lines]
        out[-1] = out[-1][:width - 1].rstrip() + "…"
    return out


def build_feed_card(kind, color, title, meta, icon):
    w, h = 412, 124
    out = [svg_open(w, h),
           f'<rect x=".5" y=".5" width="{w - 1}" height="{h - 1}" rx="12" '
           f'fill="{SURFACE}" stroke="{BORDER}"/>',
           f'<rect x="16" y="16" width="92" height="92" rx="9" '
           f'fill="{TERMINAL}" stroke="{BORDER}"/>', icon(62, 62),
           f'<text x="124" y="34" font-family="{MONO}" font-size="9.5" '
           f'fill="{color}" letter-spacing=".08em">{esc(kind.upper())}</text>']
    y = 58
    for line in wrap(title, 36):
        out.append(f'<text x="124" y="{y}" font-size="14" font-weight="600" '
                   f'fill="{TEXT}">{esc(line)}</text>')
        y += 20
    out.append(f'<text x="124" y="{h - 18}" font-family="{MONO}" '
               f'font-size="10.5" fill="{MUTED}">{esc(meta)}</text>'
               f'<text x="{w - 16}" y="{h - 18}" font-family="{MONO}" '
               f'font-size="11" fill="{MUTED}" text-anchor="end">↗</text>')
    out.append("</svg>")
    return "\n".join(out) + "\n"


def icon_dev(cx, cy):
    return (f'<rect x="{cx - 28}" y="{cy - 20}" width="56" height="40" '
            f'rx="6" fill="{TEXT}"/><text x="{cx}" y="{cy + 7}" '
            f'font-family="{MONO}" font-size="17" font-weight="800" '
            f'fill="{TERMINAL}" text-anchor="middle">DEV</text>')


def icon_short(cx, cy):
    return (f'<rect x="{cx - 18}" y="{cy - 30}" width="36" height="60" '
            f'rx="7" fill="none" stroke="{AMBER}" stroke-width="2"/>'
            f'<path class="pulse" d="M{cx - 6} {cy - 10} l16 10 -16 10z" '
            f'fill="{AMBER}"/>')


def build_article(info):
    if info:
        title, date, minutes = info
        meta = " · ".join(x for x in (date, f"{minutes} min read"
                                      if minutes else "") if x)
    else:
        title, meta = "Read my articles on DEV", "dev.to/himanshu231204"
    return build_feed_card("latest on dev.to", CYAN, title, meta, icon_dev)


def build_short(info):
    if info:
        title, when = info
        meta = f"youtube · {when}" if when else "youtube"
    else:
        title, meta = "Watch my concept-explainer Shorts", "youtube"
    return build_feed_card("latest short", AMBER, title, meta, icon_short)


# ------------------------------------------------------------------ main ---
def safe(fn, *args):
    try:
        return fn(*args)
    except Exception as exc:  # one flaky source must not break the profile
        print(f"warning: {fn.__name__} failed: {exc}")
        return None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True)
    ap.add_argument("--sample", action="store_true")
    ap.add_argument("--hour", type=int, help="override the IST hour (preview)")
    args = ap.parse_args()
    now = dt.datetime.now(dt.timezone.utc)
    ist = now.astimezone(IST)
    if args.hour is not None:
        ist = ist.replace(hour=args.hour)
    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)

    if args.sample:
        weeks, _ = sample()
        shipped = (f"{USER}/bitbot", "a1b2c3d",
                   "feat: stream screen frames to Gemini Live",
                   (now - dt.timedelta(hours=3)).isoformat())
        article = ("How I evaluate RAG agents before they ship",
                   "Dec 20", 6)
        short = ("What is MCP? Explained in 45 seconds", "Dec 19")
    else:
        token = os.environ.get("GITHUB_TOKEN")
        weeks, _ = fetch_calendar(USER, token)
        shipped = safe(last_commit, token)
        article = safe(latest_article)
        short = safe(latest_short)
    days = [d for w in weeks for d in w]

    (out / "bitbot-now.svg").write_text(build_now(days, ist), "utf-8")
    (out / "last-shipped.svg").write_text(build_shipped(shipped, now), "utf-8")
    (out / "latest-article.svg").write_text(build_article(article), "utf-8")
    (out / "latest-short.svg").write_text(build_short(short), "utf-8")
    print("wrote live cards to", out)


if __name__ == "__main__":
    main()
