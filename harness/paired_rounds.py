#!/usr/bin/env python3
"""Paired 8-map balance & step-by-step comparison between base and head harness binaries."""
import argparse
import concurrent.futures
import csv
import json
import math
import os
import random
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parent
sys.path.insert(0, str(HERE))
import scenario

MAP_ORDER = ["Coast", "Redwater", "Dam", "Ship", "Corn", "Airport", "Ski", "Moon"]
# Career progression from docs/numbers-13.md: (garage_points, open_tower_kinds, picked_slots)
CAREER = {
    "Coast":    (0,    4, 4),
    "Redwater": (1400, 7, 4),
    "Dam":      (2600, 10, 5),
    "Ship":     (3800, 12, 5),
    "Corn":     (5000, 14, 5),
    "Airport":  (6200, 15, 5),
    "Ski":      (7400, 15, 5),
    "Moon":     (8600, 15, 5),
}
TOWER_ORDER = [r["Name"] for r in csv.DictReader(open(REPO / "data" / "towers.csv", encoding="utf-8-sig"))]
GARAGE_COSTS = []
for _r in csv.DictReader(open(REPO / "data" / "garage_upgrades.csv", encoding="utf-8-sig")):
    if _r["Car"] == "Buggy":
        GARAGE_COSTS.append((int(_r["Cost"]), _r["Part"], int(_r["Level"])))


def career_levels(points):
    levels = {"Engine": 0, "Suspension": 0, "Tires": 0, "Armor": 0}
    left = points
    while True:
        candidates = []
        for cost, part, lvl in GARAGE_COSTS:
            if lvl == levels[part] + 1 and cost <= left:
                candidates.append((cost, part, lvl))
        if not candidates:
            break
        candidates.sort()
        cost, part, lvl = candidates[0]
        levels[part] = lvl
        left -= cost
    return levels


def pick_towers(map_name, seed):
    _, open_n, slots = CAREER[map_name]
    pool = TOWER_ORDER[:open_n]
    if open_n <= slots:
        return list(pool)
    rng = random.Random(seed * 10007 + MAP_ORDER.index(map_name) * 97 + 13)
    must = ["WaterCannon", "Freezer"]
    rest = [t for t in pool if t not in must]
    chosen = must + rng.sample(rest, slots - len(must))
    return chosen


def make_job(map_name, difficulty, robot, seed, fps=0, checksum=0):
    player_line = "goal builder, goal paths 1, goal wallet 1" if robot == "goal" else "expert"
    pts, _, _ = CAREER[map_name]
    picked = pick_towers(map_name, seed)
    text = (
        f"name: pair\n"
        f"map: {map_name}\n"
        f"difficulty: {difficulty}\n"
        f"waves: all\n"
        f"rounds: 1\n"
        f"garage: 0\n"
        f"bring: {' '.join(picked)}\n"
        + (f"fps: {fps}\n" if fps else "")
        + (f"checksum: {checksum}\n" if checksum else "")
        + f"\n[run]\nplayer: {player_line}\n"
    )
    job = scenario.parse(text, "pair")["jobs"][0]
    job["state"]["levels"] = career_levels(pts)
    job["state"]["picked"] = picked
    job["state"]["kinds"] = picked
    job["seeds"] = [seed]
    job["workers"] = 1
    return job


def run_batch(play_bin, maps_dir, job, timeout=2400, env_extra=None):
    with tempfile.TemporaryDirectory(prefix="wb-pair-") as td:
        out = Path(td)
        jf = out / "job.json"
        jf.write_text(json.dumps(job), encoding="utf-8")
        env = {**os.environ, "HARNESS_LOG": "0", **(env_extra or {})}
        r = subprocess.run(
            [str(play_bin), "job", str(REPO), str(maps_dir), str(jf), str(out)],
            capture_output=True, text=True, env=env, timeout=timeout,
        )
        got = {}
        for s in job["seeds"]:
            res_file = out / f"{s}.json"
            if not res_file.exists():
                raise RuntimeError(f"Missing output for {job['map']} seed {s} rc={r.returncode}: {r.stderr[-400:]}")
            got[s] = json.loads(res_file.read_text(encoding="utf-8"))
        return got


def run_one(play_bin, maps_dir, job, env_extra=None):
    return run_batch(play_bin, maps_dir, job, timeout=900, env_extra=env_extra)[job["seeds"][0]]


DECOY_MERGES = ("DunkTank", "FreeSamples", "WackyWalter", "BugZapper")
DECOY_LOADOUT = ["Decoy", "WaterCannon", "Freezer", "GiantFan", "LightningTower"]


def run_pair_batch(args):
    base_bin = Path(args.base).resolve()
    head_bin = Path(args.head).resolve()
    maps_dir = Path(args.maps).resolve()
    seeds = list(range(args.seed_start, args.seed_start + args.count))
    robots = ["expert", "goal"] if args.robot == "both" else [args.robot]
    modes = ["decoy", "decoy-merge"] if args.mode == "decoy-both" else [args.mode]
    rows = []
    for mode in modes:
        for rob in robots:
            first_picked = DECOY_LOADOUT if mode != "normal" else pick_towers(args.map, seeds[0])
            job = make_job(args.map, args.difficulty, rob, seeds[0], fps=args.fps)
            job["fast"] = True
            job["steps"] = 2
            job["seeds"] = seeds
            job["workers"] = args.workers
            if mode == "decoy-merge":
                job["player"]["pairs"] = True
            each = {}
            picked_by_seed = {}
            for s in seeds:
                p = list(DECOY_LOADOUT) if mode != "normal" else pick_towers(args.map, s)
                picked_by_seed[s] = p
                each[str(s)] = {"state": {"picked": p, "kinds": p}}
            job["each"] = each
            base_res = run_batch(base_bin, maps_dir, job)
            head_res = run_batch(head_bin, maps_dir, job)
            for s in seeds:
                b = base_res[s]
                h = head_res[s]
                b_stands = {x.get("kind") for x in b.get("stands", [])}
                h_stands = {x.get("kind") for x in h.get("stands", [])}
                b_merge = b.get("merged_into", "") or ""
                h_merge = h.get("merged_into", "") or ""
                dm_set = set(DECOY_MERGES)
                b_dm = b_merge if b_merge in dm_set else next((k for k in DECOY_MERGES if k in b_stands), "")
                h_dm = h_merge if h_merge in dm_set else next((k for k in DECOY_MERGES if k in h_stands), "")
                b_cb = b.get("car_beat") or {}
                h_cb = h.get("car_beat") or {}
                b_wl = b.get("weapon_levels") or {}
                h_wl = h.get("weapon_levels") or {}
                def has_w(name):
                    return (name in b_cb) or (name in h_cb) or (name in b_wl) or (name in h_wl)
                rows.append({
                    "group": mode,
                    "map": args.map,
                    "difficulty": args.difficulty,
                    "robot": rob,
                    "seed": s,
                    "has_decoy": "Decoy" in picked_by_seed[s],
                    "built_decoy": ("Decoy" in b_stands) or ("Decoy" in h_stands),
                    "decoy_merge": b_dm or h_dm,
                    "has_merged": bool(b_merge or h_merge),
                    "has_pan": has_w("FryingPan"),
                    "has_sunscreen": has_w("SunscreenSlick"),
                    "has_popcorn": has_w("PopcornCannon"),
                    "has_seagull": has_w("SeagullSwarm"),
                    "has_slip": has_w("SlipAndSlide"),
                    "base_won": b.get("result") == "won",
                    "head_won": h.get("result") == "won",
                    "base_res": b.get("result"),
                    "head_res": h.get("result"),
                    "base_wave": b.get("reached", 0),
                    "head_wave": h.get("reached", 0),
                    "base_tank": b.get("tank", 0.0),
                    "head_tank": h.get("tank", 0.0),
                    "base_kills": b.get("kills", 0),
                    "head_kills": h.get("kills", 0),
                    "base_car_dmg": b.get("car_damage", 0.0),
                    "head_car_dmg": h.get("car_damage", 0.0),
                    "base_tow_dmg": b.get("tower_damage", 0.0),
                    "head_tow_dmg": h.get("tower_damage", 0.0),
                    "base_err": bool(b.get("broke")),
                    "head_err": bool(h.get("broke")),
                })
    Path(args.out).write_text(json.dumps(rows, indent=1), encoding="utf-8")
    bw = sum(r["base_won"] for r in rows)
    hw = sum(r["head_won"] for r in rows)
    disc = sum(r["base_won"] != r["head_won"] for r in rows)
    print(f"{args.map} {args.difficulty} ({args.robot}, {args.mode}): base {bw}/{len(rows)}, head {hw}/{len(rows)}, discordant {disc}")


def run_trace(args):
    base_bin = Path(args.base).resolve()
    head_bin = Path(args.head).resolve()
    maps_dir = Path(args.maps).resolve()
    fields = ["all", "core", "car", "surf", "tow", "load", "rng"]
    env_extra = {"HARNESS_CHECKSUM": "1", "HARNESS_CHECKSUM_DETAIL": "1"}
    configs = [(m, 60) for m in MAP_ORDER] + [("Coast", 120), ("Dam", 120)]

    def trace_one(cfg):
        m, fps = cfg
        job = make_job(m, "Medium", "expert", args.seed, fps=fps, checksum=1)
        b = run_one(base_bin, maps_dir, job, env_extra=env_extra)
        h = run_one(head_bin, maps_dir, job, env_extra=env_extra)
        bc = b.get("checksums", [])
        hc = h.get("checksums", [])
        first_diff = None
        for i in range(min(len(bc), len(hc))):
            if bc[i] != hc[i]:
                step = bc[i][0]
                diff_cols = [fields[k] for k in range(len(fields)) if bc[i][k + 1] != hc[i][k + 1]]
                first_diff = {
                    "step": step,
                    "seconds": round(step / float(fps), 3),
                    "cols": diff_cols,
                    "base_row": bc[i],
                    "head_row": hc[i],
                }
                break
        if first_diff is None and len(bc) != len(hc):
            step = min(len(bc), len(hc))
            first_diff = {"step": step, "seconds": round(step / float(fps), 3), "cols": ["length"], "base_len": len(bc), "head_len": len(hc)}
        bwaves = b.get("waves", [])
        hwaves = h.get("waves", [])
        first_wave_diff = None
        for wi in range(min(len(bwaves), len(hwaves))):
            if bwaves[wi] != hwaves[wi]:
                first_wave_diff = {"wave": wi + 1, "base": bwaves[wi], "head": hwaves[wi]}
                break
        row = {
            "map": m,
            "fps": fps,
            "seed": args.seed,
            "base_result": b.get("result"),
            "head_result": h.get("result"),
            "base_kills": b.get("kills"),
            "head_kills": h.get("kills"),
            "base_tank": round(b.get("tank", 0.0), 4),
            "head_tank": round(h.get("tank", 0.0), 4),
            "steps_base": len(bc),
            "steps_head": len(hc),
            "first_diff": first_diff,
            "first_wave_diff": first_wave_diff,
        }
        print(f"TRACE {m} @{fps}fps: base={b.get('result')}({b.get('kills')}k) head={h.get('result')}({h.get('kills')}k) first_diff={first_diff['step'] if first_diff else 'IDENTICAL'} {first_diff['cols'] if first_diff else ''}", flush=True)
        return row

    with concurrent.futures.ThreadPoolExecutor(max_workers=4) as ex:
        results = list(ex.map(trace_one, configs))
    Path(args.out).write_text(json.dumps(results, indent=2), encoding="utf-8")


def paired_stats(rows):
    n = len(rows)
    if not n:
        return (0, 0, 0, 0, 0, 0.0, 0.0, 0.0, 0.0)
    bw = sum(r["base_won"] for r in rows)
    hw = sum(r["head_won"] for r in rows)
    n10 = sum(r["base_won"] and not r["head_won"] for r in rows)  # base won, head lost
    n01 = sum(not r["base_won"] and r["head_won"] for r in rows)  # base lost, head won
    diff = (hw - bw) / n
    var = ((n01 + n10) - (n01 - n10) ** 2 / n) / (n * n)
    ci95 = 1.96 * math.sqrt(max(var, 0.0))
    return (n, bw, hw, n01, n10, 100 * bw / n, 100 * hw / n, 100 * diff, 100 * ci95)


def summarize(args):
    rows = []
    traces = []
    for p in sorted(Path(args.dir).rglob("*.json")):
        data = json.loads(p.read_text(encoding="utf-8"))
        if p.name.startswith("trace"):
            traces.extend(data)
        else:
            rows.extend(data)

    normal = [r for r in rows if r.get("group", "normal") == "normal"]
    decoy_solo = [r for r in rows if r.get("group") == "decoy"]
    decoy_merge = [r for r in rows if r.get("group") == "decoy-merge"]

    print(f"## Paired 8-Map Balance Comparison (`{args.label}` vs `origin/next`)\n")
    for diff in ("Medium", "Hard"):
        sub = [r for r in normal if r["difficulty"] == diff]
        if not sub:
            continue
        print(f"### {diff}\n")
        print("| Map | Pairs | Base won | Head won | +Head / -Head | Paired diff (±95% CI) | Base tank | Head tank |")
        print("|---|---:|---:|---:|---:|---:|---:|---:|")
        for m in MAP_ORDER:
            mr = [r for r in sub if r["map"] == m]
            if not mr:
                continue
            n, bw, hw, n01, n10, bp, hp, dp, ci = paired_stats(mr)
            bt = 100.0 * sum(r["base_tank"] for r in mr) / n
            ht = 100.0 * sum(r["head_tank"] for r in mr) / n
            print(f"| {m} | {n} | {bw}/{n} ({bp:.1f}%) | {hw}/{n} ({hp:.1f}%) | +{n01} / -{n10} | {dp:+.2f} ± {ci:.2f} pp | {bt:.1f}% | {ht:.1f}% |")
        n, bw, hw, n01, n10, bp, hp, dp, ci = paired_stats(sub)
        bt = 100.0 * sum(r["base_tank"] for r in sub) / n
        ht = 100.0 * sum(r["head_tank"] for r in sub) / n
        print(f"| **All 8 maps** | **{n}** | **{bw}/{n} ({bp:.1f}%)** | **{hw}/{n} ({hp:.1f}%)** | **+{n01} / -{n10}** | **{dp:+.2f} ± {ci:.2f} pp** | **{bt:.1f}%** | **{ht:.1f}%** |\n")
        for rob in ("expert", "goal"):
            rr = [r for r in sub if r["robot"] == rob]
            if not rr:
                continue
            n, bw, hw, n01, n10, bp, hp, dp, ci = paired_stats(rr)
            print(f"- {diff} `{rob}`: base {bw}/{n} ({bp:.1f}%) vs head {hw}/{n} ({hp:.1f}%), paired {dp:+.2f} ± {ci:.2f} pp (+{n01}/-{n10})")
        print()

    if normal:
        print("### Regular-Run Slices (Medium + Hard combined)\n")
        for title, pred in [
            ("All normal pairs", lambda r: True),
            ("Loadout has Decoy", lambda r: r.get("has_decoy")),
            ("Loadout without Decoy", lambda r: not r.get("has_decoy")),
            ("Built Decoy", lambda r: r.get("built_decoy")),
            ("Built any merge", lambda r: r.get("has_merged")),
            ("Frying Pan", lambda r: r.get("has_pan")),
            ("Sunscreen Slick", lambda r: r.get("has_sunscreen")),
            ("Popcorn Cannon", lambda r: r.get("has_popcorn")),
            ("Seagull Swarm", lambda r: r.get("has_seagull")),
            ("Slip and Slide", lambda r: r.get("has_slip")),
        ]:
            sl = [r for r in normal if pred(r)]
            if not sl:
                continue
            n, bw, hw, n01, n10, bp, hp, dp, ci = paired_stats(sl)
            print(f"- **{title}** ({n} pairs): base {bw}/{n} ({bp:.1f}%) vs head {hw}/{n} ({hp:.1f}%), paired **{dp:+.2f} ± {ci:.2f} pp** (+{n01}/-{n10})")
        print()

    if decoy_solo or decoy_merge:
        print("### Dedicated Decoy & Decoy-Merge Paired Check (Medium `expert`, 8 maps)\n")
        for title, group_rows in [("Standalone Decoy loadout", decoy_solo), ("Decoy + Merge-focused (`pairs=true`)", decoy_merge)]:
            if not group_rows:
                continue
            n, bw, hw, n01, n10, bp, hp, dp, ci = paired_stats(group_rows)
            bt = 100.0 * sum(r["base_tank"] for r in group_rows) / n
            ht = 100.0 * sum(r["head_tank"] for r in group_rows) / n
            print(f"- **{title}** ({n} pairs): base {bw}/{n} ({bp:.1f}%) vs head {hw}/{n} ({hp:.1f}%), paired **{dp:+.2f} ± {ci:.2f} pp** (+{n01}/-{n10}), tank {bt:.1f}% → {ht:.1f}%")
        all_decoy = decoy_solo + decoy_merge
        merged_any = [r for r in all_decoy if r.get("decoy_merge")]
        if merged_any:
            n, bw, hw, n01, n10, bp, hp, dp, ci = paired_stats(merged_any)
            print(f"- **Any Decoy merge built** ({n} pairs): base {bw}/{n} ({bp:.1f}%) vs head {hw}/{n} ({hp:.1f}%), paired **{dp:+.2f} ± {ci:.2f} pp** (+{n01}/-{n10})")
            for dm in DECOY_MERGES:
                sub_m = [r for r in merged_any if r.get("decoy_merge") == dm]
                if sub_m:
                    n, bw, hw, n01, n10, bp, hp, dp, ci = paired_stats(sub_m)
                    print(f"  - `{dm}` ({n} pairs): base {bw}/{n} ({bp:.1f}%) vs head {hw}/{n} ({hp:.1f}%), paired {dp:+.2f} ± {ci:.2f} pp (+{n01}/-{n10})")
        print()

    errs = sum(r["base_err"] or r["head_err"] for r in rows)
    print(f"Broken/error rounds: {errs} / {len(rows)}\n")

    if traces:
        print("### Step-by-Step Comparison (seed 745000, Medium `expert`)\n")
        print("| Map | FPS | Base | Head | First diff step | Time (s) | Differing hashes | First diff wave |")
        print("|---|---:|---|---|---:|---:|---|---:|")
        for t in traces:
            fd = t["first_diff"]
            fw = t["first_wave_diff"]
            step_s = str(fd["step"]) if fd else "IDENTICAL"
            sec_s = f"{fd['seconds']:.3f}" if fd else "—"
            cols_s = ", ".join(fd["cols"]) if fd else "none"
            wave_s = str(fw["wave"]) if fw else "—"
            print(f"| {t['map']} | {t['fps']} | {t['base_result']} ({t['base_kills']}k, {t['base_tank']*100:.0f}% tank) | {t['head_result']} ({t['head_kills']}k, {t['head_tank']*100:.0f}% tank) | {step_s} | {sec_s} | {cols_s} | {wave_s} |")


def main():
    p = argparse.ArgumentParser()
    sub = p.add_subparsers(dest="cmd", required=True)
    r = sub.add_parser("run")
    r.add_argument("--base", required=True)
    r.add_argument("--head", required=True)
    r.add_argument("--maps", required=True)
    r.add_argument("--map", required=True)
    r.add_argument("--difficulty", required=True)
    r.add_argument("--robot", default="both")
    r.add_argument("--mode", default="normal", choices=["normal", "decoy", "decoy-merge", "decoy-both"])
    r.add_argument("--seed-start", type=int, default=745000)
    r.add_argument("--count", type=int, default=32)
    r.add_argument("--fps", type=int, default=0)
    r.add_argument("--workers", type=int, default=4)
    r.add_argument("--out", required=True)

    t = sub.add_parser("trace")
    t.add_argument("--base", required=True)
    t.add_argument("--head", required=True)
    t.add_argument("--maps", required=True)
    t.add_argument("--seed", type=int, default=745000)
    t.add_argument("--out", required=True)

    s = sub.add_parser("summarize")
    s.add_argument("--dir", required=True)
    s.add_argument("--label", default="head")

    args = p.parse_args()
    if args.cmd == "run":
        run_pair_batch(args)
    elif args.cmd == "trace":
        run_trace(args)
    else:
        summarize(args)


if __name__ == "__main__":
    main()
