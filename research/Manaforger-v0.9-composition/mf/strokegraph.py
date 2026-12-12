"""Parse an original glyph SVG into a stroke graph.

Stroke graph = {strokes: [N x 2 polylines in the 100-unit frame], dots: [(centre, radius)],
relations: [(stroke i, end 0|1, kind, stroke j, t)]}.  Kinds follow BPL: independent / start / end / along.
Derived from the native vector outline by raster skeletonisation (skan), spur pruning, junction
contraction and good-continuation chaining. This is a derived layer; the original SVG is untouched.
"""
import io
import numpy as np, cairosvg
from PIL import Image
from scipy.ndimage import distance_transform_edt, label, gaussian_filter1d
from skimage.morphology import skeletonize, remove_small_holes
import skan

PX = 4  # pixels per unit (400 px frame)

def raster(svg_text, size=100 * PX):
    png = cairosvg.svg2png(bytestring=svg_text.encode(), output_width=size, output_height=size, background_color="white")
    return np.asarray(Image.open(io.BytesIO(png)).convert("L")) < 128

def to_units(rc):
    rc = np.asarray(rc, float)
    return np.c_[(rc[:, 1] + 0.5) / PX, (rc[:, 0] + 0.5) / PX]

def find_dots(ink, dt, hw):
    """Compact filled marks: a thick core that is roughly a disc."""
    thr = max(1.7 * hw, hw + 2.0)
    core = dt > thr
    lab, n = label(core, np.ones((3, 3)))
    dots = []
    for k in range(1, n + 1):
        m = lab == k
        ys, xs = np.nonzero(m)
        R = dt[m].max()
        ext = max(np.ptp(ys), np.ptp(xs)) + 1
        rc = R - thr
        if R < 1.6 * hw or ext > 2.6 * rc + 4 or ext > 15 * PX:
            continue
        i = np.argmax(np.where(m, dt, 0)); cy, cx = np.unravel_index(i, dt.shape)
        dots.append((np.array([(cx + .5) / PX, (cy + .5) / PX]), R / PX))
    return dots

def _branches(sk):
    S = skan.Skeleton(sk)
    out = []
    for i in range(S.n_paths):
        p = S.path(i)
        out.append((int(p[0]), int(p[-1]), S.path_coordinates(i)))
    return out, S

def parse_svg(svg_text, prune_k=2.2, angle_max=62.0):
    ink = remove_small_holes(raster(svg_text), max_size=int(2.5 * PX * PX))  # texture pinholes, not loops
    dt = distance_transform_edt(ink)
    sk0 = skeletonize(ink)
    hw = float(np.median(dt[sk0])) if sk0.any() else 2.0
    dots = find_dots(ink, dt, hw)
    # isolated specks (source-extraction noise or tiny marks): kept as flagged 'speck' marks
    lab, n = label(ink, np.ones((3, 3)))
    for k in range(1, n + 1):
        m = lab == k; ys, xs = np.nonzero(m)
        if max(np.ptp(ys), np.ptp(xs)) + 1 <= 3 * PX and not any(m[int(c[1] * PX), int(c[0] * PX)] for c, _ in dots):
            dots.append((np.array([(xs.mean() + .5) / PX, (ys.mean() + .5) / PX]), max(dt[m].max(), 1.0) / PX))
    work = ink.copy()
    yy, xx = np.mgrid[:ink.shape[0], :ink.shape[1]]
    for c, r in dots:
        work &= (xx + .5 - c[0] * PX) ** 2 + (yy + .5 - c[1] * PX) ** 2 > (r * PX + 0.6 * hw) ** 2
    sk = skeletonize(work)
    # prune short spurs (junction-endpoint branches) iteratively
    for _ in range(4):
        if not sk.any(): break
        br, S = _branches(sk)
        deg = np.bincount(np.concatenate([[a, b] for a, b, _ in br]).astype(int), minlength=1) if br else np.array([])
        changed = False
        for a, b, co in br:
            L = np.linalg.norm(np.diff(co, axis=0), axis=1).sum() if len(co) > 1 else 0
            ends = (deg[a] == 1) + (deg[b] == 1)
            if ends == 1 and L < prune_k * hw:
                for r_, c_ in co[1:-1] if len(co) > 2 else co:
                    sk[int(r_), int(c_)] = False
                tip = co[0] if deg[a] == 1 else co[-1]
                sk[int(tip[0]), int(tip[1])] = False
                changed = True
            elif ends == 2 and L < 1.2 * hw:  # isolated speck
                for r_, c_ in co: sk[int(r_), int(c_)] = False
                changed = True
        if not changed: break
        sk = skeletonize(sk)
    strokes = []
    if sk.any():
        br, S = _branches(sk)
        strokes = chain(br, hw, angle_max)
    # tiny strokes that are just noise
    strokes = [s for s in strokes if arclen(s) > 1.0 or len(dots) == 0]
    return dict(strokes=strokes, dots=dots, hw=hw / PX, relations=relations(strokes, dots, hw / PX))

def arclen(q):
    q = np.asarray(q, float)
    return float(np.linalg.norm(np.diff(q, axis=0), axis=1).sum()) if len(q) > 1 else 0.0

def chain(br, hw, angle_max):
    # union tiny junction-junction branches into a single node
    parent = {}
    def f(x):
        parent.setdefault(x, x)
        while parent[x] != x: parent[x] = parent[parent[x]]; x = parent[x]
        return x
    deg = {}
    for a, b, _ in br:
        deg[a] = deg.get(a, 0) + 1; deg[b] = deg.get(b, 0) + 1
    edges = []
    for a, b, co in br:
        L = np.linalg.norm(np.diff(co, axis=0), axis=1).sum() if len(co) > 1 else 0
        if a != b and deg[a] >= 3 and deg[b] >= 3 and L < 2.0 * hw:
            parent[f(a)] = f(b)
        else:
            edges.append([a, b, co])
    for e in edges: e[0], e[1] = f(e[0]), f(e[1])
    inc = {}
    for k, (a, b, co) in enumerate(edges):
        inc.setdefault(a, []).append((k, 0)); inc.setdefault(b, []).append((k, 1))
    def tangent(k, end):
        co = edges[k][2]; co = co if end == 0 else co[::-1]
        n = max(2, min(len(co) - 1, int(4 * hw)))
        v = co[min(n, len(co) - 1)] - co[0]
        return v / (np.linalg.norm(v) + 1e-9)
    link = {}
    for node, lst in inc.items():
        if len(lst) < 2: continue
        if len(lst) == 2:
            link[lst[0]] = lst[1]; link[lst[1]] = lst[0]; continue
        T = {x: tangent(*x) for x in lst}
        pairs = sorted(((float(np.dot(T[x], T[y])), x, y) for i, x in enumerate(lst) for y in lst[i+1:]))
        used = set()
        for c, x, y in pairs:  # most opposite tangents first (straight continuation)
            if c > -np.cos(np.radians(angle_max)): break
            if x in used or y in used or x[0] == y[0]: continue
            link[x] = y; link[y] = x; used |= {x, y}
    seen = set(); strokes = []
    def walk(k, end):
        pts = []; cur = (k, end)
        while True:
            kk, ee = cur
            if kk in seen: break
            seen.add(kk)
            co = edges[kk][2] if ee == 0 else edges[kk][2][::-1]
            pts.append(co if not pts else co[1:])
            nxt = link.get((kk, 1 - ee))
            if nxt is None: break
            cur = nxt
        return np.vstack(pts)
    # open chains first: start at ends that are not linked
    for k in range(len(edges)):
        for end in (0, 1):
            if k not in seen and (k, end) not in link:
                strokes.append(walk(k, end))
    for k in range(len(edges)):  # remaining are cycles
        if k not in seen:
            q = walk(k, 0); strokes.append(np.vstack([q, q[:1]]))
    return [smooth(to_units(s)) for s in strokes]

def resample(q, step=1.0):
    q = np.asarray(q, float)
    if len(q) < 2: return q
    d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(q, axis=0), axis=1))]
    if d[-1] < 1e-6: return q[:1]
    n = max(2, int(round(d[-1] / step)) + 1)
    t = np.linspace(0, d[-1], n)
    return np.c_[np.interp(t, d, q[:, 0]), np.interp(t, d, q[:, 1])]

def is_closed(q, tol=1.5):
    q = np.asarray(q); return len(q) > 4 and np.linalg.norm(q[0] - q[-1]) < tol and arclen(q) > 4 * tol

def smooth(q, sigma=0.9, step=0.75):
    q = resample(q, step)
    if len(q) < 4: return q
    closed = is_closed(q, 0.6)
    s = sigma / step
    if closed:
        r = gaussian_filter1d(q[:-1], s, axis=0, mode="wrap"); return np.vstack([r, r[:1]])
    r = gaussian_filter1d(q, s, axis=0, mode="nearest"); r[0], r[-1] = q[0], q[-1]
    return r

def relations(strokes, dots, hw):
    """BPL-style relation for each stroke start: independent, or start/end/along another stroke."""
    rel = []
    for i, q in enumerate(strokes):
        for end, p in ((0, q[0]), (1, q[-1])):
            if is_closed(q): break
            best = None
            for j, r in enumerate(strokes):
                if j == i: continue
                d = np.linalg.norm(r - p, axis=1); k = int(d.argmin())
                if d[k] < 2.5 * hw + 0.8 and (best is None or d[k] < best[0]):
                    t = k / max(len(r) - 1, 1)
                    kind = "start" if t < 0.05 else "end" if t > 0.95 else "along"
                    best = (float(d[k]), j, kind, round(t, 3))
            rel.append(dict(stroke=i, end=end, kind="independent") if best is None else
                       dict(stroke=i, end=end, kind=best[2], other=best[1], t=best[3]))
    return rel
