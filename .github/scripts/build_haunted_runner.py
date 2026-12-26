#!/usr/bin/env python3
"""
Generate assets/haunted-runner.svg — A 100% original GRAFT Haunted Mario-style
Platformer powered by REAL GitHub contribution data for any user (default: mumar0223).

Features:
  - Exact per-week parabolic jump physics (never clips through commit blocks!)
  - Synchronized coin collection (+1 golden sparkle pop) & `?`-block bonks (bonus coin!)
  - Horizontally patrolling GRAFT haunted ghosts (boo, wink, calm moods)
  - Real shoulder-pivoted flapping bat wings across the crimson blood moon
  - Flagpole raises ONLY when the hero stands directly beneath it, with flash,
    expanding shockwave ring & 28 GRAFT-themed pixel confetti squares!
"""

from __future__ import annotations

import json
import math
import os
import random
import re
import sys
import urllib.request
from datetime import datetime, timedelta
from pathlib import Path

# ---------------------------------------------------------------------------
# GRAFT AI Design Tokens
# ---------------------------------------------------------------------------
OBSIDIAN = "#09060C"
SURFACE = "#130D16"
SUBTLE = "#261829"
CRIMSON = "#FF2A5F"
CRIMSON_HOVER = "#E11D48"
CRIMSON_GLOW = "#F43F5E"
DEEP_AURA = "#881337"
BRICK_LOW = "#4C0519"
ROSE_SOFT = "#FDA4AF"
ICE_BLUE = "#38BDF8"
VIOLET = "#A855F7"
AMBER = "#F59E0B"
AMBER_LIGHT = "#FCD34D"
WHITE = "#F8FAFC"
LAVENDER = "#F3E8FF"
MUTED = "#94A3B8"
SILVER = "#CBD5E1"
MONO = "ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace"


# ---------------------------------------------------------------------------
# Live Contribution Data Fetchers
# ---------------------------------------------------------------------------
def fetch_via_graphql(username: str, token: str) -> list[tuple[str, int]]:
    query = """
    query($login: String!) {
      user(login: $login) {
        contributionsCollection {
          contributionCalendar {
            weeks {
              contributionDays {
                date
                contributionCount
              }
            }
          }
        }
      }
    }
    """
    payload = json.dumps({"query": query, "variables": {"login": username}}).encode("utf-8")
    req = urllib.request.Request(
        "https://api.github.com/graphql",
        data=payload,
        headers={
            "Authorization": f"Bearer {token}",
            "Content-Type": "application/json",
            "User-Agent": "graft-haunted-runner",
        },
    )
    with urllib.request.urlopen(req, timeout=20) as resp:
        data = json.loads(resp.read().decode("utf-8"))
    weeks = data["data"]["user"]["contributionsCollection"]["contributionCalendar"]["weeks"]
    days: list[tuple[str, int]] = []
    for w in weeks:
        for d in w["contributionDays"]:
            days.append((d["date"], int(d["contributionCount"])))
    return days


def fetch_via_html(username: str) -> list[tuple[str, int]]:
    url = f"https://github.com/users/{username}/contributions"
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 graft-haunted-runner"})
    with urllib.request.urlopen(req, timeout=20) as resp:
        html = resp.read().decode("utf-8", errors="ignore")

    cell_re = re.compile(r'<td[^>]*data-date="(\d{4}-\d{2}-\d{2})"[^>]*id="([^"]+)"[^>]*data-level="(\d)"', re.S)
    tip_re = re.compile(r'<tool-tip[^>]*for="([^"]+)"[^>]*>(.*?)</tool-tip>', re.S)

    tips: dict[str, int] = {}
    for tid, body in tip_re.findall(html):
        if "No contribution" in body:
            tips[tid] = 0
        else:
            m = re.search(r"(\d+)\s+contribution", body)
            tips[tid] = int(m.group(1)) if m else 0

    days: list[tuple[str, int]] = []
    for date_s, cid, level_s in cell_re.findall(html):
        cnt = tips.get(cid, int(level_s))
        days.append((date_s, cnt))

    if not days:
        for m in re.finditer(r'data-date="(\d{4}-\d{2}-\d{2})".*?data-level="(\d)"', html, re.S):
            days.append((m.group(1), int(m.group(2)) * 2))

    days.sort(key=lambda x: x[0])
    return days


def get_contributions(username: str) -> tuple[list[tuple[str, int]], str]:
    token = os.environ.get("GITHUB_TOKEN") or os.environ.get("GH_TOKEN")
    if token:
        try:
            d = fetch_via_graphql(username, token)
            if d:
                return d, "graphql"
        except Exception as exc:
            print(f"[warn] GraphQL fetch failed: {exc}", file=sys.stderr)

    try:
        d = fetch_via_html(username)
        if d:
            return d, "html"
    except Exception as exc:
        print(f"[warn] HTML fetch failed: {exc}", file=sys.stderr)

    rng = random.Random(223)
    base = datetime.utcnow().date() - timedelta(days=363)
    fallback = []
    for i in range(364):
        dt = (base + timedelta(days=i)).isoformat()
        cnt = 0 if rng.random() < 0.35 else rng.randint(1, 14)
        fallback.append((dt, cnt))
    return fallback, "fallback"


# ---------------------------------------------------------------------------
# Sprite Helpers (faithfully modeled on GRAFT's haunted-sprites.tsx!)
# ---------------------------------------------------------------------------
def ghost_svg(mood: str = "calm", scale: float = 0.62, hero_cap: bool = False) -> str:
    """Kiroween-inspired GRAFT ghost sprite anchored at bottom-center (0, 0)."""
    if mood == "boo":
        face = (
            f'<path d="M17 24 L28 30 M47 24 L36 30" stroke="{OBSIDIAN}" stroke-width="3.4" stroke-linecap="round"/>'
            f'<ellipse cx="23" cy="33" rx="4" ry="4.6" fill="{OBSIDIAN}"/>'
            f'<ellipse cx="41" cy="33" rx="4" ry="4.6" fill="{OBSIDIAN}"/>'
            f'<circle cx="24.2" cy="32" r="1.3" fill="{CRIMSON}"/>'
            f'<circle cx="42.2" cy="32" r="1.3" fill="{CRIMSON}"/>'
            f'<path d="M20 43 Q32 58 44 43 L40 46 L36 43.5 L32 46.5 L28 43.5 L24 46 L20 43 Z" fill="{OBSIDIAN}"/>'
        )
    elif mood == "wink":
        face = (
            f'<path d="M18 30 Q23 26 28 30" stroke="{OBSIDIAN}" stroke-width="2.8" fill="none" stroke-linecap="round"/>'
            f'<ellipse cx="41" cy="29" rx="4" ry="5.4" fill="{OBSIDIAN}"/>'
            f'<path d="M24 40 Q32 48 40 40" stroke="{OBSIDIAN}" stroke-width="2.6" fill="none" stroke-linecap="round"/>'
            f'<path d="M31 44.5 Q33.5 50 36 44.5 Z" fill="{CRIMSON}"/>'
        )
    elif mood == "hero":
        face = (
            f'<ellipse cx="24" cy="31" rx="3.8" ry="4.8" fill="{OBSIDIAN}"/>'
            f'<ellipse cx="42" cy="31" rx="3.8" ry="4.8" fill="{OBSIDIAN}"/>'
            f'<circle cx="25.2" cy="29.5" r="1.3" fill="{WHITE}"/>'
            f'<circle cx="43.2" cy="29.5" r="1.3" fill="{WHITE}"/>'
            f'<path d="M25 42 Q33 48 41 42" stroke="{OBSIDIAN}" stroke-width="2.6" fill="none" stroke-linecap="round"/>'
            f'<ellipse cx="17" cy="39" rx="3.4" ry="2.0" fill="{CRIMSON}" opacity="0.48"/>'
            f'<ellipse cx="47" cy="39" rx="3.4" ry="2.0" fill="{CRIMSON}" opacity="0.48"/>'
        )
    else:
        face = (
            f'<ellipse cx="23" cy="29" rx="4" ry="5" fill="{OBSIDIAN}"/>'
            f'<ellipse cx="41" cy="29" rx="4" ry="5" fill="{OBSIDIAN}"/>'
            f'<circle cx="24.2" cy="27.6" r="1.3" fill="{WHITE}"/>'
            f'<circle cx="42.2" cy="27.6" r="1.3" fill="{WHITE}"/>'
            f'<ellipse cx="32" cy="43" rx="2.8" ry="3.2" fill="{OBSIDIAN}"/>'
        )

    cap = ""
    if hero_cap:
        cap = (
            f'<path d="M8 20 C12 2, 50 1, 56 18 Z" fill="{CRIMSON}" stroke="{OBSIDIAN}" stroke-width="2"/>'
            f'<path d="M12 16 L60 17 C63 17, 63 23, 56 23 L12 22 Z" fill="{CRIMSON_HOVER}" stroke="{OBSIDIAN}" stroke-width="1.6"/>'
            f'<circle cx="34" cy="12" r="6.2" fill="{WHITE}"/>'
            f'<text x="34" y="15.4" text-anchor="middle" font-family="{MONO}" font-size="9.5" font-weight="900" fill="{CRIMSON}">U</text>'
        )

    # Bottom hem sits exactly at y = 0 so hero lands squarely on top of every brick!
    return (
        f'<g transform="translate(-{32*scale:.1f} -{62*scale:.1f}) scale({scale:.3f})">'
        f'<ellipse cx="32" cy="36" rx="32" ry="34" fill="url(#hr-ghost-halo)"/>'
        f'<path d="M32 4 C16.5 4 6 15.5 6 31 V64 l6.5-5 6.5 5 6.5-5 6.5 5 6.5-5 6.5 5 6.5-5 6.5 5 V31 C58 15.5 47.5 4 32 4Z" '
        f'fill="url(#hr-ghost-body)" stroke="{CRIMSON}" stroke-opacity="0.34" stroke-width="1.5"/>'
        f'{face}{cap}'
        f'</g>'
    )


def bat_svg(y_pos: float, dur: float, beg: float, scale: float = 0.72, flap_dur: float = 0.28) -> str:
    """Flapping pixel-gothic bat with shoulder-pivoted scaleY left & right wings!"""
    return (
        f'<g>'
        f'<animateTransform attributeName="transform" type="translate" '
        f'values="-80 {y_pos:.1f};1280 {y_pos - 18:.1f}" dur="{dur:.1f}s" begin="-{beg:.1f}s" repeatCount="indefinite"/>'
        f'<g transform="scale({scale:.2f})">'
        f'<g>'
        f'<animateTransform attributeName="transform" type="translate" values="0 -7;0 7;0 -7" dur="{flap_dur*3.2:.2f}s" repeatCount="indefinite"/>'
        # Left wing pivoting at shoulder (x=-4, y=0)
        f'<g>'
        f'<animateTransform attributeName="transform" type="scale" values="1 1.05;1 -0.55;1 1.05" dur="{flap_dur:.2f}s" repeatCount="indefinite"/>'
        f'<path d="M-3 0 Q-14 -16 -28 -6 Q-21 1 -16 9 Q-11 2 -6 7 L-3 3 Z" fill="#1F1329" stroke="{CRIMSON}" stroke-width="1.3"/>'
        f'</g>'
        # Right wing pivoting at shoulder (x=+4, y=0)
        f'<g>'
        f'<animateTransform attributeName="transform" type="scale" values="1 1.05;1 -0.55;1 1.05" dur="{flap_dur:.2f}s" repeatCount="indefinite"/>'
        f'<path d="M3 0 Q14 -16 28 -6 Q21 1 16 9 Q11 2 6 7 L3 3 Z" fill="#1F1329" stroke="{CRIMSON}" stroke-width="1.3"/>'
        f'</g>'
        # Body + pointed ears + glowing crimson eyes
        f'<path d="M-4.5 2 L-4 -6 L-2 -9 L0 -5.5 L2 -9 L4 -6 L4.5 2 Q0 9 -4.5 2 Z" fill="{SUBTLE}" stroke="{CRIMSON}" stroke-width="1.1"/>'
        f'<circle cx="-2" cy="-1.5" r="1.2" fill="{CRIMSON}"/>'
        f'<circle cx="2" cy="-1.5" r="1.2" fill="{CRIMSON}"/>'
        f'</g></g></g>'
    )


def clamp_kt(val: float) -> float:
    return max(0.0, min(1.0, val))


def strict_keyframes(points: list[tuple[float, str]]) -> tuple[str, str]:
    """Ensure strictly increasing keyTimes starting at 0.0 and ending at 1.0."""
    pts = sorted(points, key=lambda p: p[0])
    cleaned: list[tuple[float, str]] = []
    for t, v in pts:
        t = clamp_kt(t)
        if not cleaned:
            cleaned.append((t, v))
        elif t > cleaned[-1][0] + 0.0008:
            cleaned.append((t, v))
        else:
            cleaned[-1] = (cleaned[-1][0], v)
    if cleaned[0][0] > 0.0:
        cleaned.insert(0, (0.0, cleaned[0][1]))
    if cleaned[-1][0] < 1.0:
        cleaned.append((1.0, cleaned[-1][1]))
    return ";".join(f"{t:.4f}" for t, _ in cleaned), ";".join(v for _, v in cleaned)


# ---------------------------------------------------------------------------
# Main SVG Builder
# ---------------------------------------------------------------------------
def build_svg(username: str, days: list[tuple[str, int]], source: str) -> str:
    W, H = 1200, 384
    DUR = 20.0

    # Live stats across full fetched range
    total_commits = sum(c for _, c in days)
    active_days = sum(1 for _, c in days if c > 0)
    best_streak = 0
    cur = 0
    for _, c in days:
        if c > 0:
            cur += 1
            best_streak = max(best_streak, cur)
        else:
            cur = 0

    trimmed = days[-364:]
    while len(trimmed) < 364:
        trimmed.insert(0, ("", 0))
    weeks: list[int] = [sum(c for _, c in trimmed[w * 7 : (w + 1) * 7]) for w in range(52)]
    peak_week = max(weeks) if weeks else 0
    max_w = max(peak_week, 1)

    ground_y = 330.0
    col_x0 = 48.0
    col_area_w = 1040.0
    col_step = col_area_w / 52.0  # 20.0px
    col_w = col_step - 2.2
    brick_h = 16.0

    cols_levels: list[int] = []
    for wc in weeks:
        if wc == 0:
            lvl = 1
        else:
            lvl = max(2, min(8, 2 + int(round(math.sqrt(wc / max_w) * 6))))
        cols_levels.append(lvl)

    def brick_fill(lvl: int, row: int) -> str:
        if lvl >= 7:
            return CRIMSON if row == 0 else CRIMSON_HOVER
        if lvl >= 5:
            return CRIMSON_HOVER if row == 0 else DEEP_AURA
        if lvl >= 3:
            return DEEP_AURA if row == 0 else BRICK_LOW
        if lvl == 2:
            return "#3B0A22" if row == 0 else "#1E1226"
        return "#1A1120"

    # Exact top surface center (x, y) for every single week 0..51
    surface_pts: list[tuple[float, float]] = []
    for wi, lvl in enumerate(cols_levels):
        cx = col_x0 + wi * col_step
        top_y = ground_y - lvl * brick_h
        surface_pts.append((cx + col_w / 2.0, top_y))

    # Choose well-spaced peak weeks for `?`-blocks (5) & collectible coins (8)
    ranked = sorted(
        [(wi, weeks[wi]) for wi in range(2, 49) if weeks[wi] > 0],
        key=lambda x: x[1],
        reverse=True,
    )
    q_weeks: list[int] = []
    for wi, _ in ranked:
        if all(abs(wi - qw) >= 4 for qw in q_weeks):
            q_weeks.append(wi)
        if len(q_weeks) == 5:
            break
    q_set = set(q_weeks)

    coin_weeks: list[int] = []
    for wi, _ in ranked:
        if wi not in q_set and all(abs(wi - cw) >= 2 for cw in coin_weeks):
            coin_weeks.append(wi)
        if len(coin_weeks) == 8:
            break
    coin_set = set(coin_weeks)

    # Also sprinkle 2 easy early-game coins on low ground so action starts early!
    for easy_w in (4, 9):
        if easy_w not in q_set and easy_w not in coin_set:
            coin_set.add(easy_w)

    # ------------------------------------------------------------------
    # EXACT PER-WEEK PARABOLIC JUMP PHYSICS (zero clipping!)
    # ------------------------------------------------------------------
    flag_x = col_x0 + col_area_w + 26.0
    t_start = 0.015
    t_last_week = 0.855
    t_flag = 0.885  # exact moment hero stands directly beneath flagpole!

    week_time: list[float] = [
        t_start + (wi / 51.0) * (t_last_week - t_start) for wi in range(52)
    ]

    hero_pts: list[tuple[float, str]] = []
    hero_pts.append((0.0, f"{col_x0 - 28:.1f} {surface_pts[0][1]:.1f}"))

    for wi in range(52):
        x, y = surface_pts[wi]
        tw = week_time[wi]

        # If this week has a `?`-block or coin, do a clean head-bonk / coin-grab jump!
        if wi in q_set or wi in coin_set:
            dt_prev = (week_time[wi] - week_time[wi - 1]) if wi > 0 else 0.016
            jump_h = 28.0 if wi in q_set else 20.0
            # Land briefly -> apex RIGHT AT week_time[wi] -> settle
            if wi > 0:
                hero_pts.append((tw - dt_prev * 0.32, f"{x - col_step*0.24:.1f} {y - jump_h*0.72:.1f}"))
            hero_pts.append((tw, f"{x:.1f} {y - jump_h:.1f}"))
        else:
            hero_pts.append((tw, f"{x:.1f} {y:.1f}"))

        # Transition arc to NEXT week so hero NEVER clips through tall walls!
        if wi < 51:
            nx, ny = surface_pts[wi + 1]
            dt = week_time[wi + 1] - tw
            if ny < y - 2.0:
                # Climbing UP: launch steeply right off current block, clear next wall top cleanly!
                hero_pts.append((tw + dt * 0.28, f"{x + col_step * 0.22:.1f} {ny - 18:.1f}"))
                hero_pts.append((tw + dt * 0.65, f"{x + col_step * 0.62:.1f} {ny - 22:.1f}"))
            elif ny > y + 2.0:
                # Dropping DOWN: hop cleanly off lip above current block, arc down onto next!
                hero_pts.append((tw + dt * 0.42, f"{x + col_step * 0.45:.1f} {y - 12:.1f}"))

    # Final hop straight down to flagpole base!
    hero_pts.append((0.868, f"{(surface_pts[51][0] + flag_x - 6)/2:.1f} {min(surface_pts[51][1], ground_y - 16) - 24:.1f}"))
    hero_pts.append((t_flag, f"{flag_x - 6:.1f} {ground_y - 16:.1f}"))
    # Celebration hop right beneath the raised flag!
    hero_pts.append((0.915, f"{flag_x - 6:.1f} {ground_y - 44:.1f}"))
    hero_pts.append((0.940, f"{flag_x - 6:.1f} {ground_y - 16:.1f}"))
    hero_pts.append((0.960, f"{flag_x - 6:.1f} {ground_y - 36:.1f}"))
    hero_pts.append((0.985, f"{flag_x - 6:.1f} {ground_y - 16:.1f}"))
    hero_pts.append((1.000, f"{flag_x - 6:.1f} {ground_y - 16:.1f}"))

    h_kt, h_pos = strict_keyframes(hero_pts)

    # ------------------------------------------------------------------
    # Build Terrain, Collectible Coins & Interactive `?`-Blocks!
    # ------------------------------------------------------------------
    terrain_svg = []
    qblocks_svg = []
    coins_svg = []

    for wi, lvl in enumerate(cols_levels):
        cx = col_x0 + wi * col_step
        top_y = ground_y - lvl * brick_h
        mid_x = cx + col_w / 2.0
        t_hit = week_time[wi]

        for r in range(lvl):
            by = top_y + r * brick_h
            col = brick_fill(lvl, r)
            stroke = "#FF2A5F" if (r == 0 and lvl >= 6) else SUBTLE
            sw = 0.9 if (r == 0 and lvl >= 6) else 0.7
            terrain_svg.append(
                f'<rect x="{cx:.1f}" y="{by:.1f}" width="{col_w:.1f}" height="{brick_h - 1.2:.1f}" '
                f'rx="2" fill="{col}" stroke="{stroke}" stroke-width="{sw}"/>'
            )
            if r == 0 and lvl >= 3:
                top_glow = ROSE_SOFT if lvl >= 7 else (CRIMSON_GLOW if lvl >= 5 else CRIMSON)
                terrain_svg.append(
                    f'<line x1="{cx+2:.1f}" y1="{by+1.5:.1f}" x2="{cx+col_w-2:.1f}" y2="{by+1.5:.1f}" '
                    f'stroke="{top_glow}" stroke-width="1.3" opacity="0.82"/>'
                )

        if wi in q_set:
            # Placed right above jump cap height so hero visibly BONKS it!
            qy = max(84.0, top_y - 78.0)
            bkt, bpos = strict_keyframes([
                (0.0, "0 0"),
                (t_hit - 0.005, "0 0"),
                (t_hit + 0.008, "0 -11"),
                (t_hit + 0.024, "0 0"),
                (1.0, "0 0"),
            ])
            act_kt, act_op = strict_keyframes([
                (0.0, "1"),
                (t_hit, "1"),
                (t_hit + 0.008, "0"),
                (0.988, "0"),
                (0.998, "1"),
                (1.0, "1"),
            ])
            spent_kt, spent_op = strict_keyframes([
                (0.0, "0"),
                (t_hit, "0"),
                (t_hit + 0.008, "1"),
                (0.988, "1"),
                (0.998, "0"),
                (1.0, "0"),
            ])
            # Bonus pop-up coin launched from top of `?`-block!
            pc_kt, pc_pos = strict_keyframes([
                (0.0, "0 0"),
                (t_hit, "0 0"),
                (t_hit + 0.024, "0 -34"),
                (t_hit + 0.055, "0 -20"),
                (1.0, "0 -20"),
            ])
            pc_op_kt, pc_op = strict_keyframes([
                (0.0, "0"),
                (t_hit, "0"),
                (t_hit + 0.004, "1"),
                (t_hit + 0.042, "1"),
                (t_hit + 0.060, "0"),
                (1.0, "0"),
            ])
            # Golden `+1` sparkle burst
            qblocks_svg.append(
                f'<g>'
                f'<animateTransform attributeName="transform" type="translate" values="{bpos}" keyTimes="{bkt}" dur="{DUR}s" repeatCount="indefinite"/>'
                # Active amber `?`-block
                f'<g opacity="1">'
                f'<animate attributeName="opacity" values="{act_op}" keyTimes="{act_kt}" dur="{DUR}s" repeatCount="indefinite" calcMode="discrete"/>'
                f'<rect x="{mid_x-9.5:.1f}" y="{qy:.1f}" width="19" height="19" rx="3" fill="{AMBER}" stroke="{AMBER_LIGHT}" stroke-width="1.3"/>'
                f'<text x="{mid_x:.1f}" y="{qy+13.8:.1f}" text-anchor="middle" font-family="{MONO}" font-size="12.5" font-weight="900" fill="{OBSIDIAN}">?</text>'
                f'</g>'
                # Spent empty block after bonk
                f'<g opacity="0">'
                f'<animate attributeName="opacity" values="{spent_op}" keyTimes="{spent_kt}" dur="{DUR}s" repeatCount="indefinite" calcMode="discrete"/>'
                f'<rect x="{mid_x-9.5:.1f}" y="{qy:.1f}" width="19" height="19" rx="3" fill="{SURFACE}" stroke="{MUTED}" stroke-width="1.2"/>'
                f'<rect x="{mid_x-3:.1f}" y="{qy+7.5:.1f}" width="6" height="4" rx="1" fill="{SUBTLE}"/>'
                f'</g>'
                f'</g>'
                # Popped bonus coin + +1
                f'<g opacity="0">'
                f'<animate attributeName="opacity" values="{pc_op}" keyTimes="{pc_op_kt}" dur="{DUR}s" repeatCount="indefinite"/>'
                f'<g>'
                f'<animateTransform attributeName="transform" type="translate" values="{pc_pos}" keyTimes="{pc_kt}" dur="{DUR}s" repeatCount="indefinite"/>'
                f'<ellipse cx="{mid_x:.1f}" cy="{qy-4:.1f}" rx="5.5" ry="7.5" fill="{AMBER_LIGHT}" stroke="{AMBER}" stroke-width="1.2" filter="url(#hr-glow)"/>'
                f'<text x="{mid_x:.1f}" y="{qy-17:.1f}" text-anchor="middle" font-family="{MONO}" font-size="9.5" font-weight="800" fill="{AMBER_LIGHT}">+1</text>'
                f'</g></g>'
            )

        elif wi in coin_set:
            cy_coin = max(92.0, top_y - 34.0)
            c_op_kt, c_op = strict_keyframes([
                (0.0, "1"),
                (t_hit - 0.002, "1"),
                (t_hit + 0.003, "0"),
                (0.988, "0"),
                (0.998, "1"),
                (1.0, "1"),
            ])
            pop_op_kt, pop_op = strict_keyframes([
                (0.0, "0"),
                (t_hit - 0.001, "0"),
                (t_hit + 0.003, "1"),
                (t_hit + 0.036, "0"),
                (1.0, "0"),
            ])
            pop_p_kt, pop_pos = strict_keyframes([
                (0.0, "0 0"),
                (t_hit, "0 0"),
                (t_hit + 0.036, "0 -22"),
                (1.0, "0 -22"),
            ])
            coins_svg.append(
                f'<g>'
                f'<g opacity="1">'
                f'<animate attributeName="opacity" values="{c_op}" keyTimes="{c_op_kt}" dur="{DUR}s" repeatCount="indefinite" calcMode="discrete"/>'
                f'<g>'
                f'<animateTransform attributeName="transform" type="translate" values="0 0;0 -5;0 0" dur="1.5s" begin="{wi*0.14:.2f}s" repeatCount="indefinite"/>'
                f'<ellipse cx="{mid_x:.1f}" cy="{cy_coin:.1f}" rx="5.2" ry="7.2" fill="{AMBER_LIGHT}" stroke="{AMBER}" stroke-width="1.2"/>'
                f'<line x1="{mid_x:.1f}" y1="{cy_coin-3.5:.1f}" x2="{mid_x:.1f}" y2="{cy_coin+3.5:.1f}" stroke="{AMBER}" stroke-width="1.2"/>'
                f'</g></g>'
                # Sparkle +1 pop when hero grabs the coin!
                f'<g opacity="0">'
                f'<animate attributeName="opacity" values="{pop_op}" keyTimes="{pop_op_kt}" dur="{DUR}s" repeatCount="indefinite"/>'
                f'<g>'
                f'<animateTransform attributeName="transform" type="translate" values="{pop_pos}" keyTimes="{pop_p_kt}" dur="{DUR}s" repeatCount="indefinite"/>'
                f'<text x="{mid_x:.1f}" y="{cy_coin-6:.1f}" text-anchor="middle" font-family="{MONO}" font-size="10" font-weight="800" fill="{AMBER_LIGHT}">+1</text>'
                f'<circle cx="{mid_x-10:.1f}" cy="{cy_coin:.1f}" r="2.2" fill="{WHITE}"/>'
                f'<circle cx="{mid_x+10:.1f}" cy="{cy_coin-2:.1f}" r="2.2" fill="{CRIMSON}"/>'
                f'<circle cx="{mid_x:.1f}" cy="{cy_coin+8:.1f}" r="2" fill="{AMBER_LIGHT}"/>'
                f'</g></g>'
                f'</g>'
            )

    # ------------------------------------------------------------------
    # Patrol GRAFT Haunted Ghosts (horizontal patrol + bobbing + flip!)
    # ------------------------------------------------------------------
    ghosts_patrol = [
        # (x1, x2, y, mood, scale, dur, begin_offset)
        (160, 355, 168, "boo", 0.58, 7.2, 0.0),
        (465, 675, 128, "wink", 0.62, 8.8, 2.2),
        (760, 935, 152, "calm", 0.56, 6.6, 1.4),
    ]
    ghost_nodes = []
    for x1, x2, gy, mood, sc, gd, gb in ghosts_patrol:
        ghost_nodes.append(
            f'<g>'
            f'<animateTransform attributeName="transform" type="translate" '
            f'values="{x1} {gy};{x2} {gy};{x1} {gy}" dur="{gd:.1f}s" begin="-{gb:.1f}s" repeatCount="indefinite"/>'
            f'<g>'
            f'<animateTransform attributeName="transform" type="translate" values="0 -10;0 10;0 -10" dur="{gd*0.42:.2f}s" repeatCount="indefinite"/>'
            f'<g>'
            f'<animateTransform attributeName="transform" type="scale" values="1 1;-1 1;1 1" keyTimes="0;0.5;1" dur="{gd:.1f}s" begin="-{gb:.1f}s" repeatCount="indefinite" calcMode="discrete"/>'
            f'{ghost_svg(mood=mood, scale=sc)}'
            f'</g></g></g>'
        )

    # ------------------------------------------------------------------
    # Flagpole (RAISES ONLY AT t_flag!) + FLASH + SHOCKWAVE + CONFETTI!
    # ------------------------------------------------------------------
    castle_x = flag_x + 12.0
    flag_y_bottom = 160.0  # translate Y offset when lowered (ground_y - 160 = 170 down near base!)
    f_kt, f_pos = strict_keyframes([
        (0.0, f"0 {flag_y_bottom:.0f}"),
        (t_flag, f"0 {flag_y_bottom:.0f}"),
        (t_flag + 0.042, "0 0"),
        (0.988, "0 0"),
        (1.0, f"0 {flag_y_bottom:.0f}"),
    ])

    # Flash & expanding ring when hero hits the flag!
    fl_kt, fl_op = strict_keyframes([
        (0.0, "0"),
        (t_flag + 0.020, "0"),
        (t_flag + 0.032, "0.95"),
        (t_flag + 0.068, "0"),
        (1.0, "0"),
    ])
    rg_kt, rg_r = strict_keyframes([
        (0.0, "4"),
        (t_flag + 0.025, "4"),
        (t_flag + 0.088, "88"),
        (1.0, "88"),
    ])

    # 28 themed pixel confetti squares bursting from the raised flag & keep!
    rng_c = random.Random(555)
    conf_colors = [CRIMSON, CRIMSON_GLOW, ROSE_SOFT, AMBER_LIGHT, AMBER, ICE_BLUE, VIOLET, WHITE]
    confetti_svg = []
    for ci in range(28):
        ang = rng_c.uniform(-math.pi * 0.96, -math.pi * 0.08)
        speed = rng_c.uniform(46, 138)
        dx = math.cos(ang) * speed
        dy_peak = math.sin(ang) * speed * 0.9
        dy_fall = dy_peak + rng_c.uniform(95, 165)
        sz = rng_c.choice([4.0, 5.0, 6.0, 6.8])
        col = conf_colors[ci % len(conf_colors)]
        t0 = t_flag + 0.024 + rng_c.uniform(0.0, 0.014)
        t_pk = min(0.960, t0 + 0.032)
        t_end = min(0.994, t0 + 0.072)
        cp_kt, cp_pos = strict_keyframes([
            (0.0, "0 0"),
            (t0, "0 0"),
            (t_pk, f"{dx*0.65:.1f} {dy_peak:.1f}"),
            (t_end, f"{dx:.1f} {dy_fall:.1f}"),
            (1.0, f"{dx:.1f} {dy_fall:.1f}"),
        ])
        co_kt, co_op = strict_keyframes([
            (0.0, "0"),
            (t0 - 0.002, "0"),
            (t0 + 0.004, "1"),
            (t_end - 0.016, "0.95"),
            (t_end, "0"),
            (1.0, "0"),
        ])
        rot_deg = rng_c.choice([-240, -180, 180, 270, 320])
        confetti_svg.append(
            f'<g transform="translate({flag_x:.1f} 152)">'
            f'<g opacity="0">'
            f'<animate attributeName="opacity" values="{co_op}" keyTimes="{co_kt}" dur="{DUR}s" repeatCount="indefinite"/>'
            f'<g>'
            f'<animateTransform attributeName="transform" type="translate" values="{cp_pos}" keyTimes="{cp_kt}" dur="{DUR}s" repeatCount="indefinite"/>'
            f'<rect x="{-sz/2:.1f}" y="{-sz/2:.1f}" width="{sz:.1f}" height="{sz*0.7:.1f}" rx="1" fill="{col}">'
            f'<animateTransform attributeName="transform" type="rotate" values="0;{rot_deg}" dur="0.9s" repeatCount="indefinite"/>'
            f'</rect></g></g></g>'
        )

    flagpole = (
        f'<g>'
        # Pole + golden orb
        f'<rect x="{flag_x-2:.1f}" y="138" width="4" height="{ground_y - 138}" fill="{SILVER}"/>'
        f'<circle cx="{flag_x:.1f}" cy="134" r="6" fill="{AMBER_LIGHT}" filter="url(#hr-glow)"/>'
        # Crimson pennant (WAIT at bottom until hero arrives at t_flag!)
        f'<g transform="translate(0 {flag_y_bottom:.0f})">'
        f'<animateTransform attributeName="transform" type="translate" values="{f_pos}" keyTimes="{f_kt}" dur="{DUR}s" repeatCount="indefinite"/>'
        f'<polygon points="{flag_x+2:.1f},142 {flag_x+38:.1f},152 {flag_x+2:.1f},162" fill="{CRIMSON}" stroke="{ROSE_SOFT}" stroke-width="0.9"/>'
        f'</g>'
        # Haunted keep silhouette
        f'<rect x="{castle_x:.1f}" y="220" width="54" height="{ground_y - 220}" fill="{SURFACE}" stroke="{SUBTLE}" stroke-width="1.4"/>'
        f'<rect x="{castle_x:.1f}" y="210" width="12" height="14" fill="{SURFACE}" stroke="{SUBTLE}" stroke-width="1.2"/>'
        f'<rect x="{castle_x+21:.1f}" y="210" width="12" height="14" fill="{SURFACE}" stroke="{SUBTLE}" stroke-width="1.2"/>'
        f'<rect x="{castle_x+42:.1f}" y="210" width="12" height="14" fill="{SURFACE}" stroke="{SUBTLE}" stroke-width="1.2"/>'
        f'<path d="M {castle_x+16:.1f} {ground_y} V 286 A 11 11 0 0 1 {castle_x+38:.1f} 286 V {ground_y} Z" fill="{OBSIDIAN}" stroke="{CRIMSON}" stroke-width="1.2"/>'
        f'<rect x="{castle_x+12:.1f}" y="242" width="8" height="12" rx="4" fill="{AMBER}" opacity="0.85">'
        f'<animate attributeName="opacity" values="0.5;1;0.5" dur="2.1s" repeatCount="indefinite"/>'
        f'</rect>'
        f'<rect x="{castle_x+34:.1f}" y="242" width="8" height="12" rx="4" fill="{AMBER}" opacity="0.85">'
        f'<animate attributeName="opacity" values="0.5;1;0.5" dur="2.1s" begin="0.7s" repeatCount="indefinite"/>'
        f'</rect>'
        # Victory flash & expanding shockwave ring at golden finial
        f'<circle cx="{flag_x:.1f}" cy="138" r="4" fill="none" stroke="{CRIMSON_GLOW}" stroke-width="3" opacity="0">'
        f'<animate attributeName="r" values="{rg_r}" keyTimes="{rg_kt}" dur="{DUR}s" repeatCount="indefinite"/>'
        f'<animate attributeName="opacity" values="{fl_op}" keyTimes="{fl_kt}" dur="{DUR}s" repeatCount="indefinite"/>'
        f'</circle>'
        f'<circle cx="{flag_x:.1f}" cy="138" r="24" fill="{WHITE}" opacity="0" filter="url(#hr-glow)">'
        f'<animate attributeName="opacity" values="{fl_op}" keyTimes="{fl_kt}" dur="{DUR}s" repeatCount="indefinite"/>'
        f'</circle>'
        f'{"".join(confetti_svg)}'
        f'</g>'
    )

    # Twinkling haunted stars
    rng = random.Random(311)
    stars = []
    for _ in range(58):
        sx = rng.uniform(24, W - 24)
        sy = rng.uniform(54, 240)
        sz = rng.choice([1.4, 1.8, 2.2, 2.8])
        col = rng.choices([WHITE, LAVENDER, CRIMSON_GLOW, AMBER_LIGHT], weights=[55, 22, 16, 7])[0]
        stars.append(
            f'<rect x="{sx:.1f}" y="{sy:.1f}" width="{sz:.1f}" height="{sz:.1f}" fill="{col}" opacity="0.55">'
            f'<animate attributeName="opacity" values="0.2;0.92;0.2" dur="{rng.uniform(2.0,4.6):.2f}s" begin="{rng.uniform(0,3):.2f}s" repeatCount="indefinite"/>'
            f'</rect>'
        )

    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="{username} Haunted Commit World — {total_commits} contributions">
  <title>{username} — Haunted Commit World</title>
  <defs>
    <clipPath id="hr-clip"><rect x="12" y="10" width="{W-24}" height="{H-20}" rx="20"/></clipPath>
    <radialGradient id="hr-sky" cx="76%" cy="28%" r="65%">
      <stop offset="0%" stop-color="{DEEP_AURA}" stop-opacity="0.34"/>
      <stop offset="45%" stop-color="{SURFACE}" stop-opacity="0.52"/>
      <stop offset="100%" stop-color="{OBSIDIAN}" stop-opacity="1"/>
    </radialGradient>
    <radialGradient id="hr-moon" cx="42%" cy="38%" r="62%">
      <stop offset="0%" stop-color="{ROSE_SOFT}"/>
      <stop offset="55%" stop-color="{CRIMSON}"/>
      <stop offset="100%" stop-color="{DEEP_AURA}"/>
    </radialGradient>
    <linearGradient id="hr-ghost-body" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0%" stop-color="#FFFFFF" stop-opacity="0.96"/>
      <stop offset="70%" stop-color="{LAVENDER}" stop-opacity="0.86"/>
      <stop offset="100%" stop-color="{CRIMSON}" stop-opacity="0.38"/>
    </linearGradient>
    <radialGradient id="hr-ghost-halo" cx="50%" cy="45%" r="55%">
      <stop offset="0%" stop-color="{CRIMSON}" stop-opacity="0.35"/>
      <stop offset="100%" stop-color="{CRIMSON}" stop-opacity="0"/>
    </radialGradient>
    <linearGradient id="hr-fog-grad" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0%" stop-color="{VIOLET}" stop-opacity="0"/>
      <stop offset="65%" stop-color="{CRIMSON}" stop-opacity="0.16"/>
      <stop offset="100%" stop-color="{OBSIDIAN}" stop-opacity="0.88"/>
    </linearGradient>
    <filter id="hr-glow" x="-50%" y="-50%" width="200%" height="200%">
      <feGaussianBlur stdDeviation="4" result="b"/>
      <feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge>
    </filter>
    <filter id="hr-moon-glow" x="-60%" y="-60%" width="220%" height="220%">
      <feGaussianBlur stdDeviation="14" result="b"/>
      <feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge>
    </filter>
  </defs>

  <rect x="12" y="10" width="{W-24}" height="{H-20}" rx="20" fill="none" stroke="{CRIMSON}" stroke-width="1.5" opacity="0.40" filter="url(#hr-glow)"/>

  <g clip-path="url(#hr-clip)">
    <!-- Sky & blood moon -->
    <rect x="0" y="0" width="{W}" height="{H}" fill="{OBSIDIAN}"/>
    <rect x="0" y="0" width="{W}" height="{H}" fill="url(#hr-sky)"/>
    {"".join(stars)}

    <circle cx="962" cy="112" r="56" fill="{CRIMSON}" opacity="0.16" filter="url(#hr-moon-glow)"/>
    <circle cx="962" cy="112" r="36" fill="url(#hr-moon)" opacity="0.92"/>
    <circle cx="950" cy="102" r="7" fill="{DEEP_AURA}" opacity="0.32"/>
    <circle cx="974" cy="122" r="5" fill="{DEEP_AURA}" opacity="0.28"/>

    <!-- Live HUD -->
    <g font-family="{MONO}" font-size="11.5" letter-spacing="1.6">
      <text x="48" y="42" fill="{CRIMSON}" font-weight="800">WORLD 5-1 // @{username.upper()}</text>
      <text x="380" y="42" fill="{MUTED}">COMMITS <tspan fill="{WHITE}" font-weight="800">{total_commits}</tspan></text>
      <text x="580" y="42" fill="{MUTED}">ACTIVE DAYS <tspan fill="{ICE_BLUE}" font-weight="800">{active_days}</tspan></text>
      <text x="795" y="42" fill="{MUTED}">BEST STREAK <tspan fill="{AMBER_LIGHT}" font-weight="800">{best_streak}D</tspan></text>
      <text x="1152" y="42" text-anchor="end" fill="{MUTED}">PEAK WK <tspan fill="{CRIMSON_GLOW}" font-weight="800">{peak_week}</tspan></text>
    </g>
    <line x1="48" y1="54" x2="{W-48}" y2="54" stroke="{SUBTLE}" stroke-width="1"/>

    <!-- REAL flapping bats across haunted sky -->
    {bat_svg(106, 11.5, 1.8, 0.80, 0.24)}
    {bat_svg(146, 15.8, 8.6, 0.62, 0.28)}
    {bat_svg(86, 13.4, 5.1, 0.54, 0.22)}

    <!-- Ground bed -->
    <rect x="0" y="{ground_y}" width="{W}" height="{H - ground_y}" fill="#0F0914"/>
    <line x1="0" y1="{ground_y}" x2="{W}" y2="{ground_y}" stroke="{CRIMSON}" stroke-width="1.4" opacity="0.45"/>

    <!-- Horizontally patrolling GRAFT haunted ghosts -->
    {"".join(ghost_nodes)}

    <!-- Real 52-week contribution brick terrain -->
    <g shape-rendering="crispEdges">
      {"".join(terrain_svg)}
    </g>

    <!-- Interactive `?`-blocks & collectible coins synced to hero arrival -->
    {"".join(qblocks_svg)}
    {"".join(coins_svg)}

    <!-- Castle flagpole + delayed victory raise + flash + confetti! -->
    {flagpole}

    <!-- HERO: Crimson-capped GRAFT Ghost jumping accurately on every single block! -->
    <g>
      <animateTransform attributeName="transform" type="translate" values="{h_pos}" keyTimes="{h_kt}" dur="{DUR}s" repeatCount="indefinite"/>
      {ghost_svg(mood="hero", scale=0.62, hero_cap=True)}
    </g>

    <!-- Subtle screen flash overlay at flagpole victory -->
    <rect x="0" y="0" width="{W}" height="{H}" fill="{CRIMSON_GLOW}" opacity="0" pointer-events="none">
      <animate attributeName="opacity" values="0;0;0.18;0;0" keyTimes="0;{t_flag+0.020:.4f};{t_flag+0.032:.4f};{t_flag+0.068:.4f};1" dur="{DUR}s" repeatCount="indefinite"/>
    </rect>

    <!-- Drifting haunted fog along floor -->
    <rect x="-120" y="294" width="{W+240}" height="90" fill="url(#hr-fog-grad)">
      <animateTransform attributeName="transform" type="translate" values="-36 0;36 0;-36 0" dur="14s" repeatCount="indefinite"/>
    </rect>

    <!-- Bottom micro legend -->
    <g font-family="{MONO}" font-size="9.8" letter-spacing="1.6" fill="{MUTED}" opacity="0.72">
      <text x="48" y="358">LESS</text>
      <rect x="86" y="349" width="10" height="10" rx="2" fill="#1A1120" stroke="{SUBTLE}"/>
      <rect x="100" y="349" width="10" height="10" rx="2" fill="#3B0A22"/>
      <rect x="114" y="349" width="10" height="10" rx="2" fill="{DEEP_AURA}"/>
      <rect x="128" y="349" width="10" height="10" rx="2" fill="{CRIMSON_HOVER}"/>
      <rect x="142" y="349" width="10" height="10" rx="2" fill="{CRIMSON}"/>
      <text x="160" y="358">MORE</text>
      <text x="{W-48}" y="358" text-anchor="end">52 WEEKS · LIVE DATA · SOURCE: {source.upper()}</text>
    </g>
  </g>
  <rect x="12" y="10" width="{W-24}" height="{H-20}" rx="20" fill="none" stroke="{SUBTLE}" stroke-width="1.5"/>
</svg>
'''
    return svg


def main() -> None:
    username = os.environ.get("GITHUB_USER", "mumar0223")
    out_path = Path(os.environ.get("OUT_PATH", "assets/haunted-runner.svg"))
    days, source = get_contributions(username)
    svg = build_svg(username, days, source)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(svg, encoding="utf-8")
    total = sum(c for _, c in days[-364:])
    print(f"Wrote {out_path} ({len(svg):,} bytes) | source={source} | user={username} | commits={total}")


if __name__ == "__main__":
    main()
