"""Generates every SVG card in ../assets. Edit the content below and run:
    python3 scripts/build_assets.py
"""
import os
from xml.sax.saxutils import escape as esc

OUT = os.path.join(os.path.dirname(__file__), "..", "assets")
os.makedirs(OUT, exist_ok=True)
SANS = "-apple-system,BlinkMacSystemFont,'Segoe UI',Inter,Helvetica,Arial,sans-serif"
MONO = "ui-monospace,SFMono-Regular,Menlo,Consolas,monospace"
MONO_W = 0.61  # approx advance width of a mono glyph, in em

BASE_CSS = f"""
.s{{font-family:{SANS}}} .m{{font-family:{MONO}}}
.lbl{{font-family:{MONO};font-size:13px;letter-spacing:5px;fill:#7d8590}}
.drift{{transform-box:fill-box;transform-origin:center;animation:drift 14s ease-in-out infinite alternate}}
.drift2{{transform-box:fill-box;transform-origin:center;animation:drift2 18s ease-in-out infinite alternate}}
.tw{{animation:tw 2.6s ease-in-out infinite alternate}}
.blink{{animation:blink 1s steps(1) infinite}}
.pulse{{transform-box:fill-box;transform-origin:center;animation:pulse 2s ease-out infinite}}
.spin{{transform-box:fill-box;transform-origin:center;animation:spin 60s linear infinite}}
.up{{}}
@keyframes drift{{0%{{transform:translate(0,0) scale(1)}}50%{{transform:translate(60px,-30px) scale(1.15)}}100%{{transform:translate(-40px,25px) scale(.95)}}}}
@keyframes drift2{{0%{{transform:translate(0,0) scale(1.1)}}100%{{transform:translate(-70px,35px) scale(.9)}}}}
@keyframes tw{{from{{opacity:.1}}to{{opacity:.9}}}}
@keyframes blink{{50%{{opacity:0}}}}
@keyframes pulse{{0%{{transform:scale(1);opacity:.7}}100%{{transform:scale(3.2);opacity:0}}}}
@keyframes spin{{to{{transform:rotate(360deg)}}}}
@keyframes up{{from{{opacity:0;transform:translateY(14px)}}to{{opacity:1;transform:none}}}}
@media (prefers-reduced-motion:reduce){{*{{animation:none!important}}}}
"""


def svg(w, h, body, label, css=""):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" '
            f'role="img" aria-label="{esc(label)}"><style>{BASE_CSS}{css}</style>{body}</svg>')


_uid = [0]


def card(x, y, w, h, blobs, inner="", rx=26, base="#0b0d12"):
    """A rounded dark card with blurred, drifting aurora blobs behind its content."""
    _uid[0] += 1
    i = _uid[0]
    b = "".join(
        f'<circle class="{"drift" if k % 2 == 0 else "drift2"}" style="animation-delay:-{k*3}s" '
        f'cx="{cx}" cy="{cy}" r="{r}" fill="{c}"/>'
        for k, (cx, cy, r, c) in enumerate(blobs))
    return (f'<defs><clipPath id="c{i}"><rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}"/></clipPath>'
            f'<filter id="f{i}" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="55"/></filter>'
            f'<radialGradient id="v{i}" cx=".5" cy=".5" r=".75"><stop offset=".55" stop-color="#000" stop-opacity="0"/>'
            f'<stop offset="1" stop-color="#000" stop-opacity=".55"/></radialGradient></defs>'
            f'<g clip-path="url(#c{i})"><rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{base}"/>'
            f'<g filter="url(#f{i})" opacity=".55">{b}</g>'
            f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="url(#v{i})"/>'
            f'<g transform="translate({x},{y})">{inner}</g></g>'
            f'<rect x="{x+.5}" y="{y+.5}" width="{w-1}" height="{h-1}" rx="{rx}" fill="none" stroke="#fff" stroke-opacity=".09"/>')


def pill(x, y, text, size=14, dot=None, pad=16, h=34):
    """Glass pill; (x, y) is its left/top. Returns (svg, width)."""
    tw = len(text) * size * MONO_W
    dw = 14 if dot else 0
    w = tw + pad * 2 + dw
    s = (f'<rect x="{x}" y="{y}" width="{w:.1f}" height="{h}" rx="{h/2}" fill="#fff" fill-opacity=".05" '
         f'stroke="#fff" stroke-opacity=".12"/>')
    if dot:
        s += f'<circle cx="{x+pad+3}" cy="{y+h/2}" r="4" fill="{dot}"/>'
    s += (f'<text class="m" x="{x+pad+dw}" y="{y+h/2+size*.36:.1f}" font-size="{size}" fill="#c9d1d9">'
          f'{esc(text)}</text>')
    return s, w


def pill_row(cx, y, items, size=14, gap=10, h=34):
    """Centred row of pills. items: list of str or (str, dotcolor)."""
    items = [(t, None) if isinstance(t, str) else t for t in items]
    widths = [len(t) * size * MONO_W + 32 + (14 if d else 0) for t, d in items]
    x = cx - (sum(widths) + gap * (len(items) - 1)) / 2
    out = ""
    for t, d in items:
        s, w = pill(x, y, t, size, d, h=h)
        out += s
        x += w + gap
    return out


def stars(w, h, n=26, seed=7):
    import random
    r = random.Random(seed)
    return "".join(
        f'<rect class="tw" x="{r.randint(10, w-10)}" y="{r.randint(10, h-10)}" width="2" height="2" fill="#fff" '
        f'style="animation-delay:-{r.random()*3:.1f}s"/>' for _ in range(n))


def write(name, content):
    with open(os.path.join(OUT, name), "w") as f:
        f.write(content)
    print("wrote", name, len(content), "bytes")


VIOLET, PINK, CYAN, GREEN, AMBER, BLUE, RED = "#7c3aed", "#db2777", "#0891b2", "#16a34a", "#d97706", "#2563eb", "#dc2626"

# ---------------------------------------------------------------- hero
W, H = 1200, 400
inner = (stars(W, H, 34) +
         f'<circle class="spin" cx="600" cy="175" r="150" fill="none" stroke="#fff" stroke-opacity=".07" stroke-dasharray="2 10"/>'
         f'<circle cx="600" cy="175" r="210" fill="none" stroke="#fff" stroke-opacity=".04"/>'
         f'<g class="up"><text class="s" x="600" y="198" text-anchor="middle" font-size="96" font-weight="700" '
         f'letter-spacing="-3" fill="#fff">kabir mathur</text></g>'
         f'<g class="up" style="animation-delay:.25s"><text class="m" x="600" y="244" text-anchor="middle" font-size="15" '
         f'letter-spacing="9" fill="#9aa4b2">SEE · HEAR · BUILD</text></g>'
         f'<g class="up" style="animation-delay:.5s">'
         + pill_row(600, 282, ["computer vision", "multimodal ai", "on-device rag", "full-stack"], 13, 12, 32) + '</g>')
write("hero.svg", svg(W, H, card(0, 0, W, H, [(180, 60, 170, VIOLET), (1020, 360, 190, AMBER), (640, 200, 130, CYAN), (420, 380, 120, PINK)], inner),
                      "kabir mathur — AI/ML engineer: computer vision, multimodal AI, on-device RAG, full-stack"))

# ---------------------------------------------------------------- bento (about / now / where)
W, H = 1200, 400
about = (f'<text class="lbl" x="44" y="56">ABOUT</text>'
         f'<text class="s" x="44" y="132" font-size="48" font-weight="700" letter-spacing="-1.5" fill="#fff">Teaching machines</text>'
         f'<text class="s" x="44" y="188" font-size="48" font-weight="700" letter-spacing="-1.5" fill="#fff">to see and hear.</text>'
         f'<text class="s" x="44" y="242" font-size="17" fill="#9aa4b2">AI that works outside the notebook — on live cameras,</text>'
         f'<text class="s" x="44" y="268" font-size="17" fill="#9aa4b2">on microphones, offline on an iPad — shipped full-stack.</text>'
         f'<text class="m" x="44" y="346" font-size="15" fill="#7ee787">&gt; open to collaborations</text>'
         f'<rect class="blink" x="{44 + 24*15*MONO_W + 4:.0f}" y="333" width="9" height="17" fill="#7ee787"/>')
now = (f'<text class="lbl" x="32" y="48">NOW</text>'
       f'<circle class="pulse" cx="356" cy="44" r="5" fill="#3fb950"/><circle cx="356" cy="44" r="5" fill="#3fb950"/>'
       f'<text class="s" x="32" y="104" font-size="26" font-weight="700" fill="#fff">Research engineer</text>'
       f'<text class="s" x="32" y="136" font-size="16" fill="#9aa4b2">Multimodal AI · Larsen &amp; Toubro</text>'
       f'<text class="m" x="32" y="166" font-size="13" fill="#7d8590">drones + on-device rag</text>')
where = (f'<text class="lbl" x="32" y="48">BASED IN</text>'
         f'<text class="s" x="32" y="104" font-size="26" font-weight="700" fill="#fff">Mumbai, India</text>'
         f'<text class="s" x="32" y="136" font-size="16" fill="#9aa4b2">CSE (Data Science) · DJSCE \'27</text>'
         f'<text class="m" x="32" y="166" font-size="13" fill="#7d8590">gpa 8.65 · honours in fin. computing</text>')
body = (card(0, 0, 780, H, [(120, 380, 170, PINK), (640, 60, 150, VIOLET), (400, 200, 90, RED)], about) +
        card(800, 0, 400, 190, [(380, 20, 120, GREEN), (40, 200, 90, CYAN)], now) +
        card(800, 210, 400, 190, [(60, 30, 110, BLUE), (380, 190, 110, VIOLET)], where))
write("bento.svg", svg(W, H, body, "About: teaching machines to see and hear. Now: multimodal AI research engineer at L&T. Based in Mumbai, CSE at DJSCE 2027."))

# ---------------------------------------------------------------- section labels
def label(name, num, text):
    W, H = 1200, 64
    tw = len(text) * 13 * MONO_W + (len(text) - 1) * 5
    x0 = 0 + 40
    body = (f'<text class="lbl" x="0" y="38" fill="#7d8590">{num}</text>'
            f'<text class="lbl" x="{x0}" y="38" style="fill:#e6edf3">{text}</text>'
            f'<line x1="{x0 + tw + 24:.0f}" y1="33" x2="{W}" y2="33" stroke="#fff" stroke-opacity=".1"/>'
            f'<circle cx="{x0 + tw + 24:.0f}" cy="33" r="3" fill="#7ee787" class="tw"/>')
    write(name, svg(W, H, body, text.title()))


label("l-work.svg", "01", "SELECTED WORK")
label("l-journey.svg", "02", "JOURNEY")
label("l-stack.svg", "03", "STACK")
label("l-awards.svg", "04", "RECOGNITION")
label("l-certs.svg", "05", "CERTIFICATES")
label("l-activity.svg", "06", "ACTIVITY")

# ---------------------------------------------------------------- featured projects
def flow(x, y, steps, w, color):
    """Pipeline of mono steps joined by a line with a travelling light."""
    n = len(steps)
    seg = w / (n - 1)
    pid = f"p{_uid[0]}{len(steps)}{x}"
    out = (f'<line x1="{x}" y1="{y}" x2="{x+w}" y2="{y}" stroke="#fff" stroke-opacity=".15"/>'
           f'<circle r="4" fill="{color}"><animateMotion dur="3.2s" repeatCount="indefinite" path="M{x},{y} H{x+w}"/></circle>'
           f'<circle r="12" fill="{color}" opacity=".25"><animateMotion dur="3.2s" repeatCount="indefinite" path="M{x},{y} H{x+w}"/></circle>')
    for k, s in enumerate(steps):
        cx = x + k * seg
        anchor = "start" if k == 0 else "end" if k == n - 1 else "middle"
        out += (f'<circle cx="{cx:.0f}" cy="{y}" r="4" fill="#0b0d12" stroke="{color}" stroke-width="2"/>'
                f'<text class="m" x="{cx:.0f}" y="{y+28}" text-anchor="{anchor}" font-size="12" fill="#9aa4b2">{esc(s)}</text>')
    return out


def featured(name, idx, title, tagline, metrics, steps, tags, color, blobs):
    W, H = 600, 470
    m = "".join(
        f'<text class="s" x="{36 + k*180}" y="236" font-size="34" font-weight="700" fill="#fff" letter-spacing="-1">{esc(v)}</text>'
        f'<text class="s" x="{36 + k*180}" y="262" font-size="14" fill="#9aa4b2">{esc(lab)}</text>'
        for k, (v, lab) in enumerate(metrics))
    tagx = 36
    tg = ""
    for t in tags:
        s, w = pill(tagx, 398, t, 12, h=28, pad=12)
        tg += s
        tagx += w + 8
    inner = (f'<text class="lbl" x="36" y="54">FEATURED · {idx}</text>'
             f'<text class="m" x="{W-36}" y="56" text-anchor="end" font-size="20" fill="#e6edf3">↗</text>'
             f'<text class="s" x="36" y="120" font-size="44" font-weight="700" letter-spacing="-1.5" fill="#fff">{esc(title)}</text>'
             f'<text class="s" x="36" y="156" font-size="17" fill="#c9d1d9">{esc(tagline)}</text>'
             + m + flow(42, 320, steps, W - 84, color) + tg)
    write(name, svg(W, H, card(0, 0, W, H, blobs, inner), f"{title}: {tagline}"))


featured("p-shelfsight.svg", "01", "ShelfSight", "Point a camera at a bookshelf, get a priced listing.",
         [("7 / 8", "stacked titles read"), ("27s→4s", "price lookup"), ("~19s", "scan to listing")],
         ["scan", "detect", "read spines", "price", "list"], ["yolo-world", "clip", "paddleocr", "fastapi", "next.js"], AMBER,
         [(520, 40, 150, AMBER), (60, 470, 160, PINK), (300, 260, 80, RED)])
featured("p-safeops.svg", "02", "SafeOps", "Spots missing safety gear and raises the alarm.",
         [("30k+", "training images"), ("81%", "precision"), ("0.724", "mAP")],
         ["camera", "yolov11", "violation", "n8n flow", "alert"], ["yolov11", "n8n", "flutter", "three.js"], GREEN,
         [(520, 40, 150, GREEN), (60, 470, 160, CYAN), (300, 260, 80, BLUE)])


def small(name, title, line1, line2, stat, statlab, tags, blobs, link_hint="repo"):
    W, H = 600, 250
    tagx, tg = 32, ""
    for t in tags:
        s, w = pill(tagx, 190, t, 12, h=26, pad=11)
        tg += s
        tagx += w + 8
    inner = (f'<text class="s" x="32" y="66" font-size="28" font-weight="700" letter-spacing="-.8" fill="#fff">{esc(title)}</text>'
             f'<text class="m" x="{W-32}" y="62" text-anchor="end" font-size="17" fill="#e6edf3">↗</text>'
             f'<text class="s" x="32" y="104" font-size="15" fill="#c9d1d9">{esc(line1)}</text>'
             f'<text class="s" x="32" y="128" font-size="15" fill="#9aa4b2">{esc(line2)}</text>'
             f'<text class="s" x="{W-32}" y="212" text-anchor="end" font-size="30" font-weight="700" fill="#fff">{esc(stat)}</text>'
             f'<text class="m" x="{W-32}" y="168" text-anchor="end" font-size="11" letter-spacing="2" fill="#7d8590">{esc(statlab)}</text>'
             + tg)
    write(name, svg(W, H, card(0, 0, W, H, blobs, inner, rx=22), f"{title}: {line1} {line2}"))


small("p-cuas.svg", "Multimodal C-UAS", "Tells drones from birds by sound and sight:", "harmonic CRNN + YOLO11s ensemble + ViT.",
      "audio+vision", "FUSION", ["pytorch", "crnn", "yolo11", "vit"], [(560, 30, 120, BLUE), (40, 250, 110, VIOLET)])
small("p-tabrag.svg", "TabRAG", "Offline RAG on an iPad: SwiftUI, llama.cpp,", "Qwen2.5-1.5B, FAISS + BM25 fused with RRF.",
      "100% local", "ON-DEVICE", ["swiftui", "llama.cpp", "faiss", "bm25"], [(560, 30, 120, CYAN), (40, 250, 110, GREEN)])
small("p-perry.svg", "Perry", "Web security scanner: static analysis + headless", "Chromium crawl, every finding re-validated.",
      "12", "VULN CLASSES", ["fastapi", "playwright", "react", "aws"], [(560, 30, 120, RED), (40, 250, 110, AMBER)])
small("p-chainpay.svg", "ChainPay", "Payment ledger where every transaction is", "signed and chained: RSA, SHA-256, proof-of-work.",
      "tamper-proof", "AUDIT TRAIL", ["java", "spring boot", "react", "docker"], [(560, 30, 120, PINK), (40, 250, 110, BLUE)])

# ---------------------------------------------------------------- journey
W, H = 1200, 260
stops = [("JUN 2025", "K2S2 Digistrat", "AI/ML intern", "face anti-spoofing"),
         ("SEP 2025", "Meera AI", "Founding AI engineer", "smart glasses"),
         ("JUL 2026", "Larsen & Toubro", "Research engineer", "drones + on-device rag")]
x0, x1, ly = 90, 1110, 92
j = (f'<defs><linearGradient id="jl" x1="0" x2="1"><stop stop-color="{VIOLET}"/><stop offset=".5" stop-color="{PINK}"/>'
     f'<stop offset="1" stop-color="#3fb950"/></linearGradient></defs>'
     f'<line x1="{x0}" y1="{ly}" x2="{x1}" y2="{ly}" stroke="url(#jl)" stroke-width="2" stroke-opacity=".6"/>'
     f'<circle r="5" fill="#fff"><animateMotion dur="5s" repeatCount="indefinite" path="M{x0},{ly} H{x1}"/></circle>')
for k, (d, org, role, what) in enumerate(stops):
    cx = x0 + k * (x1 - x0) / 2
    anchor = ["start", "middle", "end"][k]
    tx = cx
    last = k == len(stops) - 1
    col = "#3fb950" if last else "#e6edf3"
    j += (f'<circle cx="{cx}" cy="{ly}" r="9" fill="#0b0d12" stroke="{col}" stroke-width="2"/>'
          + (f'<circle class="pulse" cx="{cx}" cy="{ly}" r="6" fill="{col}"/><circle cx="{cx}" cy="{ly}" r="5" fill="{col}"/>' if last else '')
          + f'<text class="m" x="{tx}" y="{ly-28}" text-anchor="{anchor}" font-size="12" letter-spacing="3" fill="{"#7ee787" if last else "#7d8590"}">{d}{" · NOW" if last else ""}</text>'
          f'<text class="s" x="{tx}" y="{ly+48}" text-anchor="{anchor}" font-size="22" font-weight="700" fill="#fff">{esc(org)}</text>'
          f'<text class="s" x="{tx}" y="{ly+74}" text-anchor="{anchor}" font-size="15" fill="#c9d1d9">{esc(role)}</text>'
          f'<text class="m" x="{tx}" y="{ly+100}" text-anchor="{anchor}" font-size="12" fill="#7d8590">{esc(what)}</text>')
write("journey.svg", svg(W, H, card(0, 0, W, H, [(150, 40, 150, VIOLET), (1050, 230, 150, GREEN), (600, 120, 100, PINK)], f'<g transform="translate(0,20)">{j}</g>'),
                         "Journey: Jun 2025 AI/ML intern at K2S2 Digistrat; Sep 2025 founding AI engineer at Meera AI; Jul 2026 research engineer at L&T"))

# ---------------------------------------------------------------- stack
W, H = 1200, 370
rows = [("LANGUAGES", [("python", "#3776AB"), ("java", "#E76F00"), ("c", "#A8B9CC"), ("sql", "#4479A1")]),
        ("ML", [("pytorch", "#EE4C2C"), ("tensorflow", "#FF6F00"), ("hugging face", "#FFD21E"), ("opencv", "#5C3EE8"),
                ("yolo", "#00FFFF"), ("faiss", "#0467DF"), ("llama.cpp", "#ffffff"), ("pinecone", "#1C17FF")]),
        ("WEB", [("fastapi", "#009688"), ("flask", "#aaaaaa"), ("spring boot", "#6DB33F"), ("react", "#61DAFB"), ("next.js", "#ffffff")]),
        ("DATA", [("docker", "#2496ED"), ("aws", "#FF9900"), ("kafka", "#bbbbbb"), ("airflow", "#017CEE"), ("pyspark", "#E25A1C"),
                  ("postgresql", "#4169E1"), ("mongodb", "#47A248"), ("firebase", "#FFCA28")])]
st = f'<text class="lbl" x="600" y="56" text-anchor="middle">TOOLBOX</text>'
for k, (_, items) in enumerate(rows):
    st += f'<g class="up" style="animation-delay:{k*.2}s">' + pill_row(600, 92 + k * 58, items, 14, 12, 38) + '</g>'
write("stack.svg", svg(W, H, card(0, 0, W, H, [(200, 280, 160, BLUE), (1000, 40, 160, VIOLET), (600, 150, 90, CYAN)], st),
                       "Stack: Python, Java, C, SQL, Spring Boot, React, Next.js, PyTorch, TensorFlow, Hugging Face, OpenCV, YOLO, FAISS, llama.cpp, Pinecone, FastAPI, Flask, Docker, AWS, Kafka, Airflow, PySpark, PostgreSQL, MongoDB, Firebase"))

# ---------------------------------------------------------------- awards
W, H = 1200, 220
aw = [("SIH 2024", "Grand Finalist", "smart india hackathon", AMBER),
      ("Coders Arena '25", "Finalist", "the battle of algorithms", PINK),
      ("Amazon ML", "Summer School", "amazon", CYAN)]
body = ""
for k, (t, s, sub, c) in enumerate(aw):
    x = k * 406
    inner = (f'<circle cx="44" cy="52" r="14" fill="{c}" fill-opacity=".18" stroke="{c}" stroke-opacity=".6"/>'
             f'<path d="M37 52 l5 5 l9 -10" fill="none" stroke="{c}" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"/>'
             f'<text class="s" x="30" y="122" font-size="26" font-weight="700" letter-spacing="-.5" fill="#fff">{esc(t)}</text>'
             f'<text class="s" x="30" y="152" font-size="16" fill="#c9d1d9">{esc(s)}</text>'
             f'<text class="m" x="30" y="182" font-size="12" fill="#7d8590">{esc(sub)}</text>')
    body += card(x, 0, 388, H, [(340, 20, 110, c), (40, 220, 80, VIOLET)], inner, rx=22)
write("awards.svg", svg(W, H, body, "Recognition: SIH 2024 Grand Finalist, Coders Arena 2025 Finalist, Amazon ML Summer School"))

# ---------------------------------------------------------------- certificates
W, H = 1200, 240
certs = [("AMAZON WEB SERVICES", ["AWS Machine", "Learning"], AMBER),
         ("AMAZON WEB SERVICES", ["AWS Cloud"], BLUE),
         ("MICROSOFT · COURSERA", ["Generative AI for", "Data Science"], CYAN),
         ("AMAZON", ["Amazon ML", "Summer School"], VIOLET)]
body = ""
for k, (issuer, lines, c) in enumerate(certs):
    x, w = k * 304, 288
    title = "".join(f'<text class="s" x="26" y="{132 + n*30}" font-size="23" font-weight="700" letter-spacing="-.5" fill="#fff">{esc(t)}</text>'
                    for n, t in enumerate(lines))
    inner = (f'<circle class="spin" cx="44" cy="54" r="19" fill="none" stroke="{c}" stroke-opacity=".7" stroke-dasharray="3 4"/>'
             f'<circle cx="44" cy="54" r="12" fill="{c}" fill-opacity=".2"/>'
             f'<path d="M44 47 l2.1 4.3 4.7.7 -3.4 3.3 .8 4.7 -4.2-2.2 -4.2 2.2 .8-4.7 -3.4-3.3 4.7-.7z" fill="{c}"/>'
             f'<text class="m" x="{w-26}" y="58" text-anchor="end" font-size="16" fill="#e6edf3">↗</text>'
             f'<text class="m" x="26" y="98" font-size="11" letter-spacing="2.5" fill="#7d8590">{esc(issuer)}</text>'
             + title +
             f'<line x1="26" y1="{H-46}" x2="{w-26}" y2="{H-46}" stroke="#fff" stroke-opacity=".08"/>'
             f'<text class="m" x="26" y="{H-22}" font-size="12" fill="{c}">● certified</text>')
    body += card(x, 0, w, H, [(w - 30, 10, 100, c), (20, H, 80, PINK)], inner, rx=22)
write("certs.svg", svg(W, H, body, "Certificates: AWS Machine Learning, AWS Cloud, Generative AI for Data Science (Microsoft, Coursera), Amazon ML Summer School"))

# ---------------------------------------------------------------- link buttons (each its own image so each is clickable)
ICONS = {
    # simple, hand-drawn glyphs in a 20x20 box
    "github": '<path d="M10 1.5a8.5 8.5 0 0 0-2.7 16.6c.4.1.6-.2.6-.4v-1.5c-2.4.5-2.9-1-2.9-1-.4-1-1-1.3-1-1.3-.8-.5.1-.5.1-.5.9.1 1.3.9 1.3.9.8 1.3 2 1 2.5.7.1-.6.3-1 .6-1.2-1.9-.2-3.9-1-3.9-4.2 0-.9.3-1.7.9-2.3-.1-.2-.4-1.1.1-2.3 0 0 .7-.2 2.3.9a8 8 0 0 1 4.2 0c1.6-1.1 2.3-.9 2.3-.9.5 1.2.2 2.1.1 2.3.6.6.9 1.4.9 2.3 0 3.3-2 4-3.9 4.2.3.3.6.8.6 1.6v2.4c0 .2.2.5.6.4A8.5 8.5 0 0 0 10 1.5z" fill="#fff"/>',
    "linkedin": '<rect x="2" y="2" width="16" height="16" rx="3" fill="#0A66C2"/><rect x="5" y="8" width="2.2" height="7" fill="#fff"/><circle cx="6.1" cy="5.6" r="1.3" fill="#fff"/><path d="M9 8h2.1v1c.4-.7 1.2-1.2 2.3-1.2 1.8 0 2.4 1.1 2.4 2.9V15h-2.2v-3.8c0-.9-.2-1.6-1-1.6s-1.3.6-1.3 1.6V15H9z" fill="#fff"/>',
    "portfolio": '<circle cx="10" cy="10" r="7.5" fill="none" stroke="#a78bfa" stroke-width="1.6"/><ellipse cx="10" cy="10" rx="3.2" ry="7.5" fill="none" stroke="#a78bfa" stroke-width="1.4"/><line x1="2.5" y1="10" x2="17.5" y2="10" stroke="#a78bfa" stroke-width="1.4"/>',
    "email": '<rect x="2" y="4" width="16" height="12" rx="2.5" fill="none" stroke="#f87171" stroke-width="1.6"/><path d="M3 6l7 5 7-5" fill="none" stroke="#f87171" stroke-width="1.6" stroke-linejoin="round"/>',
}
for key, text, glow in [("github", "GitHub", "#ffffff"), ("linkedin", "LinkedIn", "#0A66C2"),
                        ("portfolio", "Portfolio", "#7c3aed"), ("email", "Email", "#ef4444")]:
    tw = len(text) * 15 * 0.56
    W, H = int(tw + 84), 52
    body = (f'<defs><linearGradient id="bg" x1="0" x2="1"><stop stop-color="#16181d"/><stop offset="1" stop-color="#0b0d12"/></linearGradient>'
            f'<linearGradient id="bd" x1="0" x2="1"><stop stop-color="{glow}" stop-opacity=".7"/><stop offset=".5" stop-color="#fff" stop-opacity=".1"/>'
            f'<stop offset="1" stop-color="{glow}" stop-opacity=".5"/></linearGradient></defs>'
            f'<rect x="1" y="1" width="{W-2}" height="{H-2}" rx="{(H-2)/2}" fill="url(#bg)" stroke="url(#bd)" stroke-width="1.5"/>'
            f'<g transform="translate(20,16)">{ICONS[key]}</g>'
            f'<text class="s" x="50" y="31.5" font-size="15" font-weight="600" fill="#fff">{text}</text>')
    write(f"btn-{key}.svg", svg(W, H, body, text))
