#!/usr/bin/env python3
"""
perf_compare.py: Statistical A/B comparison engine for `perf.sh compare`.

Evaluates alternating pairs of SpeedTest JSON runs (A vs B) using paired differences,
exact two-sided sign-flip permutation p-value, Student-t 95% confidence interval, and
equivalence testing (decides FASTER, SLOWER, NO DIFFERENCE, or NEED MORE RUNS).

Usage:
  python Game/Tools/perf_compare.py --a a1.json a2.json ... --b b1.json b2.json ... [--min-pairs 3] [--max-pairs 8] [--equiv-pct 2.0] [--noise noise.jsonl] [--json out.json]
"""
import argparse
import json
import math
import os
import statistics
import sys


# Two-sided t critical values for 95% CI (alpha=0.05) by df
T_CRIT_95 = {
    1: 12.706, 2: 4.303, 3: 3.182, 4: 2.776, 5: 2.571, 6: 2.447, 7: 2.365,
    8: 2.306, 9: 2.262, 10: 2.228, 12: 2.179, 15: 2.131, 20: 2.086, 30: 2.042,
}


def t_crit(df):
    if df <= 0:
        return 12.706
    if df in T_CRIT_95:
        return T_CRIT_95[df]
    for k in sorted(T_CRIT_95):
        if k >= df:
            return T_CRIT_95[k]
    return 1.96


def exact_paired_permutation_p(diffs):
    """Exact two-sided paired sign-flip permutation p-value (exact up to n=16)."""
    n = len(diffs)
    if n == 0:
        return 1.0
    obs = abs(sum(diffs))
    if obs == 0.0:
        return 1.0
    if n <= 16:
        total = 1 << n
        ge = 0
        for mask in range(total):
            s = 0.0
            for i, d in enumerate(diffs):
                s += d if (mask & (1 << i)) else -d
            if abs(s) >= obs - 1e-12:
                ge += 1
        return ge / total
    # Normal approximation for n > 16
    mean = sum(diffs) / n
    sd = statistics.stdev(diffs)
    if sd == 0:
        return 0.0
    z = abs(mean) / (sd / math.sqrt(n))
    return math.erfc(z / math.sqrt(2.0))


def load_scenes(paths):
    by_scene = {}
    for p in paths:
        data = json.load(open(p, encoding="utf-8-sig"))
        for s in data.get("scenes", []):
            if s.get("skipped"):
                continue
            by_scene.setdefault(s["name"], []).append(s)
    return by_scene


def paired_stats(vals_a, vals_b):
    n = min(len(vals_a), len(vals_b))
    if n == 0:
        return None
    a = vals_a[:n]
    b = vals_b[:n]
    # Positive delta means B saved time (lower ms) or gained FPS depending on caller; here we use (A - B) for ms!
    diffs = [x - y for x, y in zip(a, b)]
    mean_a = statistics.mean(a)
    mean_b = statistics.mean(b)
    mean_d = statistics.mean(diffs)
    sd_d = statistics.stdev(diffs) if n > 1 else 0.0
    se_d = sd_d / math.sqrt(n) if n > 1 else 0.0
    ci95 = t_crit(n - 1) * se_d if n > 1 else 0.0
    pct = (mean_d / mean_a * 100.0) if mean_a else 0.0
    ci_pct = (ci95 / mean_a * 100.0) if mean_a else 0.0
    p_val = exact_paired_permutation_p(diffs)
    return {
        "n": n,
        "a_mean": round(mean_a, 3),
        "b_mean": round(mean_b, 3),
        "a_values": [round(x, 2) for x in a],
        "b_values": [round(x, 2) for x in b],
        "saved_ms": round(mean_d, 3),
        "saved_pct": round(pct, 2),
        "ci95_ms": round(ci95, 3),
        "ci95_pct": round(ci_pct, 2),
        "p_value": round(p_val, 4),
    }


def decide(st, min_pairs, max_pairs, equiv_pct, equiv_ms):
    n = st["n"]
    lo = st["saved_ms"] - st["ci95_ms"]
    hi = st["saved_ms"] + st["ci95_ms"]
    lo_pct = st["saved_pct"] - st["ci95_pct"]
    hi_pct = st["saved_pct"] + st["ci95_pct"]

    if n < min_pairs:
        return "NEED_MORE", f"only {n}/{min_pairs} pairs so far"

    # Statistically certain difference: 95% CI excludes 0, exceeds tiny noise floor, and permutation p agrees
    p_limit = 0.25 if n <= 3 else 0.125 if n == 4 else 0.05
    if lo > 0.0 and st["saved_ms"] >= 0.08 and st["p_value"] <= p_limit:
        return "FASTER", f"B saves {st['saved_ms']:+.2f} ms ({st['saved_pct']:+.1f}% +- {st['ci95_pct']:.1f}%, p={st['p_value']:.4f})"
    if hi < 0.0 and st["saved_ms"] <= -0.08 and st["p_value"] <= p_limit:
        return "SLOWER", f"B costs {-st['saved_ms']:.2f} ms ({st['saved_pct']:+.1f}% +- {st['ci95_pct']:.1f}%, p={st['p_value']:.4f})"

    # Equivalence: entire 95% CI lies within +-equiv bound -> honestly no meaningful difference
    if max(abs(lo_pct), abs(hi_pct)) <= equiv_pct or max(abs(lo), abs(hi)) <= equiv_ms:
        return "NO_DIFFERENCE", f"95% CI [{lo_pct:+.1f}%, {hi_pct:+.1f}%] inside +-{equiv_pct:.1f}% (diff {st['saved_ms']:+.2f} ms)"

    if n >= max_pairs:
        return "NO_DIFFERENCE_NOISY", f"max {max_pairs} pairs reached; diff {st['saved_ms']:+.2f} ms +- {st['ci95_ms']:.2f} ms includes 0"
    return "NEED_MORE", f"CI [{lo_pct:+.1f}%, {hi_pct:+.1f}%] still crosses 0 / +-{equiv_pct:.1f}%"


def main():
    ap = argparse.ArgumentParser(description="Sequential paired statistical benchmark comparison")
    ap.add_argument("--label-a", default="A")
    ap.add_argument("--label-b", default="B")
    ap.add_argument("--a", nargs="+", required=True)
    ap.add_argument("--b", nargs="+", required=True)
    ap.add_argument("--min-pairs", type=int, default=3)
    ap.add_argument("--max-pairs", type=int, default=8)
    ap.add_argument("--equiv-pct", type=float, default=2.0)
    ap.add_argument("--equiv-ms", type=float, default=0.18)
    ap.add_argument("--noise", default=None, help="Optional JSONL noise log per run")
    ap.add_argument("--json", default=None, help="Optional JSON output summary")
    args = ap.parse_args()

    scenes_a = load_scenes(args.a)
    scenes_b = load_scenes(args.b)
    common = [k for k in scenes_a if k in scenes_b]
    if not common:
        print("No common scenes between A and B.", file=sys.stderr)
        sys.exit(2)

    noise_rows = []
    if args.noise and os.path.isfile(args.noise):
        for line in open(args.noise, encoding="utf-8-sig"):
            line = line.strip()
            if line:
                try:
                    noise_rows.append(json.loads(line))
                except json.JSONDecodeError:
                    pass

    all_done = True
    results = {}
    first_meta = json.load(open(args.a[0], encoding="utf-8-sig")) if args.a and os.path.isfile(args.a[0]) else {}
    sp_meta = first_meta.get("screen_percentage") or first_meta.get("resolution_quality") or 0
    res_note = f" | render {sp_meta:.0f}% ({first_meta.get('internal_res_x',0)}x{first_meta.get('internal_res_y',0)})" if sp_meta else ""
    print(f"=== COMPARE: {args.label_a} (A) vs {args.label_b} (B) — {min(len(args.a), len(args.b))} pairs{res_note} ===")
    print(f"{'scene':<16} {'A->B fps':>13} {'A ms':>6} {'B ms':>6} {'saved':>7} {'+-ci95':>6} {'%':>6} {'1%low':>7} {'G/D/GPU saved':>19}  verdict")
    for sc in common:
        la, lb = scenes_a[sc], scenes_b[sc]
        st_frame = paired_stats([x["avg_ms"] for x in la], [x["avg_ms"] for x in lb])
        st_low1 = paired_stats([x["low_1_ms"] for x in la], [x["low_1_ms"] for x in lb])
        st_game = paired_stats([x["game_avg_ms"] for x in la], [x["game_avg_ms"] for x in lb])
        st_draw = paired_stats([x["draw_avg_ms"] for x in la], [x["draw_avg_ms"] for x in lb])
        st_gpu = paired_stats([x["gpu_avg_ms"] for x in la], [x["gpu_avg_ms"] for x in lb])
        verdict, detail = decide(st_frame, args.min_pairs, args.max_pairs, args.equiv_pct, args.equiv_ms)
        if verdict == "NEED_MORE":
            all_done = False
        results[sc] = {
            "verdict": verdict,
            "detail": detail,
            "frame": st_frame,
            "low_1": st_low1,
            "game": st_game,
            "draw": st_draw,
            "gpu": st_gpu,
        }
        fps_a = 1000.0 / st_frame["a_mean"] if st_frame["a_mean"] > 0.01 else 0.0
        fps_b = 1000.0 / st_frame["b_mean"] if st_frame["b_mean"] > 0.01 else 0.0
        gdg = f"{st_game['saved_ms']:+.2f}/{st_draw['saved_ms']:+.2f}/{st_gpu['saved_ms']:+.2f}"
        print(
            f"{sc:<16} {fps_a:5.1f}->{fps_b:<5.1f} {st_frame['a_mean']:6.2f} {st_frame['b_mean']:6.2f} "
            f"{st_frame['saved_ms']:+7.2f} {st_frame['ci95_ms']:6.2f} {st_frame['saved_pct']:+5.1f}% "
            f"{st_low1['saved_ms']:+7.2f} {gdg:>19}  {verdict}: {detail}"
        )

    gpu_warn = []
    if noise_rows:
        cpus = [r.get("cpu_pct", 0) for r in noise_rows if isinstance(r.get("cpu_pct"), (int, float))]
        mems = [r.get("free_mb", 0) for r in noise_rows if isinstance(r.get("free_mb"), (int, float))]
        gpus = [r.get("gpu_3d_pct", 0) for r in noise_rows if isinstance(r.get("gpu_3d_pct"), (int, float))]
        gpu_busy_rows = [r for r in noise_rows if r.get("gpu_busy") or r.get("gpu_3d_pct", 0) >= 5.0]
        gpu_str = f", GPU 3D avg {statistics.mean(gpus):.1f}% (max {max(gpus):.1f}%)" if gpus else ""
        if cpus:
            print(f"PC noise across {len(noise_rows)} runs: CPU avg {statistics.mean(cpus):.1f}% (max {max(cpus):.1f}%){gpu_str}, free RAM min {min(mems):.0f} MB")
        if gpu_busy_rows:
            for r in gpu_busy_rows:
                for g in r.get("gpu_top", [])[:2]:
                    tag = f"{g.get('name')}({g.get('engine')}:{g.get('pct', 0):.0f}%)"
                    if tag not in gpu_warn:
                        gpu_warn.append(tag)
            print(f"WARNING: Background GPU load >= 5% on {len(gpu_busy_rows)}/{len(noise_rows)} runs: {', '.join(gpu_warn[:4])}!")
            print("         Absolute GPU/FPS numbers are slowed down; paired ABBA diffs stay valid only if load was constant across A and B.")

    out = {
        "label_a": args.label_a,
        "label_b": args.label_b,
        "pairs": min(len(args.a), len(args.b)),
        "settled": all_done,
        "scenes": results,
        "noise": noise_rows,
        "gpu_busy_warning": gpu_warn[:4],
    }
    if args.json:
        with open(args.json, "w", encoding="utf-8") as fh:
            json.dump(out, fh, indent=2)

    # Exit 0 when statistically settled (FASTER / SLOWER / NO_DIFFERENCE), exit 10 when more pairs are needed
    sys.exit(0 if all_done else 10)


if __name__ == "__main__":
    main()
