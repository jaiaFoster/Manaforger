"""Build/load the derived stroke graphs for all 111 originals (outputs/stroke_graphs.json)."""
import json, warnings
import numpy as np
from .common import NAME, original_svg, OUT
from .strokegraph import parse_svg
warnings.filterwarnings("ignore")
PATH = OUT / "stroke_graphs.json"
SPECK_R = 1.2   # marks smaller than this radius (units) are extraction specks, not focal dots

def build():
    data = {}
    for rid in sorted(NAME):
        g = parse_svg(original_svg(rid))
        data[rid] = dict(name=NAME[rid], hw=round(g["hw"], 3),
                         strokes=[np.round(s, 2).tolist() for s in g["strokes"]],
                         dots=[dict(c=np.round(c, 2).tolist(), r=round(float(r), 2), kind="speck" if r < SPECK_R else "dot") for c, r in g["dots"]],
                         relations=g["relations"])
    OUT.mkdir(exist_ok=True); PATH.write_text(json.dumps(dict(
        layer="derived stroke graph (not original evidence); 100-unit frame, x right, y down",
        method="raster 400px of original SVG, pinhole fill, compact-mark detection, skan skeleton graph, spur pruning, junction contraction, good-continuation chaining (<=62 deg), gaussian smoothing sigma 0.9",
        runes=data), separators=(",", ":")))
    return data

_G = None
def graphs():
    global _G
    if _G is None:
        _G = json.loads(PATH.read_text())["runes"] if PATH.exists() else build()
    return _G

def glyph(name_or_id, drop_specks=False):
    from .common import ID
    rid = name_or_id if name_or_id in NAME else ID[name_or_id]
    g = graphs()[rid]
    strokes = [np.array(s, float) for s in g["strokes"]]
    dots = [(np.array(d["c"], float), d["r"]) for d in g["dots"] if not (drop_specks and d["kind"] == "speck")]
    return strokes, dots
