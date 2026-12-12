"""Architecture A: typed composition grammar on stroke graphs.

child = Compose(roles, mode, theta).  Parents enter as stroke graphs (derived layer), are restyled (redrawn with
fewer, fairer strokes, never pasted raw), placed by attachment rather than absolute coordinates, transformed by
shared operators written from the creator's verbal notes, and rendered with the single v0.8 pen.
The target glyph is never read here.
"""
import math, json
import numpy as np
from scipy.ndimage import gaussian_filter1d, distance_transform_edt
from skimage.morphology import convex_hull_image
from .graphs import glyph
from .strokegraph import resample, is_closed, arclen

# ------------------------------------------------------------------ parts
def part(name, role, strokes=None, dots=None):
    if strokes is None:
        strokes, dots = glyph(name, drop_specks=True)
    return dict(src=name, role=role, strokes=[np.asarray(s, float) for s in strokes], dots=list(dots or []))

def pts(parts):
    P = [s for p in parts for s in p["strokes"]] + [np.array([c - r, c + r]) for p in parts for c, r in p["dots"]]
    return np.vstack(P) if P else np.array([[50., 50.]])

def bbox(parts):
    P = pts(parts); return P.min(0), P.max(0)

def xform(p, f, rscale=1.0):
    q = dict(p); q["strokes"] = [f(s) for s in p["strokes"]]
    q["dots"] = [(f(np.asarray(c)[None])[0], r * rscale) for c, r in p["dots"]]
    return q

def fit_box(p, box, keep_aspect=True):
    """Scale + translate part uniformly into box (x0,y0,x1,y1), centred. Returns (part, scale)."""
    lo, hi = bbox([p]); ext = np.maximum(hi - lo, 1e-6); x0, y0, x1, y1 = box
    k = min((x1 - x0) / ext[0], (y1 - y0) / ext[1])
    c = (lo + hi) / 2; t = np.array([(x0 + x1) / 2, (y0 + y1) / 2])
    return xform(p, lambda s: (s - c) * k + t, k), k

def affine(p, M, centre=None):
    c = (sum(bbox([p])) / 2) if centre is None else np.asarray(centre)
    M = np.asarray(M, float); k = math.sqrt(abs(np.linalg.det(M)))
    return xform(p, lambda s: (s - c) @ M.T + c, k)

ROT = lambda a: np.array([[math.cos(a), -math.sin(a)], [math.sin(a), math.cos(a)]])
MIRROR_X = np.array([[-1, 0], [0, 1]]); MIRROR_Y = np.array([[1, 0], [0, -1]])

def extent(parts):
    lo, hi = bbox(parts); return float((hi - lo).max())

# ------------------------------------------------------------------ restyle: redraw, don't paste
def fair(s, sigma, step):
    s = resample(s, 0.5)
    closed = is_closed(s)
    if len(s) >= 5 and sigma > 0:
        k = sigma / 0.5
        if closed:
            r = gaussian_filter1d(s[:-1], k, axis=0, mode="wrap"); s = np.vstack([r, r[:1]])
        else:
            r = gaussian_filter1d(s, k, axis=0, mode="nearest"); r[0], r[-1] = s[0], s[-1]; s = r
    return resample(s, step)

def restyle(p, level, scale_in_child=1.0):
    """level 0: smoothed stroke graph; 1: fairer, minor strokes dropped; 2: simplified form (<= 5 strokes, 1 dot).
    Tung rule: a part shrunk by more than ~15% is swapped for its next-simpler form."""
    if scale_in_child < 0.85: level += 1
    level = min(level, 2)
    ext = max(extent([p]), 1e-6)
    sig, step, minlen, maxn = [(0.0, 0.75, 0.0, 99), (0.025, 0.03, 0.06, 99), (0.04, 0.04, 0.12, 5)][level]
    S = [fair(s, sig * ext, max(step * ext, 0.75)) for s in p["strokes"]]
    S = [s for s in S if arclen(s) >= minlen * ext]
    S = sorted(S, key=arclen, reverse=True)[:maxn]
    D = sorted(p["dots"], key=lambda d: -d[1])
    D = D[:1] if level == 2 else D
    q = dict(p); q["strokes"] = S; q["dots"] = D; q["restyle"] = level
    return q

def curved_only(p, chord_max=0.9):
    """Keep curved strokes (chord/arc < chord_max) - 'rectangular aspects fall away'."""
    S = [s for s in p["strokes"] if is_closed(s) and not _polygonal(s) or (not is_closed(s) and np.linalg.norm(s[-1] - s[0]) / max(arclen(s), 1e-6) < chord_max)]
    q = dict(p); q["strokes"] = S or p["strokes"]; return q

def _polygonal(s):
    v = np.diff(resample(s, 1.0), axis=0); a = np.arctan2(v[:, 1], v[:, 0]); da = np.abs(np.angle(np.exp(1j * np.diff(a))))
    return (da > 0.5).sum() >= 3 and np.median(da) < 0.05

# ------------------------------------------------------------------ attachment (relations, not coordinates)
def min_dist(A, B):
    from scipy.spatial import cKDTree
    return float(cKDTree(A).query(B)[0].min())

def slide_to(fixed, moving, u, gap):
    """Translate `moving` along unit vector u until its min distance to `fixed` equals gap (bisection)."""
    F, Mv = pts(fixed), pts([moving]); u = np.asarray(u, float); u = u / np.linalg.norm(u)
    f = lambda t: min_dist(F, Mv + t * u) - gap
    lo, hi = -120.0, 120.0
    # find a t where moving is far (positive) on the approach side
    if f(lo) < 0: return moving
    for _ in range(40):
        mid = (lo + hi) / 2
        if f(mid) > 0: lo = mid
        else: hi = mid
    t = lo
    return xform(moving, lambda s: s + t * u)

def empty_disks(parts, k=2, inside_hull=True):
    """Largest empty disks inside the parts' convex hull (1-unit grid). Returns [(centre, radius)]."""
    lo, hi = bbox(parts); g = np.zeros((101, 101), bool)
    for p in parts:
        for s in p["strokes"]:
            q = np.clip(np.round(resample(s, 0.5)).astype(int), 0, 100); g[q[:, 1], q[:, 0]] = True
        for c, r in p["dots"]:
            yy, xx = np.mgrid[:101, :101]; g |= (xx - c[0]) ** 2 + (yy - c[1]) ** 2 <= r * r
    dt = distance_transform_edt(~g) - 1.4  # pen half-width
    if inside_hull and g.sum() > 3:
        dt[~convex_hull_image(g)] = -1
    out = []
    for _ in range(k):
        i = int(np.argmax(dt)); y, x = divmod(i, 101); r = float(dt[y, x])
        if r <= 1: break
        out.append((np.array([x, y], float), r))
        yy, xx = np.mgrid[:101, :101]; dt[(xx - x) ** 2 + (yy - y) ** 2 < (1.6 * r) ** 2] = -1
    return out

# ------------------------------------------------------------------ modes (closed set)
def _scaffold_frame(S):
    S, k = fit_box(S, (10, 10, 90, 90)); return S, k

def juxtapose(S, M, th, side, mirror, axis):
    """Side by side (axis 0) or stacked (axis 1). Modifier box = ratio of the span (Tung 1/3 vs 1/2)."""
    r = th["ratio"]
    if axis == 0:
        sb, mb = ((10 + 80 * r, 10, 90, 90), (10, 10, 10 + 80 * r, 90)) if side < 0 else ((10, 10, 90 - 80 * r, 90), (90 - 80 * r, 10, 90, 90))
    else:
        sb, mb = ((10, 10 + 80 * r, 90, 90), (10, 10, 90, 10 + 80 * r)) if side < 0 else ((10, 10, 90, 90 - 80 * r), (10, 90 - 80 * r, 90, 90))
    if mirror: M = affine(M, MIRROR_X if axis == 1 else MIRROR_Y)
    S, ks = fit_box(S, sb); M, km = fit_box(M, mb)
    u = np.array([1., 0.]) if axis == 0 else np.array([0., 1.]); u = -u if side > 0 else u
    M = slide_to([S], M, u, th["gap"])
    return [S, M], dict(scale_scaffold=ks, scale_modifier=km)

def inset(S, M, th, which, rot):
    S, ks = _scaffold_frame(S)
    disks = empty_disks([S], 2)
    if not disks or which >= len(disks): return None
    c, r = disks[which]
    if rot: M = affine(M, ROT(math.pi))
    h = r * th["inset"] / math.sqrt(2)
    M, km = fit_box(M, (c[0] - h, c[1] - h, c[0] + h, c[1] + h))
    return [S, M], dict(scale_scaffold=ks, scale_modifier=km, disk_radius=r)

def enclose(S, M, th, boundary):
    """Scaffold inside a boundary drawn from the modifier: its convex hull outline (pointed if the modifier is)."""
    if boundary == "hull":
        from scipy.spatial import ConvexHull
        P = pts([M]); h = ConvexHull(P); V = P[h.vertices]
        V = _simplify_closed(V, 0.06 * extent([M]))
        B = dict(src=M["src"], role=M["role"], strokes=[np.vstack([V, V[:1]])], dots=[])
    else:
        B = dict(M); B["dots"] = []  # a boundary keeps the modifier's outline, not its focal mark
    B, kb = fit_box(B, (10, 10, 90, 90))
    disks = empty_disks([B], 1)
    if not disks: return None
    c, r = disks[0]; h = r * th["inset"] / math.sqrt(2)
    S, ks = fit_box(S, (c[0] - h, c[1] - h, c[0] + h, c[1] + h))
    return [S, B], dict(scale_scaffold=ks, scale_modifier=kb)

def _simplify_closed(V, tol):
    keep = [V[0]]
    for v in V[1:]:
        if np.linalg.norm(v - keep[-1]) > tol: keep.append(v)
    return np.array(keep)

def superimpose(S, M, th, rot, mirror):
    S, ks = _scaffold_frame(S)
    if rot: M = affine(M, ROT(math.pi))
    if mirror: M = affine(M, MIRROR_X)
    s = th["sup"]; M, km = fit_box(M, (50 - 40 * s, 50 - 40 * s, 50 + 40 * s, 50 + 40 * s))
    return [S, M], dict(scale_scaffold=ks, scale_modifier=km)

ANCH = {"top": (0, -1), "bottom": (0, 1), "left": (-1, 0), "right": (1, 0)}
def attach(S, M, th, anchor, pair=False):
    """Modifier attached at a scaffold extremity: its nearest point starts at the anchor (BPL 'start' relation)."""
    S, ks = _scaffold_frame(S)
    a = th["att"]; M, km = fit_box(M, (0, 0, 80 * a, 80 * a))
    out = [S]
    dirs = [ANCH[anchor]] if not pair else ([(-1, 0), (1, 0)] if anchor in ("left", "right") else [(0, -1), (0, 1)])
    for i, d in enumerate(dirs):
        d = np.array(d, float); Mi = M
        if pair and i == 1: Mi = affine(M, MIRROR_X if d[0] else MIRROR_Y)
        P = pts([S]); tip = P[np.argmax(P @ d)]
        c = (sum(bbox([Mi])) / 2)
        Mi = xform(Mi, lambda s: s - c + tip + d * 40 * a)
        Mi = slide_to([S], Mi, -d, th["gap"])
        out.append(Mi)
    return out, dict(scale_scaffold=ks, scale_modifier=km)

def replace_part(S, M, th, target):
    """Replace one scaffold part (its focal dot, or its smallest stroke) by the modifier fitted to that part's box."""
    S, ks = _scaffold_frame(S)
    if target == "dot" and S["dots"]:
        c, r = max(S["dots"], key=lambda d: d[1]); box_c, h = c, max(r * 2.2, 8)
        S = dict(S); S["dots"] = [d for d in S["dots"] if d[1] != r]
    elif target == "stroke" and len(S["strokes"]) > 1:
        i = int(np.argmin([arclen(s) for s in S["strokes"]])); s = S["strokes"][i]
        lo, hi = s.min(0), s.max(0); box_c, h = (lo + hi) / 2, max((hi - lo).max() / 2, 8)
        S = dict(S); S["strokes"] = [x for j, x in enumerate(S["strokes"]) if j != i]
    else:
        return None
    h *= th["inset"] * 1.4
    M, km = fit_box(M, (box_c[0] - h, box_c[1] - h, box_c[0] + h, box_c[1] + h))
    return [S, M], dict(scale_scaffold=ks, scale_modifier=km)

def around(S, M, th, n_max=6):
    """Emission-style attach: the modifier's own fragments (its strokes, as many as it has, up to n_max) placed
    around the scaffold outline, oriented outward. No mark count is invented: it is the donor's fragment count."""
    S, ks = _scaffold_frame(S)
    frags = sorted(M["strokes"], key=arclen)[:n_max] or [np.array([[0, 0], [1, 0]])]
    n = len(frags); P = pts([S]); c = (P.min(0) + P.max(0)) / 2
    out = [S]; ext = extent([M])
    for i, f in enumerate(frags):
        ang = -math.pi / 2 + 2 * math.pi * i / n
        d = np.array([math.cos(ang), math.sin(ang)])
        tip = P[np.argmax((P - c) @ d)]
        fr = dict(src=M["src"], role=M["role"], strokes=[f], dots=[])
        L = max(extent([fr]), 1e-6); k = 80 * th["att"] * 0.6 / L
        v = f[-1] - f[0]; a0 = math.atan2(v[1], v[0])
        fr = xform(fr, lambda s: ((s - s.mean(0)) @ ROT(ang - a0).T) * k + tip + d * 6)
        fr = slide_to([S], fr, -d, th["gap"] + 1.5)
        out.append(fr)
    return out, dict(scale_scaffold=ks, scale_modifier=80 * th["att"] * 0.6 / max(ext, 1e-6), n_marks=n)

# ------------------------------------------------------------------ operators (shared parametric transforms from creator notes)
def op_extrude(S, th):
    """Change as operator (Cube note): the scaffold gains depth - a back copy offset diagonally, corners connected."""
    S, _ = fit_box(S, (10, 22, 78, 90)); d = th.get("depth", 0.22) * 68
    B = xform(S, lambda s: s + [d, -d])
    from scipy.spatial import ConvexHull
    P = pts([S]); h = ConvexHull(P); V = P[h.vertices]
    V = _simplify_closed(V, 0.15 * extent([S]))
    # keep the hull corners (sharpest turns), up to 4
    if len(V) > 4:
        ang = [abs(np.pi - _angle(V[i - 1], V[i], V[(i + 1) % len(V)])) for i in range(len(V))]
        V = V[np.sort(np.argsort(ang)[-4:])]
    edges = [np.array([v, v + [d, -d]]) for v in V]
    # hidden-line: drop back-copy samples inside the front's hull
    hull = convex_hull_image(_grid([S]))
    Bs = []
    for s in B["strokes"]:
        s = resample(s, 0.75); q = np.clip(np.round(s).astype(int), 0, 100); vis = ~hull[q[:, 1], q[:, 0]]
        Bs += [s[a:b] for a, b in _runs(vis) if b - a > 2]
    B["strokes"] = Bs; B["dots"] = []
    E = dict(src="operator", role="operator", strokes=edges, dots=[])
    return [S, B, E]

def _angle(a, b, c):
    u, v = a - b, c - b; return math.acos(np.clip(u @ v / (np.linalg.norm(u) * np.linalg.norm(v) + 1e-9), -1, 1))

def _grid(parts):
    g = np.zeros((101, 101), bool)
    for p in parts:
        for s in p["strokes"]:
            q = np.clip(np.round(resample(s, 0.5)).astype(int), 0, 100); g[q[:, 1], q[:, 0]] = True
    return g

def _runs(mask):
    out, start = [], None
    for i, m in enumerate(mask):
        if m and start is None: start = i
        if not m and start is not None: out.append((start, i)); start = None
    if start is not None: out.append((start, len(mask)))
    return out

def op_cancel(S, th):
    """Revoke note: doubling creates subtractive interference, curved geometry survives, the core expands to a hollow sphere."""
    S, _ = _scaffold_frame(curved_only(S))
    T = affine(S, MIRROR_X, centre=(50, 50))
    A, B = S["strokes"], T["strokes"]
    from scipy.spatial import cKDTree
    def subtract(X, Y):
        if not Y: return X
        tree = cKDTree(np.vstack(Y)); out = []
        for s in X:
            s = resample(s, 0.75); far = tree.query(s)[0] > th.get("cancel", 6.0)
            out += [s[a:b] for a, b in _runs(far) if b - a > 4]
        return out
    keep = subtract(A, B) + subtract(B, A)
    r = th.get("core", 0.16) * 80
    t = np.linspace(0, 2 * np.pi, 49); ring = np.c_[50 + r * np.cos(t), 50 + r * np.sin(t)]
    tree = cKDTree(ring); keep = [s for s in keep if tree.query(s)[0].min() > 3 or arclen(s) > 25]
    return [dict(src=S["src"], role="self_interference", strokes=keep, dots=[]),
            dict(src="operator", role="operator", strokes=[ring], dots=[])]

def op_focus_ring(S, th):
    """Control note: pointed silhouette = focused order; a 3-D ring constricts the base."""
    S, _ = _scaffold_frame(S); lo, hi = bbox([S])
    def pinch(s):
        y = (s[:, 1] - lo[1]) / max(hi[1] - lo[1], 1e-6)
        w = th.get("tip", 0.25) + (1 - th.get("tip", 0.25)) * np.clip(y, 0, 1) ** 0.7
        return np.c_[50 + (s[:, 0] - 50) * w, s[:, 1]]
    S = xform(S, pinch)
    t = np.linspace(0, 2 * np.pi, 65); ring = np.c_[50 + 36 * np.cos(t), hi[1] - 4 + 7 * np.sin(t)]
    return [S, dict(src="operator", role="operator", strokes=[ring], dots=[])]

def op_mold(S, th):
    """Mold note: change directionality, introduce curves (mobility), keep main elements, remove the focal dot."""
    S, _ = _scaffold_frame(S)
    S = affine(S, ROT(math.radians(th.get("turn", 90))), centre=(50, 50))
    amp = th.get("bend", 5.0)
    def bend(s):
        s = resample(s, 1.0); v = np.diff(s, axis=0, prepend=s[:1]); n = np.c_[-v[:, 1], v[:, 0]]
        n /= np.linalg.norm(n, axis=1, keepdims=True) + 1e-9; t = np.linspace(0, 1, len(s))
        return s + n * (amp * np.sin(np.pi * t))[:, None]
    S = xform(S, bend); S["dots"] = []
    return [S]

def op_restrict(S, th):
    """Stagnancy note: reduce openness, introduce angularity, condense and move the focal point."""
    S, _ = _scaffold_frame(S); tol = th.get("angular", 4.0)
    def rdp(s):
        s = resample(s, 0.75)
        if len(s) < 3: return s
        a, b = s[0], s[-1]; ab = b - a; L = np.linalg.norm(ab) + 1e-9
        w = s - a; d = (np.abs(ab[0] * w[:, 1] - ab[1] * w[:, 0]) / L) if L > 1e-3 else np.linalg.norm(w, axis=1)
        i = int(d.argmax())
        if d[i] > tol: return np.vstack([rdp(s[:i + 1])[:-1], rdp(s[i:])])
        return np.array([a, b])
    st = [rdp(s) for s in S["strokes"]]
    # close openness: join each open stroke's end to the nearest end of another stroke if close
    ends = [(i, e) for i, s in enumerate(st) if not is_closed(s) for e in (0, -1)]
    joins = []
    for i, e in ends:
        p = st[i][e]; best = None
        for j, f in ends:
            if j == i: continue
            q = st[j][f]; dd = np.linalg.norm(p - q)
            if dd < th.get("close", 25) and (best is None or dd < best[0]): best = (dd, q)
        if best is not None: joins.append(np.array([p, best[1]]))
    S = dict(S); S["strokes"] = st + joins[: max(1, len(joins) // 2)]
    S = affine(S, np.eye(2) * th.get("condense", 0.85), centre=(50, 50))
    lo, hi = bbox([S]); S["dots"] = [(np.array([lo[0] + 0.3 * (hi[0] - lo[0]), lo[1] + 0.68 * (hi[1] - lo[1])]), r * 0.8) for c, r in S["dots"]]
    return [S]

def op_radiate(S, th):
    """Sun note: Manifest draws out Order's circular parts and pushes its fragments outward."""
    S, _ = _scaffold_frame(S)
    closed = [s for s in S["strokes"] if is_closed(s)]
    core = max(closed, key=arclen) if closed else max(S["strokes"], key=arclen)
    frags = [s for s in S["strokes"] if s is not core]
    c = core.mean(0); r = th.get("core_r", 0.28) * 80
    t = np.linspace(0, 2 * np.pi, 65); ring = np.c_[50 + r * np.cos(t), 50 + r * np.sin(t)]
    out = [dict(src=S["src"], role="circular part drawn out", strokes=[ring], dots=S["dots"][:1] and [(np.array([50., 50.]), S["dots"][0][1])])]
    n = len(frags)
    for i, f in enumerate(frags):
        ang = -math.pi / 2 + 2 * math.pi * i / max(n, 1); d = np.array([math.cos(ang), math.sin(ang)])
        v = f[-1] - f[0]; a0 = math.atan2(v[1], v[0]); L = max(np.ptp(f, 0).max(), 1e-6)
        k = th.get("frag", 0.22) * 80 / L
        g = ((f - f.mean(0)) @ ROT(ang - a0).T) * k + 50 + d * (r + 6 + th.get("frag", 0.22) * 40)
        out.append(dict(src=S["src"], role="fragment pushed outward", strokes=[g], dots=[]))
    return out

OPS = dict(extrude=op_extrude, cancel=op_cancel, focus_ring=op_focus_ring, mold=op_mold, restrict=op_restrict, radiate=op_radiate)
