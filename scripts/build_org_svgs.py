#!/usr/bin/env python3
"""Generate the animated SVGs for the AjimaInnovation GitHub organization profile.

Usage: python3 build_org_svgs.py <repo_dir>
Writes <repo_dir>/profile/assets/{light,dark}/banner.svg. The README picks one with
<picture> + prefers-color-scheme, so the page looks native in both GitHub themes.

All SVGs are self-contained: no external fonts or images (GitHub's image proxy blocks
them), system font stacks only, a one-time CSS draw-in, and a prefers-reduced-motion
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
# Banner: logo on the left, tagline on the right. Deliberately quiet.
# ----------------------------------------------------------------------------------
def banner():
    W, H = 1200, 260
    A = T["ACC"]
    body = frame(W, H, dots=False) + f"""
  {logo(64, 62, 136)}
  <line x1="470" y1="70" x2="470" y2="190" stroke="{T['LINE2']}" stroke-width="2"/>
  <text class="fade" x="520" y="118" font-size="40" font-weight="800" fill="{T['TEXT']}" letter-spacing="-1.2" style="animation-delay:.2s">Thoughtfully designed.</text>
  <text class="fade" x="520" y="166" font-size="40" font-weight="800" fill="{A[0]}" letter-spacing="-1.2" style="animation-delay:.35s">Dependably built.</text>
  <rect x="0" y="{H-6}" width="{W}" height="6" fill="{A[0]}" clip-path="url(#panel)"/>
"""
    write("banner.svg", svg(W, H, body, DRAW, "Ajima Innovation. Thoughtfully designed. Dependably built."))


for theme, tokens in THEMES.items():
    T = tokens
    OUT = os.path.join(ROOT, "profile", "assets", theme)
    os.makedirs(OUT, exist_ok=True)
    banner()
    print("wrote", theme, sorted(os.listdir(OUT)))
