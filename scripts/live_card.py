"""Builds the live stats card: a 3D isometric contribution graph, streaks and top languages.

    python3 scripts/live_card.py <github-user> <out.svg>

Runs daily in .github/workflows/live.yml. Reads the public contribution calendar from
github.com (no token needed) and repo languages from the REST API (uses GITHUB_TOKEN if set).
"""
import datetime as dt
import json
import math
import os
import re
import sys
import urllib.request

from theme import (BASE, CREAM, DIM, INK, IVORY, MUTED, SAND, TEAL, TEAL_D, TEAL_M,
                   card, esc, sparkle, svg)

UA = {"User-Agent": "profile-live-card"}


def get(url, headers=None):
    req = urllib.request.Request(url, headers={**UA, **(headers or {})})
    with urllib.request.urlopen(req, timeout=30) as r:
        return r.read().decode()


def calendar(user):
    """{date: count} for the last year, from the public contributions page."""
    html = get(f"https://github.com/users/{user}/contributions")
    ids = dict(re.findall(r'data-date="(\d{4}-\d\d-\d\d)" id="([^"]+)"', html))
    tips = {m[0]: m[1] for m in re.findall(r'<tool-tip[^>]*for="([^"]+)"[^>]*>([^<]*)', html)}
    days = {}
    for date, cid in ids.items():
        m = re.match(r"\s*(\d+) contribution", tips.get(cid, ""))
        days[dt.date.fromisoformat(date)] = int(m.group(1)) if m else 0
    return dict(sorted(days.items()))


def languages(user, top=5):
    """Share of your own (non-fork) repos by primary language. Byte counts let one big repo drown out the rest."""
    tok = os.environ.get("GITHUB_TOKEN")
    h = {"Authorization": f"Bearer {tok}"} if tok else {}
    repos = json.loads(get(f"https://api.github.com/users/{user}/repos?per_page=100&type=owner", h))
    count = {}
    for r in repos:
        lang = r.get("language")
        if r["fork"] or not lang:
            continue
        lang = "Python" if lang == "Jupyter Notebook" else lang
        count[lang] = count.get(lang, 0) + 1
    n = sum(count.values()) or 1
    ranked = sorted(count.items(), key=lambda kv: (-kv[1], kv[0]))
    out = [(k, v / n) for k, v in ranked[:top]]
    rest = 1 - sum(p for _, p in out)
    if rest > .005:
        out.append(("Other", rest))
    return out


def streaks(days):
    dates = list(days)
    best = run = 0
    for d in dates:
        run = run + 1 if days[d] else 0
        best = max(best, run)
    cur = 0
    i = len(dates) - 1
    if i >= 0 and days[dates[i]] == 0:  # today not counted yet
        i -= 1
    while i >= 0 and days[dates[i]]:
        cur += 1
        i -= 1
    return cur, best


def iso_graph(days, ox, oy, kx=10.4, ky=5.2, hmax=62):
    """Isometric prisms: weeks run down-right, weekdays down-left."""
    dates = list(days)
    start = dates[0] - dt.timedelta(days=(dates[0].weekday() + 1) % 7)  # align to Sunday
    peak = max(days.values()) or 1
    cells = []
    for d, c in days.items():
        k = (d - start).days
        w, wd = k // 7, k % 7
        cells.append((w, wd, c, d))
    cells.sort(key=lambda t: (t[0] + t[1], t[0]))
    top_cells = sorted((t for t in cells if t[2]), key=lambda t: -t[2])[:6]
    out, glints = [], []
    for w, wd, c, d in cells:
        x = ox + (w - wd) * kx
        y = oy + (w + wd) * ky
        h = 2.5 if c == 0 else 6 + (hmax - 6) * math.sqrt(c / peak)
        if c == 0:
            top, left, right, op = IVORY, IVORY, IVORY, (.07, .04, .05)
        else:
            q = c / peak
            top = IVORY if q > .75 else SAND if q > .5 else TEAL if q > .2 else TEAL_M
            left, right, op = TEAL_D, "#0b4f4a", (1, 1, 1)
        hw = kx * .92
        hh = ky * .92
        # top face (rhombus) at height h
        T = [(x, y - h - hh), (x + hw, y - h), (x, y - h + hh), (x - hw, y - h)]
        L = [(x - hw, y - h), (x, y - h + hh), (x, y + hh), (x - hw, y)]
        R = [(x, y - h + hh), (x + hw, y - h), (x + hw, y), (x, y + hh)]
        pts = lambda P: " ".join(f"{a:.1f},{b:.1f}" for a, b in P)
        out.append(f'<polygon points="{pts(L)}" fill="{left}" fill-opacity="{op[1]}"/>'
                   f'<polygon points="{pts(R)}" fill="{right}" fill-opacity="{op[2]}"/>'
                   f'<polygon points="{pts(T)}" fill="{top}" fill-opacity="{op[0]}"/>')
        if (w, wd, c, d) in top_cells:
            glints.append(sparkle(round(x), round(y - h - hh - 9), 7, len(glints) * .6))
    return "".join(out) + "".join(glints)


def build(user, days, langs):
    W, H = 1200, 630
    total = sum(days.values())
    cur, best = streaks(days)
    busiest = max(days, key=days.get)
    active = sum(1 for v in days.values() if v)
    first, last = min(days), max(days)

    stats = [(f"{cur}", "day" if cur == 1 else "days", "CURRENT STREAK"),
             (f"{best}", "day" if best == 1 else "days", "BEST STREAK"),
             (f"{days[busiest]}", busiest.strftime("%b %-d"), "BUSIEST DAY"),
             (f"{active}", "days", "ACTIVE")]
    inner = (f'<circle class="pulse" cx="50" cy="51" r="5" fill="{TEAL}"/><circle cx="50" cy="51" r="5" fill="{TEAL}"/>'
             f'<text class="lbl" x="66" y="56">LIVE · LAST 12 MONTHS</text>'
             f'<text class="s" x="44" y="128" font-size="64" font-weight="700" letter-spacing="-2" fill="{INK}">{total:,}</text>'
             f'<text class="s" x="{44 + len(f"{total:,}") * 36 + 14}" y="128" font-size="20" fill="{MUTED}">contributions</text>'
             f'<text class="m" x="44" y="158" font-size="12" fill="{DIM}">{first:%b %Y} → {last:%b %Y} · auto-updated daily</text>')
    for k, (big, small, lab) in enumerate(stats):
        x = 596 + k * 150
        inner += (f'<text class="m" x="{x}" y="70" font-size="11" letter-spacing="2" fill="{DIM}">{lab}</text>'
                  f'<text class="s" x="{x}" y="112" font-size="34" font-weight="700" fill="{TEAL if k == 0 else INK}">{big}</text>'
                  f'<text class="s" x="{x}" y="136" font-size="14" fill="{MUTED}">{esc(small)}</text>')
    inner += f'<line x1="44" y1="190" x2="{W-44}" y2="190" stroke="{IVORY}" stroke-opacity=".1"/>'
    inner += iso_graph(days, ox=120, oy=228, kx=12, ky=6, hmax=70)

    # languages
    lx, ly, lw = 850, 300, 306
    colors = [TEAL, SAND, TEAL_M, IVORY, TEAL_D, DIM]
    inner += f'<text class="lbl" x="{lx}" y="{ly}">LANGUAGES · BY REPO</text>'
    x = lx
    for i, (name, p) in enumerate(langs):
        seg = max(lw * p - 3, 2)
        inner += f'<rect x="{x:.1f}" y="{ly+22}" width="{seg:.1f}" height="10" rx="5" fill="{colors[i % 6]}"/>'
        x += lw * p
    for i, (name, p) in enumerate(langs):
        yy = ly + 70 + i * 32
        inner += (f'<circle cx="{lx+5}" cy="{yy-5}" r="5" fill="{colors[i % 6]}"/>'
                  f'<text class="s" x="{lx+20}" y="{yy}" font-size="16" fill="{CREAM}">{esc(name)}</text>'
                  f'<text class="m" x="{lx+lw}" y="{yy}" text-anchor="end" font-size="14" fill="{MUTED}">{p*100:.0f}%</text>')
    label = (f"{user}: {total} contributions in the last year, current streak {cur} days, best streak {best} days. "
             f"Top languages: " + ", ".join(f"{n} {p*100:.0f}%" for n, p in langs))
    return svg(W, H, card(0, 0, W, H, [(160, 560, 190, TEAL_D), (1000, 80, 170, SAND), (620, 380, 140, TEAL_M), (300, 60, 110, IVORY)], inner), label)


if __name__ == "__main__":
    user, out = sys.argv[1], sys.argv[2]
    days = calendar(user)
    if not days:
        sys.exit("no contribution data found")
    langs = languages(user)
    os.makedirs(os.path.dirname(out) or ".", exist_ok=True)
    with open(out, "w") as f:
        f.write(build(user, days, langs))
    print(f"wrote {out}: {sum(days.values())} contributions, {len(langs)} languages")
