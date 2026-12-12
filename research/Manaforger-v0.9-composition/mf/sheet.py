"""Contact-sheet helper: rows of labelled SVG tiles."""
import io
import numpy as np, cairosvg
from PIL import Image, ImageDraw

def tile(svg, T=160):
    if svg is None: return Image.new("RGB", (T, T), (235, 235, 235))
    png = cairosvg.svg2png(bytestring=svg.encode(), output_width=T, output_height=T, background_color="white")
    return Image.open(io.BytesIO(png)).convert("RGB")

def sheet(rows, path, T=160, cols_per_row=None, header=None):
    """rows: list of (label, [svg_or_None, ...], [col_label,...])"""
    ncol = max(len(r[1]) for r in rows); per = cols_per_row or 1
    cw = ncol * T + 10; rh = T + 30
    nr = (len(rows) + per - 1) // per; top = 30 if header else 0
    W = Image.new("RGB", (per * cw, nr * rh + top), "white"); d = ImageDraw.Draw(W)
    if header: d.text((6, 8), header, fill=(0, 0, 0))
    for k, (lab, svgs, sub) in enumerate(rows):
        x0 = (k % per) * cw; y0 = (k // per) * rh + top
        d.text((x0 + 4, y0 + 2), lab, fill=(0, 0, 160))
        for j, s in enumerate(svgs):
            W.paste(tile(s, T), (x0 + j * T, y0 + 16))
            if sub and j < len(sub): d.text((x0 + j * T + 3, y0 + 16 + T - 12), sub[j], fill=(120, 120, 120))
        d.rectangle([x0 + ncol * T + 3, y0, x0 + ncol * T + 5, y0 + rh], fill=(220, 220, 220))
    W.save(path)
