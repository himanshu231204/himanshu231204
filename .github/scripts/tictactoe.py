#!/usr/bin/env python3
"""Tic-tac-toe against BitBot, played through GitHub issues.

Each square on the profile links to a new issue titled "ttt|move|<0-8>".
tictactoe.yml runs this script on that issue: it plays the visitor's move,
lets BitBot answer, redraws the board into the output branch and prints
the comment to post back on the issue.

Visitors are X and always move first. BitBot is O: it plays the best move
most of the time and a random one now and then, so it can be beaten.

Usage:
    python3 tictactoe.py draw --state out/ttt.json --out out
    python3 tictactoe.py move --title "ttt|move|4" --player octocat \
        --state out/ttt.json --out out
"""

import argparse
import json
import random
import re
from pathlib import Path

from build_terminal_svgs import (
    AMBER, BORDER, BORDER_ACTIVE, CYAN, EMERALD, EMERALD_LIGHT, MONO, MUTED,
    STYLE, SURFACE, TERMINAL, TEXT, TEXT_2, VIOLET, esc, svg_open, tui_window,
)

LINES = [(0, 1, 2), (3, 4, 5), (6, 7, 8), (0, 3, 6), (1, 4, 7), (2, 5, 8),
         (0, 4, 8), (2, 4, 6)]
TITLE = re.compile(r"^ttt\|move\|([0-8])$")
LOGIN = re.compile(r"^[A-Za-z0-9](?:[A-Za-z0-9-]{0,38})$")
MISTAKE_RATE = 0.25
PROFILE = "https://github.com/himanshu231204"


def fresh(score=None, games=0):
    return {"board": [""] * 9, "status": "playing", "last": None,
            "score": score or {"humans": 0, "bitbot": 0, "draws": 0},
            "games": games, "players": []}


def load(path):
    try:
        state = json.loads(Path(path).read_text("utf-8"))
        if len(state.get("board", [])) == 9:
            return state
    except (OSError, ValueError):
        pass
    return fresh()


def winner(board):
    for a, b, c in LINES:
        if board[a] and board[a] == board[b] == board[c]:
            return board[a], (a, b, c)
    if all(board):
        return "draw", None
    return None, None


def minimax(board, me):
    """Best score for O (BitBot) and the square that gets it."""
    won, _ = winner(board)
    if won == "O":
        return 1, None
    if won == "X":
        return -1, None
    if won == "draw":
        return 0, None
    best = None
    for i in range(9):
        if board[i]:
            continue
        board[i] = me
        score, _ = minimax(board, "X" if me == "O" else "O")
        board[i] = ""
        if best is None or (me == "O" and score > best[0]) or \
                (me == "X" and score < best[0]):
            best = (score, i)
    return best


def bitbot_move(board, rng):
    free = [i for i in range(9) if not board[i]]
    if rng.random() < MISTAKE_RATE:
        return rng.choice(free)
    return minimax(list(board), "O")[1]


def play(state, cell, player, rng):
    """Apply a visitor's move; return the comment to post on the issue."""
    if state["status"] != "playing":
        state.update(fresh(state["score"], state["games"]))
    board = state["board"]
    if board[cell]:
        return (f"Square {cell + 1} is already taken, so I left the board as "
                f"it is. Pick an empty square on the profile: {PROFILE}")
    board[cell] = "X"
    bot = None
    won, line = winner(board)
    if not won:
        bot = bitbot_move(board, rng)
        board[bot] = "O"
        won, line = winner(board)
    state["last"] = {"player": player, "cell": cell, "bot": bot,
                     "line": list(line) if line else None}
    state["players"] = ([player] + [p for p in state["players"]
                                    if p != player])[:5]
    if won:
        state["games"] += 1
        state["status"] = {"X": "x_won", "O": "o_won", "draw": "draw"}[won]
        key = {"X": "humans", "O": "bitbot", "draw": "draws"}[won]
        state["score"][key] += 1
    status = state["status"]
    if status == "x_won":
        reply = (f"You beat BitBot! 🎉 Square {cell + 1} finished your line. "
                 f"BitBot wants a rematch: tap any square for a new game.")
    elif status == "o_won":
        reply = (f"BitBot took square {bot + 1} and won this one 🤖 Tap any "
                 f"square on the profile for a rematch.")
    elif status == "draw":
        reply = "It's a draw. Nobody blinked. Tap any square for a new game."
    else:
        reply = (f"You took square {cell + 1}, and BitBot answered with "
                 f"square {bot + 1}. Your move!")
    return f"{reply}\n\nThe board is on {PROFILE} (it can take a few " \
           f"minutes to refresh)."


# ------------------------------------------------------------------ draw ---
CELL = 96


def mark_x(cx, cy, color):
    d = 20
    return (f'<path d="M{cx - d} {cy - d} L{cx + d} {cy + d} M{cx + d} '
            f'{cy - d} L{cx - d} {cy + d}" stroke="{color}" stroke-width="9" '
            f'stroke-linecap="round"/>')


def mark_o(cx, cy):
    """BitBot's O: a round face with two eyes."""
    return (f'<circle cx="{cx}" cy="{cy}" r="23" fill="none" '
            f'stroke="{CYAN}" stroke-width="8"/>'
            f'<rect class="blink" x="{cx - 9}" y="{cy - 6}" width="5" '
            f'height="10" rx="2.5" fill="{CYAN}"/>'
            f'<rect class="blink" x="{cx + 4}" y="{cy - 6}" width="5" '
            f'height="10" rx="2.5" fill="{CYAN}"/>')


def draw_cell(state, i):
    last = state.get("last") or {}
    line = last.get("line") or []
    mark = state["board"][i]
    open_game = state["status"] != "playing"
    stroke, fill = BORDER, SURFACE
    if i in line:
        stroke, fill = (EMERALD if mark == "X" else CYAN), TERMINAL
    elif i in (last.get("cell"), last.get("bot")) and not open_game:
        stroke = AMBER
    out = [svg_open(CELL, CELL), STYLE,
           f'<rect x="2" y="2" width="{CELL - 4}" height="{CELL - 4}" rx="12" '
           f'fill="{fill}" stroke="{stroke}" stroke-width="2"/>']
    c = CELL / 2
    if mark == "X":
        out.append(mark_x(c, c, EMERALD))
    elif mark == "O":
        out.append(mark_o(c, c))
    else:
        out.append(f'<text class="pulse" x="{c}" y="{c + 6}" '
                   f'font-family="{MONO}" font-size="17" fill="{MUTED}" '
                   f'text-anchor="middle">+</text>')
    if open_game and mark:
        out.append(f'<rect x="2" y="2" width="{CELL - 4}" height="{CELL - 4}" '
                   f'rx="12" fill="{TERMINAL}" opacity="{0 if i in line else .45}"/>')
    out.append("</svg>")
    return "\n".join(out) + "\n"


def draw_status(state):
    w, h = 420, 196
    status = state["status"]
    badge = {"playing": ("your move", EMERALD),
             "x_won": ("human wins", EMERALD),
             "o_won": ("bitbot wins", CYAN),
             "draw": ("draw", AMBER)}[status]
    out = [svg_open(w, h), STYLE,
           *tui_window(w, h, "bitbot --play tictactoe", badge)]
    head = {
        "playing": "tap a square to play. you are X",
        "x_won": "a human beat BitBot!",
        "o_won": "BitBot won this round",
        "draw": "draw. nobody blinked",
    }[status]
    out.append(f'<text x="20" y="70" font-family="{MONO}" font-size="13" '
               f'fill="{TEXT}">{esc(head)}</text>')
    last = state.get("last")
    if last:
        bot = last.get("bot")
        said = f"@{last['player']} took {last['cell'] + 1}"
        if bot is not None:
            said += f" · BitBot took {bot + 1}"
    else:
        said = "no moves yet. be the first"
    out.append(f'<text x="20" y="94" font-family="{MONO}" font-size="11.5" '
               f'fill="{TEXT_2}">{esc(said)}</text>')
    if status != "playing":
        out.append(f'<text x="20" y="114" font-family="{MONO}" '
                   f'font-size="11.5" fill="{AMBER}">tap any square for a '
                   f'rematch</text>')
    s = state["score"]
    cols = [("humans", s["humans"], EMERALD), ("bitbot", s["bitbot"], CYAN),
            ("draws", s["draws"], AMBER)]
    for k, (label, n, color) in enumerate(cols):
        x = 20 + k * 130
        out.append(f'<text x="{x}" y="150" font-family="{MONO}" '
                   f'font-size="22" font-weight="700" fill="{color}">{n}'
                   f'</text><text x="{x}" y="170" font-family="{MONO}" '
                   f'font-size="10" fill="{MUTED}">{label}</text>')
    out.append(f'<line x1="20" y1="128" x2="{w - 20}" y2="128" '
               f'stroke="{BORDER}"/>')
    out.append("</svg>")
    return "\n".join(out) + "\n"


def draw(state, out):
    out = Path(out)
    out.mkdir(parents=True, exist_ok=True)
    for i in range(9):
        (out / f"ttt-{i}.svg").write_text(draw_cell(state, i), "utf-8")
    (out / "ttt-status.svg").write_text(draw_status(state), "utf-8")


# ------------------------------------------------------------------ main ---
def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("action", choices=["draw", "move"])
    ap.add_argument("--state", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--title", default="")
    ap.add_argument("--player", default="")
    ap.add_argument("--comment-file", default="")
    ap.add_argument("--seed", type=int)
    args = ap.parse_args()

    state = load(args.state)
    if args.action == "move":
        m = TITLE.match(args.title.strip())
        if not m or not LOGIN.match(args.player):
            raise SystemExit("not a tic-tac-toe move")
        rng = random.Random(args.seed)
        comment = play(state, int(m.group(1)), args.player, rng)
        Path(args.state).parent.mkdir(parents=True, exist_ok=True)
        Path(args.state).write_text(json.dumps(state, indent=1), "utf-8")
        if args.comment_file:
            Path(args.comment_file).write_text(comment, "utf-8")
        print(comment)
    draw(state, args.out)


if __name__ == "__main__":
    main()
