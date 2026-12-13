"""Stage 1: generate every non-sealed recipe at every theta of its family; record the target-free selection and,
separately (for LOO fitting only), the selected candidate's approved score against its own hand-drawn child."""
import sys, pickle, time, warnings; warnings.filterwarnings("ignore")
from multiprocessing import Pool
from mf.common import recipes, prep, prep_original, score, OUT
from mf import compose as C

def job(args):
    rec, k, th = args
    p, best, cands = C.generate(rec, th)
    if best is None: return (rec["name"], k, None)
    sc = score(prep(best["svg"]), prep_original(rec["rid"]))  # evaluation/fitting only, after selection
    return (rec["name"], k, dict(theta=th, svg=best["svg"], info=best["info"], terms=best["terms"], sel=best["sel"],
                                  score=sc, n_cands=len(cands)))

if __name__ == "__main__":
    include_sealed = "--final" in sys.argv
    recs = [r for r in recipes() if (r["split"] == "sealed") == include_sealed or (include_sealed and "--all" in sys.argv)]
    jobs = [(r, k, th) for r in recs for k, th in enumerate(C.grid(C.plan(r)["family"]))]
    t = time.time(); res = {}
    with Pool(4) as pool:
        for n, k, v in pool.imap_unordered(job, jobs, chunksize=2):
            res.setdefault(n, {})[k] = v
    out = OUT / ("grid_sealed.pkl" if include_sealed else "grid_dev.pkl")
    pickle.dump(res, open(out, "wb"))
    print(len(jobs), "jobs", "%.0fs" % (time.time() - t), "->", out)
