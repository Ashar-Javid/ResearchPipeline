"""drawiofig: generate publication diagrams as draw.io (mxGraph) XML from Python, export vector PDF.

    import drawiofig as D
    D.init(width_mm=88.9, height_mm=70)        # single column (3.5 in)
    D.panel(...); D.box(...); D.text(...); D.img("llm", ...); D.arrow([...])
    D.save("fig.drawio", export=("pdf", "png"))

Coordinates are millimetres of the printed figure with the origin at the BOTTOM-LEFT (y up).
Fonts are given in points at print size (Times New Roman by default). Icons are self-made SVGs
(no third-party artwork); every icon is also written to S:/Research/FigureLibrary/icons_svg.
"""
import base64
import math
import os
import subprocess
from xml.sax.saxutils import escape

ICON_DIR = "S:/Research/FigureLibrary/icons_svg"
DRAWIO = r"C:\Users\PMLS\AppData\Local\Programs\draw.io\draw.io.exe"
PDF_FIX = 0.75 / 0.718              # draw.io PDF export writes ~0.718 pt per px (not 0.75): scale up so PDFs print at true size
K = 96 / 25.4 * PDF_FIX             # px per mm
FONT = "Times New Roman"
INK, GREY = "#111111", "#555555"
_W, _H = 181.8, 110.0
cells, _n = [], [1]


def init(width_mm, height_mm, font="Times New Roman"):
    global _W, _H, FONT
    _W, _H, FONT = width_mm, height_mm, font
    cells.clear()
    _n[0] = 1


def PX(pt):
    return round(pt * 96 / 72 * PDF_FIX, 2)


def mix(c, t, a):
    c = [int(c[i:i + 2], 16) for i in (1, 3, 5)]
    t = [int(t[i:i + 2], 16) for i in (1, 3, 5)]
    return "#" + "".join(f"{int(round(a * x + (1 - a) * y)):02x}" for x, y in zip(c, t))


# ------------------------------------------------------------------ icons (self-made SVG)
def svg(body, w=100, h=100):
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}">{body}</svg>'


def icon_drone(c="#3463c4"):
    b = '<g stroke="#222" stroke-width="5" stroke-linecap="round">'
    b += '<line x1="24" y1="24" x2="76" y2="76"/><line x1="76" y1="24" x2="24" y2="76"/></g>'
    for x, y in ((22, 22), (78, 22), (22, 78), (78, 78)):
        b += f'<circle cx="{x}" cy="{y}" r="17" fill="#fff" stroke="#222" stroke-width="4"/>'
        b += f'<line x1="{x-11}" y1="{y}" x2="{x+11}" y2="{y}" stroke="#222" stroke-width="3" stroke-linecap="round"/>'
    b += f'<rect x="36" y="36" width="28" height="28" rx="8" fill="{c}" stroke="#222" stroke-width="4"/>'
    return svg(b)


def icon_nn(c="#222222", layers=(3, 4, 3), node="#ffffff"):
    xs = [16 + i * (68 / (len(layers) - 1)) for i in range(len(layers))]
    pts = [[(x, 50 + (j - (n - 1) / 2) * (72 / max(max(layers) - 1, 1))) for j in range(n)] for x, n in zip(xs, layers)]
    b = ""
    for a, bb in zip(pts, pts[1:]):
        for p in a:
            for q in bb:
                b += f'<line x1="{p[0]:.1f}" y1="{p[1]:.1f}" x2="{q[0]:.1f}" y2="{q[1]:.1f}" stroke="{c}" stroke-width="2.6" opacity="0.75"/>'
    for layer in pts:
        for x, y in layer:
            b += f'<circle cx="{x:.1f}" cy="{y:.1f}" r="8.5" fill="{node}" stroke="{c}" stroke-width="4"/>'
    return svg(b)


def icon_gear(c="#555555"):
    pts = []
    for i in range(8):
        a0 = 2 * math.pi * i / 8
        for da, r in ((-0.20, 34), (-0.12, 44), (0.12, 44), (0.20, 34)):
            a = a0 + da * 2
            pts.append(f"{50 + r * math.cos(a):.1f},{50 + r * math.sin(a):.1f}")
    return svg(f'<polygon points="{" ".join(pts)}" fill="{c}"/><circle cx="50" cy="50" r="14" fill="#fff"/>')


def icon_shield(c="#7b4fa0"):
    return svg(f'<path d="M50 4 L90 18 V50 C90 76 72 91 50 98 C28 91 10 76 10 50 V18 Z" fill="{c}"/>'
               '<polyline points="30,52 44,66 71,36" fill="none" stroke="#fff" stroke-width="10" stroke-linecap="round" stroke-linejoin="round"/>')


PERSON = ('<circle cx="50" cy="26" r="17" fill="{c}" stroke="{s}" stroke-width="3"/>'
          '<path d="M14 94 V78 C14 58 30 50 50 50 C70 50 86 58 86 78 V94 Z" fill="{c}" stroke="{s}" stroke-width="3"/>')


def icon_person(c="#3463c4"):
    return svg(PERSON.format(c=c, s=c))


def icon_person_phone(c="#3463c4"):
    return svg(PERSON.format(c=c, s=c) + '<rect x="58" y="54" width="20" height="32" rx="4" fill="#222" stroke="#fff" stroke-width="3"/>'
               '<rect x="62" y="59" width="12" height="20" fill="#9fd0ff"/>')


def icon_users(c="#3463c4"):
    side = lambda x: f'<g transform="translate({x} 22) scale(0.78)" opacity="0.7">{PERSON.format(c=c, s="#fff")}</g>'
    return svg(side(-4) + side(100) + f'<g transform="translate(46 0)">{PERSON.format(c=c, s="#fff")}</g>', 192, 100)


def icon_operator(c="#3463c4", bubble="#ffffff"):
    """Person with a speech bubble (natural-language intent)."""
    b = f'<g transform="translate(0 40) scale(0.6)">{PERSON.format(c=c, s=c)}</g>'
    b += (f'<path d="M44 6 H94 a6 6 0 0 1 6 6 V40 a6 6 0 0 1 -6 6 H62 L50 58 L52 46 H44 a6 6 0 0 1 -6 -6 V12 a6 6 0 0 1 6 -6 Z" '
          f'fill="{bubble}" stroke="#333" stroke-width="3"/>')
    for k, w in enumerate((40, 32, 24)):
        b += f'<line x1="47" y1="{16 + k * 10}" x2="{47 + w}" y2="{16 + k * 10}" stroke="#666" stroke-width="4" stroke-linecap="round"/>'
    return svg(b, 104, 100)


def icon_llm(c="#e07b1a"):
    """Language-model chip: chip body with pins and a speech glyph (brand-neutral)."""
    b = ""
    for k in range(4):
        y = 26 + k * 16
        b += f'<line x1="6" y1="{y}" x2="20" y2="{y}" stroke="#555" stroke-width="5"/><line x1="80" y1="{y}" x2="94" y2="{y}" stroke="#555" stroke-width="5"/>'
        b += f'<line x1="{y}" y1="6" x2="{y}" y2="20" stroke="#555" stroke-width="5"/><line x1="{y}" y1="80" x2="{y}" y2="94" stroke="#555" stroke-width="5"/>'
    b += f'<rect x="18" y="18" width="64" height="64" rx="10" fill="{c}" stroke="#333" stroke-width="4"/>'
    b += ('<path d="M32 34 H68 a5 5 0 0 1 5 5 V58 a5 5 0 0 1 -5 5 H48 L38 71 L40 63 H32 a5 5 0 0 1 -5 -5 V39 a5 5 0 0 1 5 -5 Z" fill="#fff"/>'
          '<circle cx="40" cy="48.5" r="4" fill="#333"/><circle cx="50" cy="48.5" r="4" fill="#333"/><circle cx="60" cy="48.5" r="4" fill="#333"/>')
    return svg(b)


def icon_database(c="#2f9a68"):
    b = ""
    for k, y in enumerate((62, 40, 18)):
        b += (f'<path d="M14 {y} v18 c0 9 72 9 72 0 v-18" fill="{c}" stroke="#333" stroke-width="3.5"/>'
              f'<ellipse cx="50" cy="{y}" rx="36" ry="9" fill="{mix(c, "#ffffff", 0.6)}" stroke="#333" stroke-width="3.5"/>')
    return svg(b)


def icon_bs_tower(c="#c0392b"):
    b = f'<g stroke="{c}" stroke-width="5" fill="none" stroke-linecap="round">'
    b += '<line x1="30" y1="96" x2="46" y2="20"/><line x1="70" y1="96" x2="54" y2="20"/>'
    for y0, y1 in ((88, 70), (70, 52), (52, 34)):
        xl0, xl1 = 30 + (96 - y0) * 16 / 76, 30 + (96 - y1) * 16 / 76
        b += f'<line x1="{xl0:.1f}" y1="{y0}" x2="{100 - xl1:.1f}" y2="{y1}"/><line x1="{100 - xl0:.1f}" y1="{y0}" x2="{xl1:.1f}" y2="{y1}"/>'
    b += '</g><rect x="40" y="8" width="7" height="22" rx="2" fill="#666"/><rect x="53" y="8" width="7" height="22" rx="2" fill="#666"/>'
    for r in (14, 24):
        b += (f'<path d="M{50 - r} {14 - r * 0.2} A{r} {r} 0 0 1 {50 - r} {14 + r * 0.9}" fill="none" stroke="#3463c4" stroke-width="4"/>'
              f'<path d="M{50 + r} {14 - r * 0.2} A{r} {r} 0 0 0 {50 + r} {14 + r * 0.9}" fill="none" stroke="#3463c4" stroke-width="4"/>')
    return svg(b)


def icon_clock(c="#333333"):
    return svg(f'<circle cx="50" cy="50" r="40" fill="#fff" stroke="{c}" stroke-width="8"/>'
               f'<polyline points="50,24 50,50 68,60" fill="none" stroke="{c}" stroke-width="8" stroke-linecap="round" stroke-linejoin="round"/>')


def icon_waves(c="#555555"):
    b = f'<circle cx="18" cy="50" r="8" fill="{c}"/>'
    a = math.radians(42)
    for r in (22, 40, 58):
        b += (f'<path d="M{18 + r * math.cos(a):.1f} {50 - r * math.sin(a):.1f} A{r} {r} 0 0 1 {18 + r * math.cos(a):.1f} '
              f'{50 + r * math.sin(a):.1f}" fill="none" stroke="{c}" stroke-width="7" stroke-linecap="round"/>')
    return svg(b)


def icon_graph(c="#7b4fa0"):
    nodes = [(20, 24), (74, 14), (86, 66), (40, 84), (50, 48)]
    edges = [(0, 1), (1, 2), (2, 3), (3, 0), (0, 4), (4, 2), (1, 4)]
    b = "".join(f'<line x1="{nodes[i][0]}" y1="{nodes[i][1]}" x2="{nodes[j][0]}" y2="{nodes[j][1]}" stroke="{c}" stroke-width="5"/>' for i, j in edges)
    b += "".join(f'<circle cx="{x}" cy="{y}" r="11" fill="#fff" stroke="{c}" stroke-width="6"/>' for x, y in nodes)
    return svg(b)


def icon_json(c="#555555"):
    return svg(f'<path d="M20 6 H64 L82 24 V94 H20 Z" fill="#fff" stroke="{c}" stroke-width="5"/><path d="M64 6 V24 H82" fill="none" stroke="{c}" stroke-width="5"/>'
               f'<text x="51" y="68" font-family="monospace" font-size="30" font-weight="bold" text-anchor="middle" fill="{c}">{{}}</text>')


ICONS = {}
URI = {}


def register(name, svg_text, write=True):
    ICONS[name] = svg_text
    URI[name] = "data:image/svg+xml," + base64.b64encode(svg_text.encode()).decode()
    if write:
        os.makedirs(ICON_DIR, exist_ok=True)
        with open(os.path.join(ICON_DIR, f"{name}.svg"), "w", encoding="utf-8") as f:
            f.write(svg_text)


for _k, _v in {"drone_blue": icon_drone("#3463c4"), "drone_red": icon_drone("#d1352b"), "nn_dark": icon_nn("#222222"),
               "nn_white": icon_nn("#ffffff", (2, 3, 2)), "nn_critic": icon_nn("#555555", (3, 4, 1)), "gear_rule": icon_gear(),
               "shield_check_purple": icon_shield(), "person_blue": icon_person(), "person_phone_blue": icon_person_phone(),
               "person_phone_red": icon_person_phone("#d1352b"), "users_blue": icon_users(), "operator": icon_operator(),
               "llm_chip": icon_llm(), "database_green": icon_database(), "bs_tower": icon_bs_tower(), "clock": icon_clock(),
               "signal_waves": icon_waves(), "graph_purple": icon_graph(), "json_doc": icon_json()}.items():
    register(_k, _v)


# ------------------------------------------------------------------ mxGraph primitives (mm, origin bottom-left)
def nid():
    _n[0] += 1
    return f"c{_n[0]}"


def add(style, x, y, w, h, value=""):
    cells.append(f'<mxCell id="{nid()}" value="{escape(value, {chr(34): "&quot;"})}" style="{style}" vertex="1" parent="1">'
                 f'<mxGeometry x="{x * K:.2f}" y="{(_H - y - h) * K:.2f}" width="{w * K:.2f}" height="{h * K:.2f}" as="geometry"/></mxCell>')


def dash_style(d):
    return f"dashed=1;dashPattern={d[0] * K:.1f} {d[1] * K:.1f};" if d else ""


def box(x, y, w, h, fill, stroke, r=1.0, sw=0.35, dashed=None, shadow=False):
    st = (f"rounded=1;arcSize={min(50, r / max(1e-6, min(w, h)) * 100):.1f};absoluteArcSize=0;whiteSpace=wrap;html=1;"
          f"fillColor={fill};strokeColor={stroke};strokeWidth={round(sw * K, 2)};shadow={1 if shadow else 0};" + dash_style(dashed))
    add(st, x, y, w, h)


def rect(x, y, w, h, fill, stroke="none", sw=0.25):
    add(f"rounded=0;html=1;fillColor={fill};strokeColor={stroke};strokeWidth={round(sw * K, 2)};", x, y, w, h)


def ellipse(x, y, w, h, fill, stroke="none", sw=0.25, dashed=None):
    add(f"ellipse;html=1;fillColor={fill};strokeColor={stroke};strokeWidth={round(sw * K, 2)};" + dash_style(dashed), x, y, w, h)


def panel(x, y, w, h, fill, head, stroke, hh, r=1.5, sw=0.35, dashed=None):
    """Rounded panel with a tinted header bar of height hh (mm)."""
    box(x, y, w, h, fill, "none", r)
    box(x, y + h - hh, w, hh, head, "none", r)
    rect(x + 0.2, y + h - hh, w - 0.4, hh / 2, head)
    box(x, y, w, h, "none", stroke, r, sw, dashed)


def text(x, y, w, h, html, size=7, align="center", color=INK, valign="middle", plate=False):
    st = (f"text;html=1;whiteSpace=wrap;strokeColor=none;fillColor=none;{'labelBackgroundColor=#ffffff;' if plate else ''}align={align};"
          f"verticalAlign={valign};fontFamily={FONT};fontSize={PX(size)};fontColor={color};spacing=0;")
    add(st, x, y, w, h, html)


def img(name, x, y, w, h):
    add(f"shape=image;html=1;imageAspect=1;aspect=fixed;image={URI[name]};", x, y, w, h)


def arrow(pts, color=INK, w=0.35, dashed=None, head=True, start=False, rounded=1.2, size=3, label=None):
    P = [(a * K, (_H - b) * K) for a, b in pts]
    st = (f"edgeStyle=none;html=1;rounded=1;arcSize={rounded * K:.1f};strokeColor={color};strokeWidth={round(w * K, 2)};"
          f"endArrow={'block' if head else 'none'};endFill=1;endSize={size};startArrow={'block' if start else 'none'};"
          f"startFill=1;startSize={size};" + dash_style(dashed))
    mid = "".join(f'<mxPoint x="{a:.2f}" y="{b:.2f}"/>' for a, b in P[1:-1])
    arr = f'<Array as="points">{mid}</Array>' if mid else ""
    cells.append(f'<mxCell id="{nid()}" style="{st}" edge="1" parent="1"><mxGeometry relative="1" as="geometry">'
                 f'<mxPoint x="{P[0][0]:.2f}" y="{P[0][1]:.2f}" as="sourcePoint"/><mxPoint x="{P[-1][0]:.2f}" y="{P[-1][1]:.2f}" as="targetPoint"/>'
                 f'{arr}</mxGeometry></mxCell>')


def dot(x, y, r, color):
    ellipse(x - r, y - r, 2 * r, 2 * r, color)


def pill(x, y, w, h, html, fill, stroke, size=6.5, color=INK):
    box(x, y, w, h, fill, stroke, r=h / 2, sw=0.25)
    text(x, y, w, h, html, size, color=color)


def badge(x, y, r, num, fill="#3463c4"):
    ellipse(x - r, y - r, 2 * r, 2 * r, fill)
    text(x - r, y - r, 2 * r, 2 * r, f"<b>{num}</b>", 6.5, color="#ffffff")


B = lambda s: f"<b>{s}</b>"
I = lambda s: f"<i>{s}</i>"
SUB = lambda s: f"<sub>{s}</sub>"
SUP = lambda s: f"<sup>{s}</sup>"
BF = lambda s: f'<b style="font-style:normal">{s}</b>'   # bold vector symbol


def save(path, export=("pdf", "png"), png_scale=4, math=True):
    """math=True enables MathJax: write LaTeX inline as \( ... \) inside labels."""
    xml = (f'<mxfile host="drawiofig"><diagram name="fig"><mxGraphModel dx="0" dy="0" grid="0" gridSize="10" guides="1" '
           f'tooltips="1" connect="0" arrows="1" fold="1" page="1" pageScale="1" pageWidth="{_W * K:.0f}" pageHeight="{_H * K:.0f}" '
           f'math="{1 if math else 0}" shadow="0"><root><mxCell id="0"/><mxCell id="1" parent="0"/>' + "".join(cells) +
           '</root></mxGraphModel></diagram></mxfile>')
    with open(path, "w", encoding="utf-8") as f:
        f.write(xml)
    base = os.path.splitext(path)[0]
    for fmt in export:
        args = ["-x", "-f", fmt] + (["--scale", str(png_scale)] if fmt == "png" else []) + ["--crop", "-o", f"{base}.{fmt}", path]
        subprocess.run([DRAWIO, *args], check=True, capture_output=True)
    return path
