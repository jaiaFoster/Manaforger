"""Diagnostic metrics reported beside (never folded into) the approved score."""
import numpy as np
from scipy.ndimage import label, map_coordinates
from scipy import fft as sfft
from .common import SG, NAME, ID, prep_original, score
from .graphs import glyph

# ---------------------------------------------------------------- topology
def _deg(sk):
    k = np.ones((3, 3), int); k[1, 1] = 0
    from scipy.ndimage import convolve
    return convolve(sk.astype(int), k, mode="constant") * sk

def topology(prepared):
    strokes, dist = prepared
    sk = dist == 0
    deg = _deg(sk)
    endpoints = int(((deg == 1) & sk).sum())
    jl, junctions = label((deg >= 3) & sk, np.ones((3, 3)))
    _, comps = label(strokes, np.ones((3, 3)))
    bl, nb = label(~strokes)  # 4-connected background
    border = set(np.unique(np.r_[bl[0], bl[-1], bl[:, 0], bl[:, -1]]))
    sizes = np.bincount(bl.ravel())
    loops = sum(1 for i in range(1, nb + 1) if i not in border and sizes[i] >= 30)
    return dict(junctions=int(junctions), endpoints=endpoints, loops=int(loops), components=int(comps))

def topo_error(t_gen, t_orig):
    return {f"d_{k}": abs(t_gen[k] - t_orig[k]) for k in ("junctions", "endpoints", "loops", "components")}

def cldice(gen, orig):
    (vg, dg), (vo, do) = gen, orig
    sg, so = dg == 0, do == 0
    tprec = (sg & vo).sum() / max(sg.sum(), 1); tsens = (so & vg).sum() / max(so.sum(), 1)
    return float(2 * tprec * tsens / max(tprec + tsens, 1e-9))

def profile_w1(gen, orig):
    out = []
    for ax in (0, 1):
        p = gen[0].sum(ax).astype(float); q = orig[0].sum(ax).astype(float)
        p /= max(p.sum(), 1); q /= max(q.sum(), 1)
        out.append(np.abs(np.cumsum(p) - np.cumsum(q)).sum() / len(p))
    return float(np.mean(out))

def child_rank(gen, true_name, originals_prepared):
    s = {n: score(gen, p)[0] for n, p in originals_prepared.items()}
    order = sorted(s, key=lambda n: -s[n])
    return order.index(true_name) + 1

# ---------------------------------------------------------------- parent recoverability
R = 64                     # working frame (the score's 256 frame / 4)
TAU = SG.TAU * R / SG.S    # same physical tolerance as the approved score
SCALES = (1.0, 0.72, 0.5)
REC_T = 0.70               # a part counts as recovered at mean exp(-d/tau) >= 0.70
MIN_PART = 10.0            # parts shorter than this (units, at parent extent 80) are ignored

def _frame(strokes, dots):
    pts = np.vstack(strokes + [np.array([c - r, c + r]) for c, r in dots])
    lo, hi = pts.min(0), pts.max(0); c = (lo + hi) / 2; ext = max((hi - lo).max(), 1e-6)
    inner = R * (1 - 2 * SG.MARGIN)
    return lambda p: (np.asarray(p) - c) / ext * inner + R / 2, ext

_parts = {}
def parts(name):
    """Parent parts: strokes of its stroke graph (specks dropped), as point sets in the R frame."""
    if name in _parts: return _parts[name]
    strokes, dots = glyph(name, drop_specks=True)
    if not strokes: _parts[name] = []; return []
    f, ext = _frame(strokes, dots)
    out = []
    for s in strokes:
        L = np.linalg.norm(np.diff(s, axis=0), axis=1).sum()
        if L * 80 / ext < MIN_PART: continue
        out.append((f(s), L))
    _parts[name] = out
    return out

def _variants(P):
    c = np.array([R / 2, R / 2])
    for sc in SCALES:
        for rot in range(4):
            for mir in (False, True):
                Q = (P - c) * sc
                if mir: Q = Q * [-1, 1]
                for _ in range(rot): Q = Q @ np.array([[0, -1], [1, 0]])
                yield Q + c

def _mask(Q):
    m = np.zeros((R, R)); q = np.round(Q).astype(int)
    q = q[(q[:, 0] >= 0) & (q[:, 0] < R) & (q[:, 1] >= 0) & (q[:, 1] < R)]
    m[q[:, 1], q[:, 0]] = 1
    return m

def child_field(prepared):
    """exp(-d/tau) of the child's distance-to-skeleton, downsampled to the R frame."""
    d = prepared[1]
    yy, xx = np.mgrid[0:R, 0:R] * (SG.S / R) + (SG.S / R - 1) / 2
    dd = map_coordinates(d, [yy, xx], order=1) * R / SG.S
    return np.exp(-dd / TAU)

def containment(name, field_fft, cache=None):
    """Length-weighted part containment of rune `name` in the child, and fraction recovered."""
    key = name
    if cache is not None and key in cache: return cache[key]
    P = parts(name)
    if not P: return (0.0, 0.0)
    best = []
    for pts, L in P:
        masks = np.stack([_mask(Q) for Q in _variants(pts)])
        n = masks.reshape(len(masks), -1).sum(1)
        # correlation via FFT on a 2R padded grid: value at shift = sum(mask(x) * field(x+shift))
        Mf = sfft.rfft2(masks[:, ::-1, ::-1], s=(2 * R, 2 * R), workers=-1)
        corr = sfft.irfft2(Mf * field_fft[None], s=(2 * R, 2 * R), workers=-1)
        val = corr.reshape(len(masks), -1).max(1) / np.maximum(n, 1)
        best.append((float(val.max()), L))
    v = np.array(best)
    c = float((v[:, 0] * v[:, 1]).sum() / v[:, 1].sum()); fr = float(((v[:, 0] >= REC_T) * v[:, 1]).sum() / v[:, 1].sum())
    if cache is not None: cache[key] = (c, fr)
    return c, fr

def field_fft(prepared):
    return sfft.rfft2(child_field(prepared), s=(2 * R, 2 * R), workers=-1)

def recoverability(prepared, parents, operator_parents=(), all_names=None, rng_names=None):
    """For each non-operator parent: containment, fraction recovered, rank among all runes, margin over random non-parents."""
    F = field_fft(prepared); cache = {}
    out = {}
    pool = all_names or []
    rank_scores = {n: containment(n, F, cache)[0] for n in pool} if pool else {}
    for p in parents:
        if p in operator_parents: continue
        c, fr = containment(p, F, cache)
        rk = 1 + sum(1 for n, v in rank_scores.items() if v > c and n != p) if rank_scores else None
        rnd = [containment(n, F, cache)[0] for n in (rng_names or [])]
        out[p] = dict(containment=c, frac_recovered=fr, rank=rk, margin=(c - float(np.mean(rnd))) if rnd else None)
    return out
