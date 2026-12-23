"""Shared look for every card: palette, aurora card, glitter, pills. Used by build_assets.py and live_card.py."""
import os
import random
from xml.sax.saxutils import escape as esc

OUT = os.path.join(os.path.dirname(__file__), "..", "assets")
os.makedirs(OUT, exist_ok=True)
SANS = "-apple-system,BlinkMacSystemFont,'Segoe UI',Inter,Helvetica,Arial,sans-serif"
MONO = "ui-monospace,SFMono-Regular,Menlo,Consolas,monospace"
MONO_W = 0.61  # approx advance width of a mono glyph, in em

# palette
BASE = "#061412"        # card background
INK = "#f7f0e1"         # headings (cream-white)
CREAM = "#eadcc0"       # body text
MUTED = "#a9bcb5"       # secondary text
DIM = "#7f9a93"         # labels
TEAL = "#2dd4bf"        # bright accent
TEAL_M = "#14b8a6"
TEAL_D = "#0f766e"
SAND = "#d8c29c"        # cream glow
IVORY = "#f3e7cf"

BASE_CSS = f"""
.s{{font-family:{SANS}}} .m{{font-family:{MONO}}}
.lbl{{font-family:{MONO};font-size:13px;letter-spacing:5px;fill:{DIM}}}
.drift{{transform-box:fill-box;transform-origin:center;animation:drift 14s ease-in-out infinite alternate}}
.drift2{{transform-box:fill-box;transform-origin:center;animation:drift2 18s ease-in-out infinite alternate}}
.tw{{animation:tw 2.6s ease-in-out infinite alternate}}
.sp{{transform-box:fill-box;transform-origin:center;animation:sp 3.4s ease-in-out infinite}}
.blink{{animation:blink 1s steps(1) infinite}}
.pulse{{transform-box:fill-box;transform-origin:center;animation:pulse 2s ease-out infinite}}
.spin{{transform-box:fill-box;transform-origin:center;animation:spin 60s linear infinite}}
@keyframes drift{{0%{{transform:translate(0,0) scale(1)}}50%{{transform:translate(60px,-30px) scale(1.15)}}100%{{transform:translate(-40px,25px) scale(.95)}}}}
@keyframes drift2{{0%{{transform:translate(0,0) scale(1.1)}}100%{{transform:translate(-70px,35px) scale(.9)}}}}
@keyframes tw{{from{{opacity:.1}}to{{opacity:.95}}}}
@keyframes sp{{0%,100%{{opacity:0;transform:scale(.3) rotate(0deg)}}50%{{opacity:1;transform:scale(1) rotate(45deg)}}}}
@keyframes blink{{50%{{opacity:0}}}}
@keyframes pulse{{0%{{transform:scale(1);opacity:.7}}100%{{transform:scale(3.2);opacity:0}}}}
@keyframes spin{{to{{transform:rotate(360deg)}}}}
@media (prefers-reduced-motion:reduce){{*{{animation:none!important}}}}
"""


def svg(w, h, body, label):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" '
            f'role="img" aria-label="{esc(label)}"><style>{BASE_CSS}</style>{body}</svg>')


def sparkle(x, y, s, delay):
    """Four-point white glint that fades and turns."""
    q = s * .22
    d = (f"M{x},{y-s} L{x+q},{y-q} L{x+s},{y} L{x+q},{y+q} L{x},{y+s} "
         f"L{x-q},{y+q} L{x-s},{y} L{x-q},{y-q} Z")
    return f'<path class="sp" d="{d}" fill="#fff" style="animation-delay:-{delay:.1f}s"/>'


def glitter(w, h, seed, dots=None, glints=None):
    r = random.Random(seed)
    dots = dots if dots is not None else max(6, int(w * h / 14000))
    glints = glints if glints is not None else max(2, int(w * h / 60000))
    out = "".join(
        f'<circle class="tw" cx="{r.randint(8, w-8)}" cy="{r.randint(8, h-8)}" r="{r.choice([.8, 1, 1.2, 1.5])}" '
        f'fill="#fff" style="animation-delay:-{r.random()*3:.1f}s"/>' for _ in range(dots))
    def edge_spot():  # glints stay in the top band or right edge, clear of text
        if r.random() < .6:
            return r.randint(60, w - 20), r.randint(12, 22)
        return r.randint(w - 26, w - 14), r.randint(30, h - 30)
    for _ in range(glints):
        gx, gy = edge_spot()
        out += sparkle(gx, gy, r.choice([5, 6, 7, 9]), r.random() * 3.4)
    return out


_uid = [0]


def blob(x, y, w, h, cx, cy, r, c, seed):
    """A glow that wanders on its own random path around the card. x, y and size each loop on a
    different duration, so the motion never visibly repeats. (cx, cy) is relative to the card."""
    rnd = random.Random(seed)
    sx, sy = x + cx, y + cy

    def path(start, lo, hi, n=5):
        pts = [start] + [lo + rnd.random() * (hi - lo) for _ in range(n)] + [start]
        return ";".join(f"{v:.0f}" for v in pts), len(pts)

    def anim(attr, values, n, dur):
        kt = ";".join(f"{k/(n-1):.3f}" for k in range(n))
        ks = ";".join([".45 0 .55 1"] * (n - 1))
        return (f'<animate attributeName="{attr}" values="{values}" keyTimes="{kt}" calcMode="spline" '
                f'keySplines="{ks}" dur="{dur:.1f}s" begin="-{rnd.random()*dur:.1f}s" repeatCount="indefinite"/>')

    xv, nx = path(sx, x + w * .05, x + w * .95)
    yv, ny = path(sy, y + h * .05, y + h * .95)
    rv, nr = path(r, r * .75, r * 1.3, 3)
    return (f'<circle cx="{sx}" cy="{sy}" r="{r}" fill="{c}">'
            + anim("cx", xv, nx, rnd.uniform(16, 26)) + anim("cy", yv, ny, rnd.uniform(12, 20))
            + anim("r", rv, nr, rnd.uniform(8, 14)) + '</circle>')


def card(x, y, w, h, blobs, inner="", rx=26):
    """Rounded deep-teal card with drifting teal/cream glows and white glitter behind its content."""
    _uid[0] += 1
    i = _uid[0]
    # blob radii and blur are tuned for a 400px-tall card; shrink both for smaller cards
    scale = min(1, min(w, h) / 400)
    blur = max(20, round(55 * scale))
    b = "".join(blob(x, y, w, h, cx, cy, max(30, round(r * scale)), c, seed=i * 10 + k)
                for k, (cx, cy, r, c) in enumerate(blobs))
    return (f'<defs><clipPath id="c{i}"><rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}"/></clipPath>'
            f'<filter id="f{i}" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="{blur}"/></filter>'
            f'<radialGradient id="v{i}" cx=".5" cy=".5" r=".75"><stop offset=".55" stop-color="#000" stop-opacity="0"/>'
            f'<stop offset="1" stop-color="#000" stop-opacity=".5"/></radialGradient></defs>'
            f'<g clip-path="url(#c{i})"><rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{BASE}"/>'
            f'<g filter="url(#f{i})" opacity=".5">{b}</g>'
            f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="url(#v{i})"/>'
            f'<g transform="translate({x},{y})">{glitter(w, h, i)}{inner}</g></g>'
            f'<rect x="{x+.5}" y="{y+.5}" width="{w-1}" height="{h-1}" rx="{rx}" fill="none" stroke="{IVORY}" stroke-opacity=".14"/>')


def pill(x, y, text, size=14, dot=None, pad=16, h=34):
    tw = len(text) * size * MONO_W
    dw = size if dot else 0
    w = tw + pad * 2 + dw
    s = (f'<rect x="{x:.1f}" y="{y}" width="{w:.1f}" height="{h}" rx="{h/2}" fill="{IVORY}" fill-opacity=".06" '
         f'stroke="{IVORY}" stroke-opacity=".18"/>')
    if dot:
        s += f'<circle cx="{x+pad+4:.1f}" cy="{y+h/2}" r="4" fill="{dot}"/>'
    s += (f'<text class="m" x="{x+pad+dw:.1f}" y="{y+h/2+size*.36:.1f}" font-size="{size}" fill="{CREAM}">'
          f'{esc(text)}</text>')
    return s, w


def pill_row(cx, y, items, size=14, gap=10, h=34, pad=16):
    items = [(t, None) if isinstance(t, str) else t for t in items]
    widths = [len(t) * size * MONO_W + pad * 2 + (size if d else 0) for t, d in items]
    x = cx - (sum(widths) + gap * (len(items) - 1)) / 2
    out = ""
    for t, d in items:
        s, w = pill(x, y, t, size, d, pad, h)
        out += s
        x += w + gap
    return out


def write(name, content):
    with open(os.path.join(OUT, name), "w") as f:
        f.write(content)
    print("wrote", name, len(content), "bytes")


