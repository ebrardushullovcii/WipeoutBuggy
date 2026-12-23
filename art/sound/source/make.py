"""python make.py effects [name ...]   makes effects (all, or only those whose name starts like this)"""
import os, sys, time
for v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "VECLIB_MAXIMUM_THREADS", "NUMBA_NUM_THREADS"):
    os.environ.setdefault(v, "1")
from concurrent.futures import ProcessPoolExecutor
import library as effects
from core import save, quiet


def one(job):
    k, i = job
    e = effects.LIST[k]
    try:
        save(effects.files(e)[i], effects.build(e, i))
    except Exception as x:
        import traceback
        at = traceback.extract_tb(x.__traceback__)[-1]
        return f"BROKEN {e['name']} {i + 1}: {type(x).__name__} {x} in line {at.lineno} of {os.path.basename(at.filename)}"
    return e["name"]


if __name__ == "__main__":
    want = sys.argv[1:]
    jobs = [(k, i) for k, e in enumerate(effects.LIST) for i in range(e["versions"])
            if not want or any(e["name"].startswith(w) for w in want)]
    t = time.time()
    with ProcessPoolExecutor(int(os.environ.get("WORKERS", 2)), initializer=quiet) as pool:
        done = list(pool.map(one, jobs, chunksize=2))
    broken = [d for d in done if d.startswith("BROKEN")]
    if broken: print("\n".join(broken))
    print(f"{len(done) - len(broken)} files, {len(set(done))} sounds, {time.time() - t:.0f} s")
