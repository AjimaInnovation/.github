#!/usr/bin/env python3
"""Generate the animated SVGs for the AjimaInnovation GitHub organization profile.

Usage: python3 build_org_svgs.py <repo_dir>
Writes <repo_dir>/profile/assets/{light,dark}/*.svg. The README picks one set with
<picture> + prefers-color-scheme, so the page looks native in both GitHub themes.

All SVGs are self-contained: no external fonts or images (GitHub's image proxy blocks
them), system font stacks only, SMIL + CSS animation, and a prefers-reduced-motion
fallback that shows the finished state. All copy comes from ajimainnovation.com.
"""
import os
import sys
from html import escape

ROOT = sys.argv[1] if len(sys.argv) > 1 else "."

# Brand colours, from ajimainnovation.com's CSS: ink #121417, rust accent #a63f1c
# (#e07a52 on dark "ink" sections), amber #E8A317 from the favicon mark.
# ACC = [primary accent, secondary accent, ink/neutral accent].
THEMES = {
    "light": dict(BG="#F6F3EE", PANEL="#FFFFFF", SOFT="#EFEBE4", LINE="#E4E1DB", LINE2="#CBCAC7",
                  TEXT="#121417", MUTED="#5A5F68", DIM="#8A8E95", DOT="#DAD6CF",
                  ACC=["#A63F1C", "#C98A0C", "#121417"], ON_ACC="#FFFFFF"),
    "dark": dict(BG="#121417", PANEL="#1D2025", SOFT="#262A30", LINE="#2A2E34", LINE2="#3A3E45",
                 TEXT="#F6F3EE", MUTED="#B0AFAC", DIM="#7C7F85", DOT="#2C3036",
                 ACC=["#E07A52", "#E8A317", "#D9D7D2"], ON_ACC="#121417"),
}

SANS = "-apple-system, BlinkMacSystemFont, 'Segoe UI', 'Helvetica Neue', Helvetica, Arial, sans-serif"
MONO = "ui-monospace, SFMono-Regular, 'SF Mono', Menlo, Consolas, 'Liberation Mono', monospace"

REDUCED = """
@media (prefers-reduced-motion: reduce) {
  * { animation: none !important; }
  .rm-hide { display: none; }
}"""

FADE = """
.fade { animation: fade .8s ease-out both; }
@keyframes fade { from { opacity: 0; transform: translateY(8px); } to { opacity: 1; transform: none; } }"""

T = {}  # current theme, set in main loop
OUT = ""


def svg(w, h, body, style="", title=""):
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="{escape(title)}">
<title>{escape(title)}</title>
<style>
text {{ font-family: {SANS}; }}
.mono {{ font-family: {MONO}; }}
{FADE}
{style}
{REDUCED}
</style>
{body}
</svg>
"""


def write(name, content):
    with open(os.path.join(OUT, name), "w") as f:
        f.write(content)


def frame(w, h, r=6, dots=True, glow=None, glow2=None):
    glow = glow or T["ACC"][0]
    glow2 = glow2 or T["ACC"][1]
    return f"""<defs>
  <pattern id="dots" width="24" height="24" patternUnits="userSpaceOnUse">
    <circle cx="2" cy="2" r="1.1" fill="{T['DOT']}"/>
  </pattern>
  <radialGradient id="g1" cx="0.9" cy="0.1" r="0.75">
    <stop offset="0" stop-color="{glow}" stop-opacity="0.16"/>
    <stop offset="1" stop-color="{glow}" stop-opacity="0"/>
  </radialGradient>
  <radialGradient id="g2" cx="0.05" cy="1" r="0.7">
    <stop offset="0" stop-color="{glow2}" stop-opacity="0.12"/>
    <stop offset="1" stop-color="{glow2}" stop-opacity="0"/>
  </radialGradient>
  <clipPath id="panel"><rect width="{w}" height="{h}" rx="{r}"/></clipPath>
</defs>
<g clip-path="url(#panel)">
  <rect width="{w}" height="{h}" fill="{T['BG']}"/>
  {f'<rect width="{w}" height="{h}" fill="url(#dots)"/>' if dots else ''}
  <rect width="{w}" height="{h}" fill="url(#g1)"/>
  <rect width="{w}" height="{h}" fill="url(#g2)"/>
</g>
<rect x="0.75" y="0.75" width="{w-1.5}" height="{h-1.5}" rx="{r}" fill="none" stroke="{T['LINE2']}" stroke-width="1.5"/>
"""


def mark(x, y, s, color, bar=None):
    """The Ajima mark from the site logo: a chevron "A" with an accent bar beneath, drawn in.
    Native coordinates are 16..84 x 20..90, so it is scaled into an s x s box."""
    k = s / 92
    bar = bar or T["ACC"][0]
    return (f'<g transform="translate({x - 4*k:.2f} {y - 4*k:.2f}) scale({k:.4f})">'
            f'<path d="M16 68 L50 20 L84 68" fill="none" stroke="{color}" stroke-width="13" stroke-linejoin="miter" pathLength="1" class="draw"/>'
            f'<rect x="33" y="78" width="34" height="12" fill="{bar}" class="fade" style="animation-delay:.6s"/></g>')


LOGO_WORD = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "logo-paths.txt")).read().split("\n---\n")


def logo(x, y, h):
    """Full site logo (mark + "Ajima" wordmark + "INNOVATION"), viewBox 0 0 379 150."""
    k = h / 150
    return (f'<g transform="translate({x} {y}) scale({k:.4f})">'
            f'<g transform="scale(1.5)">{mark(4, 4, 92, T["TEXT"]).split(">", 1)[1].rsplit("</g>", 1)[0]}</g>'
            f'<path class="fade" style="animation-delay:.2s" fill="{T["TEXT"]}" d="{LOGO_WORD[0].strip()}"/>'
            f'<path class="fade" style="animation-delay:.35s" fill="{T["MUTED"]}" d="{LOGO_WORD[1].strip()}"/></g>')


DRAW = """
.draw { stroke-dasharray: 1; animation: draw 1.1s ease-out both; }
@keyframes draw { from { stroke-dashoffset: 1; } to { stroke-dashoffset: 0; } }"""


# ----------------------------------------------------------------------------------
# 1. Hero
# ----------------------------------------------------------------------------------
def hero():
    W, H = 1200, 420
    A = T["ACC"]
    # Right side: a browser window and a phone that build themselves.
    bx, by, bw, bh = 700, 70, 400, 270
    blocks = [
        (bx + 24, by + 58, 220, 16, A[0], 0.6), (bx + 24, by + 84, 160, 10, T["LINE2"], 0.75),
        (bx + 24, by + 102, 190, 10, T["LINE2"], 0.85), (bx + 24, by + 128, 96, 28, A[0], 1.0),
        (bx + 24, by + 178, 110, 66, T["SOFT"], 1.15), (bx + 145, by + 178, 110, 66, T["SOFT"], 1.25),
        (bx + 266, by + 178, 110, 66, T["SOFT"], 1.35),
    ]
    ui = "".join(f'<rect class="fade" x="{x}" y="{y}" width="{w}" height="{h}" rx="3" fill="{c}" style="animation-delay:{d}s"/>' for x, y, w, h, c, d in blocks)
    # tiny chart inside the first card
    chart = f'<polyline points="{bx+34},{by+232} {bx+58},{by+218} {bx+80},{by+224} {bx+104},{by+200} {bx+124},{by+192}" fill="none" stroke="{A[2]}" stroke-width="2.5" stroke-linecap="round" pathLength="1" class="draw" style="animation-delay:1.5s"/>'
    bars = "".join(f'<rect x="{bx+160+i*16}" y="{by+236-hh}" width="9" height="{hh}" rx="2" fill="{A[1]}" class="bar" style="animation-delay:{1.5+0.1*i:.1f}s"/>' for i, hh in enumerate([22, 34, 28, 44, 38]))
    dial = f'<circle cx="{bx+321}" cy="{by+211}" r="20" fill="none" stroke="{T["LINE2"]}" stroke-width="6"/><circle cx="{bx+321}" cy="{by+211}" r="20" fill="none" stroke="{A[2]}" stroke-width="6" stroke-linecap="round" pathLength="1" stroke-dasharray="0.72 1" transform="rotate(-90 {bx+321} {by+211})" class="ring"/>'
    browser = f"""
  <g class="fade" style="animation-delay:.35s">
    <rect x="{bx}" y="{by}" width="{bw}" height="{bh}" rx="4" fill="{T['PANEL']}" stroke="{T['LINE2']}" stroke-width="1.5"/>
    <line x1="{bx}" y1="{by+36}" x2="{bx+bw}" y2="{by+36}" stroke="{T['LINE']}"/>
    <circle cx="{bx+20}" cy="{by+18}" r="5" fill="#FF5F57"/><circle cx="{bx+37}" cy="{by+18}" r="5" fill="#FEBC2E"/><circle cx="{bx+54}" cy="{by+18}" r="5" fill="#28C840"/>
    <rect x="{bx+90}" y="{by+9}" width="{bw-180}" height="18" rx="9" fill="{T['SOFT']}"/>
    <text class="mono" x="{bx+bw/2}" y="{by+22}" font-size="10.5" fill="{T['DIM']}" text-anchor="middle">your-product.com</text>
  </g>
  {ui}{chart}{bars}{dial}"""
    px, py, pw, ph = 1040, 190, 118, 210
    phone = f"""
  <g class="fade" style="animation-delay:.9s">
    <rect x="{px}" y="{py}" width="{pw}" height="{ph}" rx="4" fill="{T['PANEL']}" stroke="{T['TEXT']}" stroke-opacity="0.85" stroke-width="2.5"/>
    <rect x="{px+44}" y="{py+9}" width="30" height="6" rx="3" fill="{T['TEXT']}" opacity="0.8"/>
    <rect x="{px+12}" y="{py+28}" width="94" height="52" rx="8" fill="{A[0]}" opacity="0.9"/>
    <rect x="{px+12}" y="{py+90}" width="70" height="8" rx="4" fill="{T['LINE2']}"/>
    <rect x="{px+12}" y="{py+106}" width="86" height="8" rx="4" fill="{T['LINE2']}"/>
    <rect x="{px+12}" y="{py+126}" width="94" height="30" rx="3" fill="{T['SOFT']}"/>
    <rect x="{px+12}" y="{py+164}" width="94" height="30" rx="4" fill="{A[1]}" class="tap"/>
  </g>"""
    # A small "AI" chat bubble that pops in to hint at AI solutions
    chat = f"""
  <g class="fade" style="animation-delay:1.8s">
    <rect x="{bx-40}" y="{by+222}" width="150" height="44" rx="4" fill="{T['PANEL']}" stroke="{A[2]}" stroke-width="1.5"/>
    <text class="mono" x="{bx-26}" y="{by+249}" font-size="12" fill="{A[2]}">AI assistant</text>
    <circle cx="{bx+82}" cy="{by+244}" r="3" fill="{A[2]}"><animate attributeName="opacity" values="0.2;1;0.2" dur="1.2s" repeatCount="indefinite"/></circle>
    <circle cx="{bx+92}" cy="{by+244}" r="3" fill="{A[2]}"><animate attributeName="opacity" values="0.2;1;0.2" dur="1.2s" begin=".2s" repeatCount="indefinite"/></circle>
  </g>"""
    body = frame(W, H) + f"""
  {logo(44, 36, 84)}
  <text class="mono fade" x="60" y="152" font-size="12.5" fill="{T['DIM']}" letter-spacing="1.6" style="animation-delay:.2s">SOFTWARE &amp; IT COMPANY · KATHMANDU, NEPAL</text>
  <text class="fade" x="58" y="214" font-size="50" font-weight="800" fill="{T['TEXT']}" letter-spacing="-1.4" style="animation-delay:.3s">Thoughtfully designed.</text>
  <text class="fade" x="58" y="270" font-size="50" font-weight="800" fill="{A[0]}" letter-spacing="-1.4" style="animation-delay:.45s">Dependably built.</text>
  <text class="fade" x="60" y="318" font-size="20" fill="{T['MUTED']}" style="animation-delay:.6s">We turn ambitious ideas into reliable digital products.</text>
  <g class="fade" style="animation-delay:.8s">
    {chip(60, 346, "Web &amp; Mobile", A[0])}{chip(196, 346, "SaaS", A[1])}{chip(262, 346, "AI Solutions", A[2])}{chip(384, 346, "Product Design", A[2])}{chip(520, 346, "SEO", A[1])}
  </g>
  {browser}{phone}{chat}
"""
    style = DRAW + """
.bar { transform-box: fill-box; transform-origin: bottom; animation: bar .7s ease-out both; }
@keyframes bar { from { transform: scaleY(0); } to { transform: scaleY(1); } }
.ring { animation: ring 1.6s ease-out 1.5s both; }
@keyframes ring { from { stroke-dasharray: 0 1; } to { stroke-dasharray: 0.72 1; } }
.tap { animation: tap 3s ease-in-out 2.4s infinite; }
@keyframes tap { 0%, 80%, 100% { opacity: 1; } 88% { opacity: .55; } }"""
    write("hero.svg", svg(W, H, body, style, "Ajima Innovation. Thoughtfully designed. Dependably built. We turn ambitious ideas into reliable digital products."))


def chip(x, y, label, color, size=13):
    raw = label.replace("&amp;", "&")
    w = len(raw) * size * 0.58 + 26
    return (f'<rect x="{x}" y="{y}" width="{w:.0f}" height="30" rx="4" fill="{color}" fill-opacity="0.10" stroke="{color}" stroke-opacity="0.55"/>'
            f'<text x="{x + w/2:.1f}" y="{y + 20}" font-size="{size}" font-weight="600" fill="{T["TEXT"]}" text-anchor="middle">{label}</text>')


# ----------------------------------------------------------------------------------
# 2. Buttons
# ----------------------------------------------------------------------------------
def button(name, label, icon, color, solid=False):
    w, h = 220, 50
    fill = color if solid else T["PANEL"]
    tcol = T["ON_ACC"] if solid else T["TEXT"]
    icol = T["ON_ACC"] if solid else color
    body = f"""<rect x="1" y="1" width="{w-2}" height="{h-2}" rx="2" fill="{fill}" stroke="{color}" stroke-width="2"/>
<rect x="1" y="1" width="50" height="{h-2}" rx="4" fill="#FFFFFF" opacity="{0.18 if solid else 0.0}" class="shine"/>
<text x="28" y="31.5" font-size="16" fill="{icol}" font-weight="700" text-anchor="middle">{icon}</text>
<text class="mono" x="{w/2 + 12}" y="30.5" font-size="14.5" font-weight="700" fill="{tcol}" text-anchor="middle">{escape(label)} →</text>"""
    style = """
.shine { animation: shine 4.5s ease-in-out infinite; }
@keyframes shine { 0%, 60% { transform: translateX(-60px); } 100% { transform: translateX(240px); } }"""
    write(f"btn-{name}.svg", svg(w, h, body, style, label))


# ----------------------------------------------------------------------------------
# 3. Section headings
# ----------------------------------------------------------------------------------
def heading(name, kicker, label, color):
    w, h = 1200, 78
    body = f"""<text class="mono fade" x="4" y="22" font-size="13" fill="{color}" letter-spacing="2">{escape(kicker.upper())}</text>
<text class="fade" x="2" y="60" font-size="30" font-weight="800" fill="{T['TEXT']}" letter-spacing="-0.5" style="animation-delay:.1s">{escape(label)}</text>
<line x1="{len(label) * 16.5 + 30:.0f}" y1="50" x2="{w-4}" y2="50" stroke="{color}" stroke-opacity="0.45" stroke-width="2" class="draw" pathLength="1" style="animation-delay:.3s"/>"""
    write(f"h-{name}.svg", svg(w, h, body, DRAW, label))


# ----------------------------------------------------------------------------------
# 4. Services: 6 tiles, each with a small looping icon animation
# ----------------------------------------------------------------------------------
def icon(kind, x, y, c):
    """48x48 icons drawn in strokes, each with a gentle loop."""
    s = f'stroke="{c}" stroke-width="2.6" fill="none" stroke-linecap="round" stroke-linejoin="round"'
    if kind == "web":
        return (f'<rect x="{x}" y="{y+6}" width="34" height="26" rx="4" {s}/><line x1="{x}" y1="{y+13}" x2="{x+34}" y2="{y+13}" {s}/>'
                f'<rect x="{x+28}" y="{y+16}" width="18" height="30" rx="4" fill="{T["PANEL"]}" stroke="{c}" stroke-width="2.6"/>'
                f'<line x1="{x+34}" y1="{y+40}" x2="{x+40}" y2="{y+40}" {s}><animate attributeName="opacity" values="1;.2;1" dur="2s" repeatCount="indefinite"/></line>')
    if kind == "saas":
        return "".join(
            f'<rect x="{x+4}" y="{y+6+i*13}" width="40" height="10" rx="3" {s}/><circle cx="{x+12}" cy="{y+11+i*13}" r="1.8" fill="{c}"><animate attributeName="opacity" values="1;.2;1" dur="1.5s" begin="{i*.3}s" repeatCount="indefinite"/></circle>'
            for i in range(3))
    if kind == "ai":
        pts = [(x+8, y+10), (x+8, y+38), (x+24, y+24), (x+40, y+10), (x+40, y+38)]
        lines = "".join(f'<line x1="{pts[2][0]}" y1="{pts[2][1]}" x2="{px}" y2="{py}" stroke="{c}" stroke-opacity=".55" stroke-width="2"/>' for px, py in pts[:2] + pts[3:])
        dots = "".join(f'<circle cx="{px}" cy="{py}" r="4.5" fill="{T["PANEL"]}" stroke="{c}" stroke-width="2.4"/>' for px, py in pts[:2] + pts[3:])
        core = f'<circle cx="{pts[2][0]}" cy="{pts[2][1]}" r="7" fill="{c}"><animate attributeName="r" values="6;8.5;6" dur="1.8s" repeatCount="indefinite"/></circle>'
        return lines + dots + core
    if kind == "design":
        return (f'<path d="M {x+6} {y+42} L {x+10} {y+30} L {x+34} {y+6} L {x+42} {y+14} L {x+18} {y+38} Z" {s}/>'
                f'<line x1="{x+29}" y1="{y+11}" x2="{x+37}" y2="{y+19}" {s}/>'
                f'<path d="M {x+4} {y+46} Q {x+20} {y+40} {x+46} {y+46}" stroke="{c}" stroke-width="2.6" fill="none" stroke-linecap="round" pathLength="1" class="loopdraw"/>')
    if kind == "marketing":
        return (f'<path d="M {x+6} {y+20} L {x+30} {y+8} L {x+30} {y+40} L {x+6} {y+28} Z" {s}/>'
                f'<line x1="{x+12}" y1="{y+28}" x2="{x+16}" y2="{y+42}" {s}/>'
                + "".join(f'<path d="M {x+36} {y+16+i*0} q {6+i*5} 8 0 {16}" {s} opacity="0"><animate attributeName="opacity" values="0;1;0" dur="1.8s" begin="{i*.35}s" repeatCount="indefinite"/></path>' for i in range(2)))
    if kind == "seo":
        return (f'<circle cx="{x+20}" cy="{y+20}" r="13" {s}/><line x1="{x+30}" y1="{y+30}" x2="{x+44}" y2="{y+44}" stroke="{c}" stroke-width="4" stroke-linecap="round"/>'
                f'<polyline points="{x+12},{y+25} {x+18},{y+19} {x+22},{y+22} {x+28},{y+14}" stroke="{c}" stroke-width="2.4" fill="none" stroke-linecap="round" pathLength="1" class="loopdraw"/>')
    return ""


def services():
    W, cols = 1200, 3
    tw, th, gap = 384, 188, 24
    items = [
        ("web", "Web & Mobile", ["Websites, web applications and", "mobile apps that people love to use."]),
        ("saas", "SaaS & Platforms", ["Scalable platforms for growing", "businesses and new markets."]),
        ("ai", "AI Solutions", ["AI automation and chatbots that work", "inside your product and your systems."]),
        ("design", "Product Design", ["Human-centred design from", "concept to launch and beyond."]),
        ("marketing", "Digital Marketing", ["Social media, campaigns and content", "that reach the right customers online."]),
        ("seo", "SEO", ["Search and AI-search visibility, so the", "right customers can find you."]),
    ]
    order = [0, 1, 0, 1, 0, 1]
    H = 2 * th + gap + 4
    s = []
    for i, (kind, title, desc) in enumerate(items):
        c = T["ACC"][order[i]]
        x = 2 + (i % cols) * (tw + gap)
        y = 2 + (i // cols) * (th + gap)
        d = 0.12 * i
        s.append(f'<g class="fade" style="animation-delay:{d:.2f}s">'
                 f'<rect x="{x}" y="{y}" width="{tw-4}" height="{th}" rx="4" fill="{T["PANEL"]}" stroke="{T["LINE2"]}" stroke-width="1.5"/>'
                 f'<rect x="{x}" y="{y}" width="{tw-4}" height="{th}" rx="4" fill="{c}" fill-opacity="0.04"/>'
                 f'<rect x="{x+26}" y="{y+24}" width="64" height="64" rx="4" fill="{c}" fill-opacity="0.12"/>'
                 f'{icon(kind, x+34, y+32, c)}'
                 f'<text class="mono" x="{x+tw-30}" y="{y+40}" font-size="13" fill="{T["DIM"]}" text-anchor="end">0{i+1}</text>'
                 f'<text x="{x+26}" y="{y+122}" font-size="21" font-weight="800" fill="{T["TEXT"]}">{escape(title)}</text>'
                 + "".join(f'<text x="{x+26}" y="{y+150+k*21}" font-size="15" fill="{T["MUTED"]}">{escape(t)}</text>' for k, t in enumerate(desc))
                 + '</g>')
    style = """
.loopdraw { stroke-dasharray: 1; animation: ld 3.2s ease-in-out infinite; }
@keyframes ld { 0% { stroke-dashoffset: 1; } 45%, 80% { stroke-dashoffset: 0; } 100% { stroke-dashoffset: -1; } }"""
    write("services.svg", svg(W, H, "".join(s), style,
                              "Services: Web and Mobile, SaaS and Platforms, AI Solutions, Product Design, Digital Marketing, SEO"))


# ----------------------------------------------------------------------------------
# 5. Approach: Discover -> Grow, with a progress line sweeping across
# ----------------------------------------------------------------------------------
def approach():
    W, H = 1200, 260
    steps = [("Discover", "Understand", "opportunities"), ("Design", "Shape the right", "solution"),
             ("Build", "Turn ideas", "into reality"), ("Refine", "Improve with", "real feedback"),
             ("Launch", "Bring it to", "the world"), ("Grow", "Support", "what's next")]
    n = len(steps)
    x0, x1 = 120, 1080
    step = (x1 - x0) / (n - 1)
    ly = 104
    s = [f'<text class="mono" x="50" y="48" font-size="13" fill="{T["DIM"]}">Work runs in one- to two-week iterations, with a demo or written update at the end of each.</text>',
         f'<line x1="{x0}" y1="{ly}" x2="{x1}" y2="{ly}" stroke="{T["LINE2"]}" stroke-width="3" stroke-linecap="round"/>',
         f'<defs><linearGradient id="prog" x1="0" x2="1"><stop offset="0" stop-color="{T["ACC"][0]}"/><stop offset="1" stop-color="{T["ACC"][1]}"/></linearGradient></defs>',
         f'<line x1="{x0}" y1="{ly}" x2="{x1}" y2="{ly}" stroke="url(#prog)" stroke-width="4" stroke-linecap="round" pathLength="1" class="sweep"/>']
    total = 6.0
    for i, (name, l1, l2) in enumerate(steps):
        cx = x0 + i * step
        c = T["ACC"][0] if i % 2 == 0 else T["ACC"][1]
        t = (i / (n - 1)) * 0.6  # when the sweep reaches this node, as fraction of cycle
        s.append(f'<circle cx="{cx}" cy="{ly}" r="20" fill="{T["PANEL"]}" stroke="{c}" stroke-width="2.5"/>'
                 f'<circle cx="{cx}" cy="{ly}" r="20" fill="{c}" class="rm-hide" opacity="0">'
                 f'<animate attributeName="opacity" dur="{total}s" repeatCount="indefinite" keyTimes="0;{t:.3f};{min(t+0.02,0.99):.3f};0.85;1" values="0;0;1;1;0"/></circle>'
                 f'<text class="mono" x="{cx}" y="{ly+5}" font-size="13" font-weight="700" fill="{T["TEXT"]}" text-anchor="middle">0{i+1}</text>'
                 f'<text class="fade" x="{cx}" y="{ly+62}" font-size="20" font-weight="800" fill="{T["TEXT"]}" text-anchor="middle" style="animation-delay:{0.1*i:.1f}s">{name}</text>'
                 f'<text x="{cx}" y="{ly+90}" font-size="14.5" fill="{T["MUTED"]}" text-anchor="middle">{escape(l1)}</text>'
                 f'<text x="{cx}" y="{ly+110}" font-size="14.5" fill="{T["MUTED"]}" text-anchor="middle">{escape(l2)}</text>')
    style = f"""
.sweep {{ stroke-dasharray: 1; animation: sweep {total}s ease-in-out infinite; }}
@keyframes sweep {{ 0% {{ stroke-dashoffset: 1; }} 60%, 85% {{ stroke-dashoffset: 0; }} 100% {{ stroke-dashoffset: 0; opacity: 0; }} }}"""
    write("approach.svg", svg(W, H, frame(W, H, dots=False) + "".join(s), style,
                              "Our approach: Discover, Design, Build, Refine, Launch, Grow"))


# ----------------------------------------------------------------------------------
# 6. Why "Ajima": the name story + four principles
# ----------------------------------------------------------------------------------
def story():
    W, H = 1200, 330
    A = T["ACC"]
    left = [
        ("Ajima", 44, 800, T["TEXT"], 108),
        ("means grandmother in Newari.", 21, 600, A[0], 146),
    ]
    s = [f'<text class="fade" x="56" y="{y}" font-size="{sz}" font-weight="{fw}" fill="{c}" letter-spacing="{-1 if sz > 30 else 0}">{escape(t)}</text>' for t, sz, fw, c, y in left]
    body_lines = ["She remembers everything, looks after the", "family for decades, and does not walk away",
                  "when things get hard. That is the kind of", "technology partner we set out to be."]
    s += [f'<text class="fade" x="56" y="{196 + i*27}" font-size="17" fill="{T["MUTED"]}" style="animation-delay:{0.2+0.1*i:.1f}s">{escape(t)}</text>' for i, t in enumerate(body_lines)]
    s.append(f'<text class="mono" x="56" y="58" font-size="13" fill="{T["DIM"]}" letter-spacing="2">WHY THE NAME</text>')
    principles = [
        ("Thoughtful engineering", "Maintainable over clever.", A[0]),
        ("Clear communication", "Honest over impressive.", A[1]),
        ("Careful delivery", "A person is accountable, always.", A[2]),
        ("Long-term partnership", "Relationships over short-term revenue.", A[2]),
    ]
    gx, gy, cw, ch, g = 590, 36, 284, 118, 16
    for i, (t, sub, c) in enumerate(principles):
        x = gx + (i % 2) * (cw + g)
        y = gy + (i // 2) * (ch + g)
        d = 0.3 + 0.15 * i
        s.append(f'<g class="fade" style="animation-delay:{d:.2f}s">'
                 f'<rect x="{x}" y="{y}" width="{cw}" height="{ch}" rx="4" fill="{T["PANEL"]}" stroke="{T["LINE2"]}"/>'
                 f'<rect x="{x}" y="{y+20}" width="4" height="{ch-40}" rx="2" fill="{c}"/>'
                 f'<text class="mono" x="{x+22}" y="{y+34}" font-size="12" fill="{c}" font-weight="700">0{i+1}</text>'
                 f'<text x="{x+22}" y="{y+66}" font-size="18" font-weight="800" fill="{T["TEXT"]}">{escape(t)}</text>'
                 f'<text x="{x+22}" y="{y+92}" font-size="13.5" fill="{T["MUTED"]}">{escape(sub)}</text></g>')
    write("story.svg", svg(W, H, frame(W, H, glow=A[0], glow2=A[2]) + "".join(s), DRAW,
                           "Ajima means grandmother in Newari: she remembers everything, looks after the family for decades and does not walk away when things get hard. Principles: thoughtful engineering, clear communication, careful delivery, long-term partnership."))


# ----------------------------------------------------------------------------------
# 7. Tech stack: category rows with chips
# ----------------------------------------------------------------------------------
def stack():
    W = 1200
    rows = [
        ("Front end", ["React", "TypeScript"]),
        ("Back end", ["Node.js", "PHP (Laravel)", "FastAPI", "Django"]),
        ("Mobile", ["React Native", "Swift (native iOS)"]),
        ("Cloud", ["Azure", "AWS", "Google Cloud"]),
        ("Reliability", ["Message queues", "Containers"]),
        ("AI", ["LLM APIs", "Document search (RAG)", "Graph memory", "Agent workflows", "MCP integrations", "Human approval steps", "Output evaluation"]),
    ]
    rh = 52
    s = []
    y0 = 40
    for i, (cat, items) in enumerate(rows):
        c = T["ACC"][i % 2]
        y = y0
        s.append(f'<g class="fade" style="animation-delay:{0.1*i:.1f}s">'
                 f'<circle cx="50" cy="{y+15}" r="5" fill="{c}"/>'
                 f'<text class="mono" x="66" y="{y+20}" font-size="14" font-weight="700" fill="{T["TEXT"]}">{escape(cat)}</text>')
        x = 220
        for it in items:
            w = len(it) * 8.0 + 28
            if x + w > W - 40:
                x, y = 220, y + 40
            s.append(f'<rect x="{x}" y="{y}" width="{w:.0f}" height="30" rx="3" fill="{c}" fill-opacity="0.09" stroke="{c}" stroke-opacity="0.45"/>'
                     f'<text x="{x + w/2:.1f}" y="{y+20}" font-size="14" fill="{T["TEXT"]}" text-anchor="middle">{escape(it)}</text>')
            x += w + 10
        s.append('</g>')
        if i < len(rows) - 1:
            s.append(f'<line x1="40" y1="{y+rh-11}" x2="{W-40}" y2="{y+rh-11}" stroke="{T["LINE"]}"/>')
        y0 = y + rh
    H = y0 + 14
    write("stack.svg", svg(W, H, frame(W, H, dots=False) + "".join(s), "",
                           "Tech stack: React, TypeScript, Node.js, Laravel, FastAPI, Django, React Native, Swift, Azure, AWS, Google Cloud, message queues, containers, LLM APIs, RAG, agent workflows, MCP"))


# ----------------------------------------------------------------------------------
# 8. Footer CTA
# ----------------------------------------------------------------------------------
def footer():
    W, H = 1200, 200
    A = T["ACC"]
    s = [mark(574, 24, 52, T['TEXT']),
         f'<text class="fade" x="600" y="124" font-size="30" font-weight="800" fill="{T["TEXT"]}" text-anchor="middle" letter-spacing="-0.5">Have an ambitious idea? Let\'s build it properly.</text>',
         f'<text class="fade" x="600" y="160" font-size="17" fill="{T["MUTED"]}" text-anchor="middle" style="animation-delay:.15s">Working with businesses in Nepal and abroad, in English or Nepali.</text>']
    write("footer.svg", svg(W, H, frame(W, H) + "".join(s), DRAW,
                            "Have an ambitious idea? Let's build it properly. Working with businesses in Nepal and abroad, in English or Nepali."))


for theme, tokens in THEMES.items():
    T = tokens
    OUT = os.path.join(ROOT, "profile", "assets", theme)
    os.makedirs(OUT, exist_ok=True)
    A = T["ACC"]
    hero()
    button("project", "Start a Project", "✦", A[0], solid=True)
    button("website", "Visit Website", "◎", A[0])
    button("linkedin", "LinkedIn", "in", A[2])
    heading("services", "What we do", "Services", A[0])
    heading("approach", "How we work", "Our approach", A[1])
    heading("story", "Who we are", "Built to last", A[2])
    heading("stack", "What we build with", "Technology", A[2])
    services()
    approach()
    story()
    stack()
    footer()
    print("wrote", theme, sorted(os.listdir(OUT)))
