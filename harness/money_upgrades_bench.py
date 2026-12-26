#!/usr/bin/env python3
"""One-command benchmark for in-round XP, loot focus, and garage spending plans across all 8 maps.

Runs harness/scenarios/money-and-upgrades.txt through the real C++ game harness
at 120 FPS by default over N seeds per map (Coast, Redwater, Dam, Ship, Corn,
Airport, Ski, Moon), comparing fixed spending plans:
  - Balanced    (mixed car + towers: 30 towers, 15 full, balanced driving)
  - AllTowers   (all into towers: 35 towers, 17 full, 0 chests, stars 1.3)
  - AllCar      (all into car: 0 towers, 100% chests & combat)
  - FewHigh     (few high-level towers: cap 8 towers, all 8 maxed)
  - WideLow     (wide & low: 35 towers fast, full towers 0)
  - SaveLate    (hoard XP <=3 low towers through wave 11, spend big wave 12+)
  - SaveBank    (Clamantha/Bank economy investment + Balanced pace)
  - SpendBlind  (same skill 0.85 driving, random tower/upgrade/card spending)
plus Coast garage-stage (0 / 1 / 2) and extreme dead-choice controls.

Usage:
  python3 harness/money_upgrades_bench.py --fps 120 -n 4
  python3 harness/money_upgrades_bench.py --show --fps 120 -n 4 --json out.json
"""
import argparse
import csv
import json
import math
import os
import statistics
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parent
DATA = REPO / "data"
SCENARIO = HERE / "scenarios" / "money-and-upgrades.txt"

sys.path.insert(0, str(HERE))
import harness as H
import scenario as SC

MAPS = ("Coast", "Redwater", "Dam", "Ship", "Corn", "Airport", "Ski", "Moon")
CORE_PLANS = ("Balanced", "AllTowers", "AllCar", "FewHigh", "WideLow", "SaveLate", "SaveBank", "SpendBlind")
CONTROL_VARIANTS = (
    "Coast_Garage0_Balanced",
    "Coast_Balanced",
    "Coast_Garage2_Balanced",
    "Coast_Garage0_AllCar",
    "Coast_AllCar",
    "Coast_Garage2_AllCar",
    "Coast_UltraTall4",
    "Coast_SaveTooLate18",
    "Coast_PureTowers_NoLoot",
)


def git_commit():
    try:
        return subprocess.check_output(["git", "rev-parse", "--short", "HEAD"], cwd=REPO, text=True).strip()
    except Exception:
        return "unknown"


def wilson_ci(wins, n, z=1.96):
    if n <= 0:
        return (0.0, 0.0)
    p = wins / n
    denom = 1.0 + z * z / n
    center = (p + z * z / (2.0 * n)) / denom
    half = z * math.sqrt((p * (1.0 - p) + z * z / (4.0 * n)) / n) / denom
    return (max(0.0, center - half), min(1.0, center + half))


def garage_costs_for_car(car="Buggy"):
    """Exact Garage Point costs of garage: 0, 1, 2 from data/garage_upgrades.csv & CarModels.cpp."""
    rows = list(csv.DictReader(open(DATA / "garage_upgrades.csv", encoding="utf-8-sig")))
    by_part = {}
    for r in rows:
        if r["Car"] == car:
            by_part.setdefault(r["Part"], {})[int(r["Level"])] = int(r["Cost"])
    stages = {
        0: {},
        1: {"Engine": 7, "Suspension": 6, "Tires": 6, "Armor": 7},
        2: {"Engine": 10, "Suspension": 10, "Tires": 10, "Armor": 10},
    }
    out = {}
    for st, lvls in stages.items():
        out[st] = sum(sum(by_part.get(part, {}).get(l, 0) for l in range(1, top + 1)) for part, top in lvls.items())
    return out


def tower_worth_table():
    """XP worth of every (tower, tierA, tierB) from data/towers.csv & data/tower_upgrades.csv."""
    up = {}
    for r in csv.DictReader(open(DATA / "tower_upgrades.csv", encoding="utf-8-sig")):
        up[(r["Tower"], r["Path"], int(r["Tier"]))] = float(r["XpCost"])
    worth = {}
    for r in csv.DictReader(open(DATA / "towers.csv", encoding="utf-8-sig")):
        name, build, pa, pb = r["Name"], float(r["BuildXp"]), r["PathA"], r["PathB"]
        for a in range(7):
            for b in range(7):
                worth[(name, a, b)] = build + sum(up.get((name, pa, i), 0.0) for i in range(1, a + 1)) + sum(up.get((name, pb, i), 0.0) for i in range(1, b + 1))
    return worth


def round_tower_worth(r, worth_tbl):
    total = 0.0
    for st in r.get("stands", []):
        kind = st.get("kind", "")
        a, b = int(st.get("a", 0)), int(st.get("b", 0))
        total += worth_tbl.get((kind, a, b), 0.0)
    return total


def summarize_rows(name, rows, worth_tbl):
    fine = [r for r in rows if r.get("result") not in ("crashed", "couldn't start", "took too long to work out")]
    broken = len(rows) - len(fine)
    n = len(fine)
    out = {"name": name, "rounds": n, "broken": broken}
    if not n:
        return out

    won = sum(1 for r in fine if r.get("result") == "won")
    lo, hi = wilson_ci(won, n)
    waves = [30 if r.get("result") == "won" else int(r.get("wave", 0)) for r in fine]
    tank = [float(r.get("tank", 0)) for r in fine]
    least_car = [float(r.get("least_car", 100)) for r in fine]
    car_lost = [float(r.get("car_lost", 0)) for r in fine]
    car_dmg = [float(r.get("car_damage", 0)) for r in fine]
    twr_dmg = [float(r.get("tower_damage", 0)) for r in fine]
    itm_dmg = [float(r.get("item_damage", 0)) for r in fine]
    car_shares = [c / max(c + t + i, 1.0) for c, t, i in zip(car_dmg, twr_dmg, itm_dmg)]
    xp_earned = [float(r.get("xp_earned", 0)) for r in fine]
    xp_left = [float(r.get("xp_left", 0)) for r in fine]
    unspent_pct = [100.0 * xl / max(xe, 1.0) for xl, xe in zip(xp_left, xp_earned)]
    twr_worth = [round_tower_worth(r, worth_tbl) for r in fine]
    repairs = [int(r.get("repairs", 0)) for r in fine]
    chests = [int(r.get("chests", 0)) for r in fine]
    secs = [float(r.get("seconds", 0)) for r in fine]
    took = [float(r.get("took", 0)) for r in fine]

    end_towers, end_full, end_half, end_low, end_evo, end_sup = [], [], [], [], [], []
    w10_towers, w10_full = [], []
    banks = []
    for r in fine:
        st = r.get("stood") or []
        last = st[-1] if st else [0, 0, 0, 0, 0, 0, 0]
        end_towers.append(last[1])
        end_full.append(last[2])
        end_half.append(last[3])
        end_low.append(last[4])
        end_evo.append(last[5])
        end_sup.append(last[6])
        w10 = next((x for x in st if x[0] == 10), None)
        if w10:
            w10_towers.append(w10[1])
            w10_full.append(w10[2])
        banks.append(sum(1 for s in r.get("stands", []) if s.get("kind") == "Bank"))

    tank_lost_by = {}
    tower_dmg_by = {}
    tower_kinds = set()
    for r in fine:
        for k, v in (r.get("tank_lost_by") or {}).items():
            tank_lost_by[k] = tank_lost_by.get(k, 0.0) + float(v) / n
        for k, v in (r.get("tower_damage_by") or {}).items():
            tower_dmg_by[k] = tower_dmg_by.get(k, 0.0) + float(v) / n
        for s in r.get("stands", []):
            if s.get("kind"):
                tower_kinds.add(s["kind"])
    tank_lost_by = dict(sorted(tank_lost_by.items(), key=lambda x: -x[1]))
    tower_dmg_by = dict(sorted(tower_dmg_by.items(), key=lambda x: -x[1]))

    notes = {}
    for r in rows:
        for nt in r.get("notes", []):
            key = nt.split(": ", 1)[-1]
            notes[key] = notes.get(key, 0) + 1

    avg = lambda xs: sum(xs) / len(xs)
    out.update({
        "won": won,
        "win_rate": round(won / n, 4),
        "win_ci": [round(lo, 4), round(hi, 4)],
        "tank_bursts": sum(1 for r in fine if r.get("result") == "tank burst"),
        "car_wrecks": sum(1 for r in fine if r.get("result") == "car wrecked"),
        "wave_mean": round(avg(waves), 2),
        "wave_median": round(statistics.median(waves), 1),
        "wave_min": min(waves),
        "wave_max": max(waves),
        "tank_left_mean": round(avg(tank), 1),
        "least_car_mean": round(avg(least_car), 1),
        "car_lost_mean": round(avg(car_lost), 1),
        "car_share_mean": round(avg(car_shares), 3),
        "car_dmg_mean": round(avg(car_dmg), 0),
        "tower_dmg_mean": round(avg(twr_dmg), 0),
        "xp_earned_mean": round(avg(xp_earned), 0),
        "xp_left_mean": round(avg(xp_left), 0),
        "xp_unspent_pct": round(avg(unspent_pct), 1),
        "tower_worth_mean": round(avg(twr_worth), 0),
        "towers_mean": round(avg(end_towers), 1),
        "full_mean": round(avg(end_full), 1),
        "half_mean": round(avg(end_half), 1),
        "low_mean": round(avg(end_low), 1),
        "evolved_mean": round(avg(end_evo), 1),
        "supers_mean": round(avg(end_sup), 1),
        "w10_towers_mean": round(avg(w10_towers), 1) if w10_towers else None,
        "w10_full_mean": round(avg(w10_full), 1) if w10_full else None,
        "banks_mean": round(avg(banks), 1),
        "repairs_mean": round(avg(repairs), 2),
        "chests_mean": round(avg(chests), 1),
        "seconds_mean": round(avg(secs), 1),
        "took_mean": round(avg(took), 1),
        "tank_lost_by": {k: round(v, 1) for k, v in list(tank_lost_by.items())[:5]},
        "tower_damage_by": {k: round(v, 0) for k, v in tower_dmg_by.items()},
        "tower_kinds_built": sorted(tower_kinds),
        "notes": notes,
        "per_seed": [
            {
                "map": r.get("map"),
                "seed": int(r.get("seed", 0)),
                "result": r.get("result"),
                "wave": 30 if r.get("result") == "won" else int(r.get("wave", 0)),
                "tank": round(float(r.get("tank", 0)), 1),
                "xp_earned": round(float(r.get("xp_earned", 0))),
                "xp_left": round(float(r.get("xp_left", 0))),
                "towers": (r.get("stood") or [[0, 0]])[-1][1],
                "full": (r.get("stood") or [[0, 0, 0]])[-1][2],
            }
            for r in fine
        ],
    })
    return out


def sort_key(r):
    return (r.get("win_rate", 0), r.get("wave_mean", 0), r.get("tank_left_mean", 0))


def print_plan_table(title, rows):
    print(f"\n### {title}")
    print(
        f"{'Rank':>4}  {'Plan':24s}  {'Win':>7}  {'Win% (95% CI)':>16}  {'Wave (min-max)':>15}  "
        f"{'Tank%':>5}  {'Twr(F/H)':>11}  {'Car%':>5}  {'XP Earn':>7}  {'Unsp%':>6}  {'Wreck/Burst':>11}"
    )
    for i, r in enumerate(rows, 1):
        if not r["rounds"]:
            print(f"{i:4d}  {r['name']:24s}  NO ROUNDS (broken={r['broken']})")
            continue
        win_s = f"{r['won']}/{r['rounds']}"
        ci_s = f"{r['win_rate']*100:4.0f}% ({r['win_ci'][0]*100:2.0f}-{r['win_ci'][1]*100:3.0f}%)"
        wstr = f"{r['wave_mean']:5.2f} ({r['wave_min']:2d}-{r['wave_max']:2d})"
        tstr = f"{r['towers_mean']:4.1f}({r['full_mean']:2.0f}/{r['half_mean']:2.0f})"
        wb = f"{r['car_wrecks']:2d}w / {r['tank_bursts']:2d}t"
        print(
            f"{i:4d}  {r['name']:24s}  {win_s:>7}  {ci_s:>16}  {wstr:>15}  "
            f"{r['tank_left_mean']:5.1f}  {tstr:>11}  {r['car_share_mean']*100:4.0f}%  "
            f"{r['xp_earned_mean']:7,.0f}  {r['xp_unspent_pct']:5.1f}%  {wb:>11}"
        )


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("-n", "--rounds", type=int, default=4, help="seeds per variant (default: 4)")
    p.add_argument("--seed", type=int, default=1, help="first seed (default: 1)")
    p.add_argument("--fps", type=float, default=120.0, help="frame rate (default: 120)")
    p.add_argument("-j", "--workers", type=int, default=os.cpu_count() or 2, help="parallel workers")
    p.add_argument("--show", action="store_true", help="only summarize existing cached runs")
    p.add_argument("--only", help="comma-separated prefixes or exact variant names to run/show")
    p.add_argument("--json", metavar="FILE", help="write full machine-readable summary JSON")
    o = p.parse_args()

    if not (H.BUILD / "play").exists():
        H.build(True)

    s = SC.read(SCENARIO)
    for job in s["jobs"]:
        job["fps"] = o.fps
    if o.only:
        wants = [x.strip() for x in o.only.split(",") if x.strip()]
        s["jobs"] = [j for j in s["jobs"] if any(j["name"] == w or j["name"].startswith(w) for w in wants)]
        if not s["jobs"]:
            sys.exit(f"No variants matched --only {o.only}")

    if not o.show:
        H.play(SCENARIO, s, o.rounds, o.seed, o.workers)

    got = H.load(SCENARIO, s, o.rounds, o.seed)
    worth_tbl = tower_worth_table()
    g_costs = garage_costs_for_car("Buggy")

    by_variant = {}
    raw_by_variant = {}
    for job, rows in got:
        raw_by_variant[job["name"]] = rows
        by_variant[job["name"]] = summarize_rows(job["name"], rows, worth_tbl)

    # Aggregate core plans across all maps present
    plan_summaries = []
    for plan in CORE_PLANS:
        pooled = []
        for m in MAPS:
            pooled.extend(raw_by_variant.get(f"{m}_{plan}", []))
        if pooled:
            plan_summaries.append(summarize_rows(plan, pooled, worth_tbl))
    plan_summaries.sort(key=sort_key, reverse=True)

    print(
        f"Money and upgrades — commit {git_commit()} | fps={o.fps:g} | seeds={o.seed}..{o.seed + o.rounds - 1} ({o.rounds}/map) | "
        f"Medium Buggy NanaNitro | garage costs: g0={g_costs[0]}, g1={g_costs[1]:,}, g2={g_costs[2]:,} pts"
    )

    if plan_summaries:
        print_plan_table("Overall Spending Plan Ranking (pooled across maps)", plan_summaries)

    # Map x Plan matrix
    present_maps = [m for m in MAPS if any(f"{m}_{pl}" in by_variant and by_variant[f"{m}_{pl}"]["rounds"] for pl in CORE_PLANS)]
    if present_maps:
        print("\n### Win Rate & Avg Wave by Map (win% / avg wave)")
        hdr = f"{'Plan':12s}  " + "  ".join(f"{m:>11s}" for m in present_maps)
        print(hdr)
        for pl in [r["name"] for r in plan_summaries]:
            cells = []
            for m in present_maps:
                v = by_variant.get(f"{m}_{pl}")
                if v and v["rounds"]:
                    cells.append(f"{v['win_rate']*100:3.0f}%/{v['wave_mean']:5.1f}w")
                else:
                    cells.append(f"{'-':>11s}")
            print(f"{pl:12s}  " + "  ".join(cells))

    # Map winner check
    if len(present_maps) > 1:
        print("\n### Top Plan(s) Per Map")
        for m in present_maps:
            cand = [by_variant[f"{m}_{pl}"] for pl in CORE_PLANS if f"{m}_{pl}" in by_variant and by_variant[f"{m}_{pl}"]["rounds"]]
            if not cand:
                continue
            cand.sort(key=sort_key, reverse=True)
            best = cand[0]
            tied = [c["name"].split("_", 1)[1] for c in cand if c["won"] == best["won"] and abs(c["wave_mean"] - best["wave_mean"]) < 0.5]
            print(f"  - {m:9s}: {', '.join(tied)} ({best['won']}/{best['rounds']} wins, avg wave {best['wave_mean']:.1f}, tank {best['tank_left_mean']:.1f}%)")

    # Controls (Garage Points & extreme choices)
    ctrl_rows = [by_variant[v] for v in CONTROL_VARIANTS if v in by_variant and by_variant[v]["rounds"]]
    if ctrl_rows:
        print_plan_table("Coast Controls: Garage Points (0 / 1 / 2) & Extreme Choices", ctrl_rows)

    # Tower provenance (which towers each plan rests on)
    if plan_summaries:
        print("\n### Towers Each Plan Rests On (mean tower damage by kind; no RampTower used)")
        for r in plan_summaries:
            kinds = ", ".join(r.get("tower_kinds_built") or []) or "none (0 towers)"
            dmg_s = ", ".join(f"{k}={v:,.0f}" for k, v in (r.get("tower_damage_by") or {}).items()) or "0"
            print(f"  - {r['name']:12s}: [{kinds}] -> {dmg_s}")

    # Dead choices & dominant plan flags
    if plan_summaries:
        best_overall = plan_summaries[0]
        print("\n### Summary Flags")
        print(f"  - Best overall: {best_overall['name']} ({best_overall['won']}/{best_overall['rounds']} = {best_overall['win_rate']*100:.1f}%, avg wave {best_overall['wave_mean']:.2f}, tank {best_overall['tank_left_mean']:.1f}%)")
        for r in plan_summaries:
            if r["rounds"] and r["won"] == 0:
                print(f"  - DEAD CHOICE (0 wins): {r['name']} — 0/{r['rounds']}, avg wave {r['wave_mean']:.2f} (max {r['wave_max']}), unspent XP {r['xp_unspent_pct']:.1f}%")
            elif r["rounds"] and r["win_rate"] <= 0.15 and best_overall["win_rate"] >= 0.45:
                print(f"  - NEAR-DEAD (<=15% wins): {r['name']} — {r['won']}/{r['rounds']} ({r['win_rate']*100:.1f}%), avg wave {r['wave_mean']:.2f}")

    # Any harness notes / map anomalies
    all_notes = {}
    for vn, r in by_variant.items():
        for k, cnt in (r.get("notes") or {}).items():
            all_notes.setdefault(k, []).append((vn, cnt))
    if all_notes:
        print("\n### Harness Notes / Anomalies")
        for k, items in all_notes.items():
            print(f"  - {k}: {len(items)} variants ({sum(c for _, c in items)} rounds), e.g. {items[:3]}")

    if o.json:
        payload = {
            "commit": git_commit(),
            "fps": o.fps,
            "rounds_per_map": o.rounds,
            "seed_start": o.seed,
            "scenario": str(SCENARIO.relative_to(REPO)),
            "garage_costs_buggy": g_costs,
            "overall_plans": plan_summaries,
            "variants": by_variant,
        }
        Path(o.json).write_text(json.dumps(payload, indent=2), encoding="utf-8")
        print(f"\nWrote JSON summary to {o.json}")


if __name__ == "__main__":
    main()
