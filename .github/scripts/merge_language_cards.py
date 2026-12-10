#!/usr/bin/env python3
"""Merge the two language donut cards into one card (one shared border)."""
import re
import sys
from pathlib import Path

folder = Path(sys.argv[1] if len(sys.argv) > 1 else "profile-summary-card-output/github_dark")
left_path = folder / "1-repos-per-language.svg"
right_path = folder / "2-most-commit-language.svg"
out_path = folder / "5-languages-combined.svg"

BG_RECT = re.compile(r'<rect x="1" y="1" rx="5" ry="5"[^>]*?(?:/>|></rect>)')


def parse(path):
    svg = path.read_text(encoding="utf-8")
    root = re.match(r"<svg[^>]*>", svg)
    w = float(re.search(r'width="([\d.]+)"', root.group(0)).group(1))
    h = float(re.search(r'height="([\d.]+)"', root.group(0)).group(1))
    inner = svg[root.end(): svg.rindex("</svg>")]
    bg = BG_RECT.search(inner)
    attrs = {}
    if bg:
        for k in ("stroke", "fill", "stroke-opacity"):
            m = re.search(rf'{k}="([^"]+)"', bg.group(0))
            if m:
                attrs[k] = m.group(1)
        inner = inner.replace(bg.group(0), "", 1)
    return w, h, inner, attrs


lw, lh, left, attrs = parse(left_path)
rw, rh, right, _ = parse(right_path)
W, H = lw + rw, max(lh, rh)

bg = (
    f'<rect x="1" y="1" rx="5" ry="5" width="{W - 2:g}" height="{H - 2:g}" '
    f'stroke="{attrs.get("stroke", "#2e343b")}" stroke-width="1" '
    f'fill="{attrs.get("fill", "#0d1117")}" '
    f'stroke-opacity="{attrs.get("stroke-opacity", "1")}"></rect>'
)

combined = (
    f'<svg xmlns="http://www.w3.org/2000/svg" width="{W:g}" height="{H:g}" viewBox="0 0 {W:g} {H:g}">'
    f"{bg}<g>{left}</g><g transform=\"translate({lw:g},0)\">{right}</g></svg>"
)
out_path.write_text(combined, encoding="utf-8")
print(f"Wrote {out_path} ({W:g}x{H:g})")
