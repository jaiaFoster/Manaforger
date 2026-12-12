"""Grouped leave-one-out fitting of per-family theta. For test recipe r the training set excludes: r itself,
every recipe sharing a parent with r, every recipe that uses r's child as a parent, and all sealed recipes."""
import numpy as np
from . import compose as C

def eligible(r, q):
    return (q["name"] != r["name"] and q["split"] != "sealed"
            and not ({q["a"], q["b"]} & {r["a"], r["b"]}) and r["name"] not in (q["a"], q["b"]))

def group(rec):
    return C.FIT_GROUP.get(C.plan(rec)["family"])

def theta_value(grid_q, th, keys):
    """Mean score of q's selected candidates whose theta agrees with th on the shared keys."""
    v = [e["score"][0] for e in grid_q.values() if e is not None and all(e["theta"].get(k) == th.get(k) for k in keys)]
    return float(np.mean(v)) if v else None

def fit_theta(r, all_recs, grid):
    """Returns (theta_index, theta, n_train, train_names)."""
    fam = C.plan(r)["family"]; g = C.FIT_GROUP.get(fam); thetas = C.grid(fam)
    if g is None or len(thetas) == 1:
        return 0, thetas[0], 0, []
    train = [q for q in all_recs if eligible(r, q) and group(q) == g and q["name"] in grid]
    keys_r = set(C.GRIDS[fam])
    best = None
    for k, th in enumerate(thetas):
        vals = []
        for q in train:
            keys = keys_r & set(C.GRIDS[C.plan(q)["family"]])
            v = theta_value(grid[q["name"]], th, keys)
            if v is not None: vals.append(v)
        m = float(np.mean(vals)) if vals else -1
        if best is None or m > best[0]: best = (m, k, th)
    return best[1], best[2], len(train), [q["name"] for q in train]
