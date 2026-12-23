"""Generates every SVG card in ../assets. Edit the content below and run:
    python3 scripts/build_assets.py
Palette: cream, teal and sparkly white on a deep teal-black base.
"""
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
    b = "".join(blob(x, y, w, h, cx, cy, r, c, seed=i * 10 + k) for k, (cx, cy, r, c) in enumerate(blobs))
    return (f'<defs><clipPath id="c{i}"><rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}"/></clipPath>'
            f'<filter id="f{i}" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="55"/></filter>'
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


# ---------------------------------------------------------------- hero
W, H = 1200, 400
inner = (f'<circle class="spin" cx="600" cy="175" r="150" fill="none" stroke="{IVORY}" stroke-opacity=".12" stroke-dasharray="2 10"/>'
         f'<circle cx="600" cy="175" r="210" fill="none" stroke="{IVORY}" stroke-opacity=".06"/>'
         + sparkle(905, 70, 14, 0) + sparkle(250, 330, 10, 1.7) +
         f'<text class="s" x="600" y="198" text-anchor="middle" font-size="96" font-weight="700" '
         f'letter-spacing="-3" fill="{INK}">kabir mathur</text>'
         f'<text class="m" x="600" y="244" text-anchor="middle" font-size="15" '
         f'letter-spacing="9" fill="{TEAL}">SEE · HEAR · BUILD</text>'
         + pill_row(600, 282, ["computer vision", "multimodal ai", "on-device rag", "full-stack"], 13, 12, 32))
write("hero.svg", svg(W, H, card(0, 0, W, H, [(180, 60, 170, TEAL_D), (1020, 360, 190, SAND), (640, 200, 130, TEAL_M), (420, 380, 120, IVORY)], inner),
                      "kabir mathur — AI/ML engineer: computer vision, multimodal AI, on-device RAG, full-stack"))

# ---------------------------------------------------------------- bento (about / studying / based in)
W, H = 1200, 400
about = (f'<text class="lbl" x="44" y="56">ABOUT</text>'
         f'<text class="s" x="44" y="132" font-size="48" font-weight="700" letter-spacing="-1.5" fill="{INK}">Teaching machines</text>'
         f'<text class="s" x="44" y="188" font-size="48" font-weight="700" letter-spacing="-1.5" fill="{INK}">to see and hear.</text>'
         f'<text class="s" x="44" y="242" font-size="17" fill="{MUTED}">I like AI that leaves the notebook — on live cameras,</text>'
         f'<text class="s" x="44" y="268" font-size="17" fill="{MUTED}">on microphones, and offline on an iPad.</text>'
         f'<text class="m" x="44" y="346" font-size="15" fill="{TEAL}">&gt; open to collaborations</text>'
         f'<rect class="blink" x="{44 + 24*15*MONO_W + 4:.0f}" y="333" width="9" height="17" fill="{TEAL}"/>')
study = (f'<text class="lbl" x="32" y="48">STUDYING</text>'
         f'<text class="s" x="32" y="104" font-size="26" font-weight="700" fill="{INK}">CSE (Data Science)</text>'
         f'<text class="s" x="32" y="136" font-size="16" fill="{MUTED}">DJSCE, Mumbai · 2023 – 2027</text>'
         f'<text class="m" x="32" y="166" font-size="13" fill="{DIM}">gpa 8.65 · honours in fin. computing</text>')
where = (f'<text class="lbl" x="32" y="48">BASED IN</text>'
         f'<circle class="pulse" cx="356" cy="44" r="5" fill="{TEAL}"/><circle cx="356" cy="44" r="5" fill="{TEAL}"/>'
         f'<text class="s" x="32" y="104" font-size="26" font-weight="700" fill="{INK}">Mumbai, India</text>'
         f'<text class="s" x="32" y="136" font-size="16" fill="{MUTED}">IST · UTC +5:30</text>')
body = (card(0, 0, 780, H, [(120, 380, 170, SAND), (640, 60, 150, TEAL_D), (400, 200, 90, TEAL_M)], about) +
        card(800, 0, 400, 190, [(380, 20, 120, TEAL_M), (40, 200, 90, SAND)], study) +
        card(800, 210, 400, 190, [(60, 30, 110, IVORY), (380, 190, 110, TEAL_D)], where))
write("bento.svg", svg(W, H, body, "About: teaching machines to see and hear. Studying CSE (Data Science) at DJSCE Mumbai, 2023–2027. Based in Mumbai, India."))


# ---------------------------------------------------------------- section labels
def label(name, num, text):
    W, H = 1200, 64
    tw = len(text) * 13 * MONO_W + (len(text) - 1) * 5
    x0 = 40
    body = (f'<text class="lbl" x="0" y="38">{num}</text>'
            f'<text class="lbl" x="{x0}" y="38" style="fill:{IVORY}">{text}</text>'
            f'<line x1="{x0 + tw + 24:.0f}" y1="33" x2="{W}" y2="33" stroke="{IVORY}" stroke-opacity=".14"/>'
            + sparkle(round(x0 + tw + 24), 33, 6, 0))
    write(name, svg(W, H, body, text.title()))


label("l-journey.svg", "01", "JOURNEY")
label("l-stack.svg", "02", "STACK")
label("l-awards.svg", "03", "RECOGNITION")
label("l-certs.svg", "04", "CERTIFICATES")

# ---------------------------------------------------------------- journey
W, H = 1200, 260
stops = [("JUN 2025", "K2S2 Digistrat", "AI/ML intern", "face anti-spoofing"),
         ("SEP 2025", "Meera AI", "Founding AI engineer", "smart glasses"),
         ("JUL 2026", "Larsen & Toubro", "Research engineer", "drones + on-device rag")]
x0, x1, ly = 90, 1110, 92
j = (f'<defs><linearGradient id="jl" x1="0" x2="1"><stop stop-color="{SAND}"/><stop offset=".5" stop-color="{IVORY}"/>'
     f'<stop offset="1" stop-color="{TEAL}"/></linearGradient></defs>'
     f'<line x1="{x0}" y1="{ly}" x2="{x1}" y2="{ly}" stroke="url(#jl)" stroke-width="2" stroke-opacity=".7"/>'
     f'<circle r="5" fill="#fff"><animateMotion dur="5s" repeatCount="indefinite" path="M{x0},{ly} H{x1}"/></circle>'
     f'<circle r="13" fill="#fff" opacity=".18"><animateMotion dur="5s" repeatCount="indefinite" path="M{x0},{ly} H{x1}"/></circle>')
for k, (d, org, role, what) in enumerate(stops):
    cx = x0 + k * (x1 - x0) / 2
    anchor = ["start", "middle", "end"][k]
    last = k == len(stops) - 1
    col = TEAL if last else IVORY
    j += (f'<circle cx="{cx}" cy="{ly}" r="9" fill="{BASE}" stroke="{col}" stroke-width="2"/>'
          + (f'<circle class="pulse" cx="{cx}" cy="{ly}" r="6" fill="{col}"/><circle cx="{cx}" cy="{ly}" r="5" fill="{col}"/>' if last else '')
          + f'<text class="m" x="{cx}" y="{ly-28}" text-anchor="{anchor}" font-size="12" letter-spacing="3" fill="{TEAL if last else DIM}">{d}{" · NOW" if last else ""}</text>'
          f'<text class="s" x="{cx}" y="{ly+48}" text-anchor="{anchor}" font-size="22" font-weight="700" fill="{INK}">{esc(org)}</text>'
          f'<text class="s" x="{cx}" y="{ly+74}" text-anchor="{anchor}" font-size="15" fill="{CREAM}">{esc(role)}</text>'
          f'<text class="m" x="{cx}" y="{ly+100}" text-anchor="{anchor}" font-size="12" fill="{DIM}">{esc(what)}</text>')
write("journey.svg", svg(W, H, card(0, 0, W, H, [(150, 40, 150, SAND), (1050, 230, 150, TEAL_M), (600, 120, 100, TEAL_D)], f'<g transform="translate(0,20)">{j}</g>'),
                         "Journey: Jun 2025 AI/ML intern at K2S2 Digistrat; Sep 2025 founding AI engineer at Meera AI; Jul 2026 research engineer at L&T"))

# ---------------------------------------------------------------- stack
rows = [["python", "java", "c", "sql"],
        ["pytorch", "tensorflow", "hugging face", "opencv", "yolo", "faiss", "llama.cpp", "pinecone"],
        ["fastapi", "flask", "spring boot", "react", "next.js"],
        ["docker", "aws", "kafka", "airflow", "pyspark", "postgresql", "mongodb", "firebase"]]
size, ph, gap, top = 17, 42, 14, 26
W, H = 1200, top * 2 + len(rows) * ph + (len(rows) - 1) * gap
st = "".join(pill_row(600, top + k * (ph + gap), [(t, TEAL if k % 2 == 0 else SAND) for t in items], size, 10, ph, 14)
             for k, items in enumerate(rows))
write("stack.svg", svg(W, H, card(0, 0, W, H, [(200, H, 160, TEAL_D), (1000, 30, 160, SAND), (600, H/2, 90, TEAL_M)], st),
                       "Stack: Python, Java, C, SQL, PyTorch, TensorFlow, Hugging Face, OpenCV, YOLO, FAISS, llama.cpp, Pinecone, FastAPI, Flask, Spring Boot, React, Next.js, Docker, AWS, Kafka, Airflow, PySpark, PostgreSQL, MongoDB, Firebase"))

# ---------------------------------------------------------------- recognition
W, H = 1200, 200
aw = [("SIH 2024", "Grand Finalist", "smart india hackathon", "DEC 2024", SAND),
      ("Coders Arena 2025", "Finalist", "the battle of algorithms", "JUL 2025", TEAL_M)]
body = ""
for k, (t, s, sub, date, c) in enumerate(aw):
    x, w = k * 608, 592
    inner = (f'<circle cx="44" cy="50" r="15" fill="{c}" fill-opacity=".18" stroke="{c}" stroke-opacity=".7"/>'
             f'<path d="M37 50 l5 5 l9 -10" fill="none" stroke="{c}" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"/>'
             f'<text class="m" x="{w-30}" y="55" text-anchor="end" font-size="12" letter-spacing="3" fill="{DIM}">{date}</text>'
             f'<text class="s" x="30" y="118" font-size="30" font-weight="700" letter-spacing="-.6" fill="{INK}">{esc(t)}</text>'
             f'<text class="s" x="30" y="148" font-size="17" fill="{CREAM}">{esc(s)}</text>'
             f'<text class="m" x="30" y="176" font-size="12" fill="{DIM}">{esc(sub)}</text>')
    body += card(x, 0, w, H, [(w - 60, 10, 130, c), (40, H, 90, TEAL_D)], inner, rx=22)
write("awards.svg", svg(W, H, body, "Recognition: Smart India Hackathon 2024 Grand Finalist, Coders Arena 2025 Finalist"))

# ---------------------------------------------------------------- certificates
W, H = 1200, 240
certs = [("AMAZON WEB SERVICES", ["AWS Machine", "Learning"], SAND),
         ("AMAZON WEB SERVICES", ["AWS Cloud"], TEAL_M),
         ("MICROSOFT · COURSERA", ["Generative AI for", "Data Science"], IVORY),
         ("AMAZON", ["Amazon ML", "Summer School"], TEAL)]
body = ""
for k, (issuer, lines, c) in enumerate(certs):
    x, w = k * 304, 288
    title = "".join(f'<text class="s" x="26" y="{132 + n*30}" font-size="23" font-weight="700" letter-spacing="-.5" fill="{INK}">{esc(t)}</text>'
                    for n, t in enumerate(lines))
    inner = (f'<circle class="spin" cx="44" cy="54" r="19" fill="none" stroke="{c}" stroke-opacity=".8" stroke-dasharray="3 4"/>'
             f'<circle cx="44" cy="54" r="12" fill="{c}" fill-opacity=".2"/>'
             f'<path d="M44 47 l2.1 4.3 4.7.7 -3.4 3.3 .8 4.7 -4.2-2.2 -4.2 2.2 .8-4.7 -3.4-3.3 4.7-.7z" fill="{c}"/>'
             f'<text class="m" x="{w-26}" y="58" text-anchor="end" font-size="16" fill="{CREAM}">↗</text>'
             f'<text class="m" x="26" y="98" font-size="11" letter-spacing="2.5" fill="{DIM}">{esc(issuer)}</text>'
             + title +
             f'<line x1="26" y1="{H-46}" x2="{w-26}" y2="{H-46}" stroke="{IVORY}" stroke-opacity=".12"/>'
             f'<text class="m" x="26" y="{H-22}" font-size="12" fill="{c}">● certified</text>')
    body += card(x, 0, w, H, [(w - 30, 10, 100, c), (20, H, 80, TEAL_D)], inner, rx=22)
write("certs.svg", svg(W, H, body, "Certificates: AWS Machine Learning, AWS Cloud, Generative AI for Data Science (Microsoft, Coursera), Amazon ML Summer School"))

# ---------------------------------------------------------------- link buttons (each its own image so each is clickable)
ICONS = {
    "github": f'<path d="M10 1.5a8.5 8.5 0 0 0-2.7 16.6c.4.1.6-.2.6-.4v-1.5c-2.4.5-2.9-1-2.9-1-.4-1-1-1.3-1-1.3-.8-.5.1-.5.1-.5.9.1 1.3.9 1.3.9.8 1.3 2 1 2.5.7.1-.6.3-1 .6-1.2-1.9-.2-3.9-1-3.9-4.2 0-.9.3-1.7.9-2.3-.1-.2-.4-1.1.1-2.3 0 0 .7-.2 2.3.9a8 8 0 0 1 4.2 0c1.6-1.1 2.3-.9 2.3-.9.5 1.2.2 2.1.1 2.3.6.6.9 1.4.9 2.3 0 3.3-2 4-3.9 4.2.3.3.6.8.6 1.6v2.4c0 .2.2.5.6.4A8.5 8.5 0 0 0 10 1.5z" fill="{INK}"/>',
    "linkedin": f'<rect x="2" y="2" width="16" height="16" rx="3" fill="{TEAL_M}"/><rect x="5" y="8" width="2.2" height="7" fill="{BASE}"/><circle cx="6.1" cy="5.6" r="1.3" fill="{BASE}"/><path d="M9 8h2.1v1c.4-.7 1.2-1.2 2.3-1.2 1.8 0 2.4 1.1 2.4 2.9V15h-2.2v-3.8c0-.9-.2-1.6-1-1.6s-1.3.6-1.3 1.6V15H9z" fill="{BASE}"/>',
    "portfolio": f'<circle cx="10" cy="10" r="7.5" fill="none" stroke="{SAND}" stroke-width="1.6"/><ellipse cx="10" cy="10" rx="3.2" ry="7.5" fill="none" stroke="{SAND}" stroke-width="1.4"/><line x1="2.5" y1="10" x2="17.5" y2="10" stroke="{SAND}" stroke-width="1.4"/>',
    "email": f'<rect x="2" y="4" width="16" height="12" rx="2.5" fill="none" stroke="{TEAL}" stroke-width="1.6"/><path d="M3 6l7 5 7-5" fill="none" stroke="{TEAL}" stroke-width="1.6" stroke-linejoin="round"/>',
}
for key, text, glow in [("github", "GitHub", IVORY), ("linkedin", "LinkedIn", TEAL_M),
                        ("portfolio", "Portfolio", SAND), ("email", "Email", TEAL)]:
    tw = len(text) * 15 * 0.56
    W, H = int(tw + 84), 52
    body = (f'<defs><linearGradient id="bg" x1="0" x2="1"><stop stop-color="#0c2420"/><stop offset="1" stop-color="{BASE}"/></linearGradient>'
            f'<linearGradient id="bd" x1="0" x2="1"><stop stop-color="{glow}" stop-opacity=".8"/><stop offset=".5" stop-color="{IVORY}" stop-opacity=".12"/>'
            f'<stop offset="1" stop-color="{glow}" stop-opacity=".55"/></linearGradient></defs>'
            f'<rect x="1" y="1" width="{W-2}" height="{H-2}" rx="{(H-2)/2}" fill="url(#bg)" stroke="url(#bd)" stroke-width="1.5"/>'
            f'<g transform="translate(20,16)">{ICONS[key]}</g>'
            f'<text class="s" x="50" y="31.5" font-size="15" font-weight="600" fill="{INK}">{text}</text>'
            + sparkle(W - 18, 12, 4, 0))
    write(f"btn-{key}.svg", svg(W, H, body, text))
