#!/usr/bin/env python3
"""Generate the banner for the AjimaInnovation GitHub organization profile.

Usage: python3 build_org_svgs.py <repo_dir>
Writes <repo_dir>/profile/assets/{light,dark}/banner.svg. The README picks one with
<picture> + prefers-color-scheme. Self-contained: no external fonts or images (GitHub's
image proxy blocks them), system font stack only. Copy comes from ajimainnovation.com.
"""
import os
import sys
from html import escape

ROOT = sys.argv[1] if len(sys.argv) > 1 else "."

# Brand colours from ajimainnovation.com: ink #121417, rust accent #a63f1c (#e07a52 on ink).
THEMES = {
    "light": dict(BG="#F6F3EE", LINE="#CBCAC7", TEXT="#121417", MUTED="#5A5F68", ACC="#A63F1C"),
    "dark": dict(BG="#161A1F", LINE="#3A3E45", TEXT="#F6F3EE", MUTED="#B0AFAC", ACC="#E07A52"),
}
SANS = "-apple-system, BlinkMacSystemFont, 'Segoe UI', 'Helvetica Neue', Helvetica, Arial, sans-serif"
TITLE = "Ajima Innovation. Thoughtfully designed. Dependably built."

WORD, SUB = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "logo-paths.txt")).read().split("\n---\n")[:2]


def banner(t):
    W, H = 1200, 220
    # Site logo (viewBox 0 0 379 150) scaled to 120px high: chevron mark, "Ajima", "INNOVATION".
    k = 120 / 150
    logo = (f'<g transform="translate(56 50) scale({k})">'
            f'<g transform="scale(1.5)"><path d="M16 68 L50 20 L84 68" fill="none" stroke="{t["TEXT"]}" stroke-width="13"/>'
            f'<rect x="33" y="78" width="34" height="12" fill="{t["ACC"]}"/></g>'
            f'<path fill="{t["TEXT"]}" d="{WORD.strip()}"/><path fill="{t["MUTED"]}" d="{SUB.strip()}"/></g>')
    text = (f'<line x1="420" y1="60" x2="420" y2="160" stroke="{t["LINE"]}" stroke-width="1.5"/>'
            f'<text x="470" y="104" font-size="38" font-weight="800" letter-spacing="-1" fill="{t["TEXT"]}">Thoughtfully designed.</text>'
            f'<text x="470" y="150" font-size="38" font-weight="800" letter-spacing="-1" fill="{t["ACC"]}">Dependably built.</text>')
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="{escape(TITLE)}">'
            f'<title>{escape(TITLE)}</title><style>text {{ font-family: {SANS}; }}</style>'
            f'<rect x="0.75" y="0.75" width="{W-1.5}" height="{H-1.5}" rx="6" fill="{t["BG"]}" stroke="{t["LINE"]}" stroke-width="1.5"/>'
            f'{logo}{text}</svg>\n')


for theme, tokens in THEMES.items():
    out = os.path.join(ROOT, "profile", "assets", theme)
    os.makedirs(out, exist_ok=True)
    with open(os.path.join(out, "banner.svg"), "w") as f:
        f.write(banner(tokens))
    print("wrote", os.path.join(out, "banner.svg"))
