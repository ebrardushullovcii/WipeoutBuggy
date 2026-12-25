#!/usr/bin/env python3
"""One-command benchmark for every weapon, evolution, super weapon, effect, and thrown item.

Runs harness/scenarios/every-weapon-and-item.txt through the real C++ game harness
from the exact same start (Coast, Medium, Buggy, NanaNitro, garage 1, 0 towers,
loot off, 120 FPS by default) over N seeds, then prints full rankings, costs,
upgrades/evolution/super deltas, 'wins alone', and 'never pick' candidates.

Usage:
  python3 harness/weapon_item_bench.py --fps 120 -n 8
  python3 harness/weapon_item_bench.py --show --fps 120 -n 8 --json out.json
"""
import argparse
import csv
import json
import math
import statistics
import subprocess
import sys
from pathlib import Path

from worker_limits import default_workers

HERE = Path(__file__).resolve().parent
REPO = HERE.parent
DATA = REPO / "data"
SCENARIO = HERE / "scenarios" / "every-weapon-and-item.txt"

sys.path.insert(0, str(HERE))
import harness as H
import scenario as SC


def read_csv(name):
    with open(DATA / f"{name}.csv", encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def expected_levels_per_pick():
    rows = read_csv("loot")
    return sum(float(r["BaseChance"]) * float(r["LevelsGiven"]) for r in rows)


def load_metadata():
    weapons = [r for r in read_csv("weapons") if r["Kind"] == "Weapon"]
    supers = read_csv("super_weapons")
    evos = {r["Name"]: r for r in read_csv("weapon_evolutions")}
    effects = read_csv("effects")
    items = read_csv("items")
    rules = {r["Name"]: float(r["Value"]) for r in read_csv("rules")}

    key_of = {}
    super_of = {}
    for s in supers:
        for col in ("Weapon1", "Weapon2"):
            w = s[col]
            key_of.setdefault(w, s["EffectNeeded"])
            super_of.setdefault(w, []).append(s["Name"])
    return {
        "weapons": weapons,
        "supers": supers,
        "evos": evos,
        "effects": effects,
        "items": items,
        "rules": rules,
        "key_of": key_of,
        "super_of": super_of,
        "lvl_per_pick": expected_levels_per_pick(),
    }


def cost_info(variant_name, meta):
    """Returns (slots_str, levels_int, est_picks_float, extra_note) directly from data/*.csv."""
    lpp = meta["lvl_per_pick"]
    wmax = int(meta["rules"].get("WeaponMaxLevel", 5))
    emax = int(meta["rules"].get("EffectMaxLevel", 3))
    mwait = int(meta["rules"].get("MergeWaitSeconds", 30))

    if variant_name == "None_RamOnly":
        return ("0", 0, 0.0, "Baseline car only")
    if variant_name == "T_MaxVolume_Control":
        return ("0 (+4 pylons)", 0, 0.0, "4x MaxVolume 0/0 (0 tower dmg)")
    if variant_name.startswith("W_") or variant_name.startswith("T_LightningLink_"):
        if variant_name.endswith("_L1"):
            return ("1W", 1, 1.0, "1 weapon slot, 1 pick")
        if variant_name.endswith("_L5"):
            return ("1W", wmax, round(wmax / lpp, 1), f"1W, {wmax} lvls (~{wmax/lpp:.1f} picks)")
        if variant_name.endswith("_Evo"):
            picks = round(wmax / lpp + 1.0, 1)
            return ("1W+1E", wmax + 1, picks, f"1W+1E, {wmax}+1 lvls (~{picks:.1f} picks)")
    if variant_name.startswith("S_") or variant_name == "T_StormGrid":
        picks = round(2 * wmax / lpp + 1.0 + 1.0, 1)
        return ("1W(2->1)+1E", 2 * wmax + 1, picks, f"2xL{wmax}+1E+merge (~{picks:.1f} picks, +{mwait}s wait)")
    if variant_name.startswith("E_"):
        if variant_name.endswith("_L1"):
            return ("1E (+start)", 1, 1.0, "1 effect slot, 1 pick")
        if variant_name.endswith("_L3"):
            picks = round(emax / lpp, 1)
            return ("1E (+start)", emax, picks, f"1E, {emax} lvls (~{picks:.1f} picks)")
    if variant_name.startswith("I_"):
        if "Both" in variant_name:
            return ("2I (free)", 0, 0.0, "Both thrown slots, 0 XP, 1/wave each")
        return ("1I (free)", 0, 0.0, "1 thrown slot, 0 XP, 1/wave")
    return ("?", 0, 0.0, "")


def git_commit():
    try:
        return subprocess.check_output(["git", "rev-parse", "--short", "HEAD"], cwd=REPO, text=True).strip()
    except Exception:
        return "unknown"


def summarize_variant(job, rows, meta):
    name = job["name"]
    fine = [r for r in rows if r.get("result") not in ("crashed", "couldn't start", "took too long to work out")]
    broken = len(rows) - len(fine)
    n = len(fine)
    slots, levels, est_picks, cost_note = cost_info(name, meta)
    out = {
        "name": name,
        "rounds": n,
        "broken": broken,
        "slots": slots,
        "levels": levels,
        "est_picks": est_picks,
        "cost_note": cost_note,
    }
    if not n:
        return out

    won = sum(1 for r in fine if r.get("result") == "won")
    # Wave reached: 30 if won (all 30 cleared); otherwise the wave where tank/car fell.
    waves_reached = [30 if r.get("result") == "won" else int(r.get("wave", 0)) for r in fine]
    waves_cleared = [30 if r.get("result") == "won" else max(int(r.get("wave", 1)) - 1, 0) for r in fine]
    secs = [float(r.get("seconds", 0)) for r in fine]
    kills = [int(r.get("kills", 0)) for r in fine]
    car_dmg = [float(r.get("car_damage", 0)) for r in fine]
    item_dmg = [float(r.get("item_damage", 0)) for r in fine]
    tower_dmg = [float(r.get("tower_damage", 0)) for r in fine]
    car_lost = [float(r.get("car_lost", 0)) for r in fine]
    least_car = [float(r.get("least_car", 100)) for r in fine]
    tank_left = [float(r.get("tank", 0)) for r in fine]
    xp_earned = [float(r.get("xp_earned", 0)) for r in fine]
    repairs = [int(r.get("repairs", 0)) for r in fine]
    chests = [int(r.get("chests", 0)) for r in fine]
    thrown = [int(r.get("items_thrown", 0)) for r in fine]
    item_hits = [int(r.get("item_hits", 0)) for r in fine]
    ram_dmg = [float((r.get("damage_by") or {}).get("Ram", 0)) for r in fine]
    own_dmg = [max(c - rm, 0.0) for c, rm in zip(car_dmg, ram_dmg)]
    car_wrecks = sum(1 for r in fine if r.get("result") == "car wrecked")
    tank_bursts = sum(1 for r in fine if r.get("result") == "tank burst")
    notes = {}
    for r in rows:
        for nt in r.get("notes", []):
            key = nt.split(": ", 1)[-1]
            notes[key] = notes.get(key, 0) + 1

    # Aggregate damage_by
    dmg_by = {}
    for r in fine:
        for k, v in (r.get("damage_by") or {}).items():
            dmg_by[k] = dmg_by.get(k, 0.0) + float(v) / n
    dmg_by = dict(sorted(dmg_by.items(), key=lambda x: -x[1]))

    def avg(xs):
        return sum(xs) / len(xs)

    def ci95(xs):
        if len(xs) < 2:
            return 0.0
        return 1.96 * statistics.stdev(xs) / math.sqrt(len(xs))

    out.update({
        "won": won,
        "win_rate": won / n,
        "car_wrecks": car_wrecks,
        "tank_bursts": tank_bursts,
        "wave_mean": round(avg(waves_reached), 2),
        "wave_ci": round(ci95(waves_reached), 2),
        "wave_median": round(statistics.median(waves_reached), 1),
        "wave_min": min(waves_reached),
        "wave_max": max(waves_reached),
        "cleared_mean": round(avg(waves_cleared), 2),
        "seconds_mean": round(avg(secs), 1),
        "kills_mean": round(avg(kills), 1),
        "car_dmg_mean": round(avg(car_dmg), 1),
        "own_dmg_mean": round(avg(own_dmg), 1),
        "ram_dmg_mean": round(avg(ram_dmg), 1),
        "item_dmg_mean": round(avg(item_dmg), 1),
        "tower_dmg_mean": round(avg(tower_dmg), 1),
        "car_lost_mean": round(avg(car_lost), 1),
        "least_car_mean": round(avg(least_car), 1),
        "tank_left_mean": round(avg(tank_left), 1),
        "xp_mean": round(avg(xp_earned), 1),
        "repairs_mean": round(avg(repairs), 2),
        "chests_mean": round(avg(chests), 2),
        "items_thrown_mean": round(avg(thrown), 2),
        "item_hits_mean": round(avg(item_hits), 1),
        "damage_by": {k: round(v, 1) for k, v in dmg_by.items()},
        "notes": notes,
        "per_seed_wave": {int(r["seed"]): (30 if r.get("result") == "won" else int(r.get("wave", 0))) for r in fine},
        "per_seed_result": {int(r["seed"]): r.get("result") for r in fine},
    })
    return out


def sort_key(r):
    return (r.get("win_rate", 0), r.get("wave_mean", 0), r.get("kills_mean", 0), r.get("own_dmg_mean", 0) + r.get("item_dmg_mean", 0))


def print_table(title, rows, base_wave=None):
    print(f"\n### {title}")
    print(f"{'Rank':>4}  {'Variant':28s}  {'Win':>6}  {'Wave (min-max)':>15}  {'dWave':>6}  {'Min':>5}  {'Kills':>6}  {'OwnDmg':>9}  {'ItemDmg':>8}  {'CarLost':>7}  {'Cost':>11}")
    for i, r in enumerate(rows, 1):
        if not r["rounds"]:
            print(f"{i:4d}  {r['name']:28s}  NO ROUNDS (broken={r['broken']})")
            continue
        dw = f"{r['wave_mean'] - base_wave:+6.2f}" if base_wave is not None else "     -"
        wstr = f"{r['wave_mean']:5.2f} ({r['wave_min']:2d}-{r['wave_max']:2d})"
        win_s = f"{r['won']}/{r['rounds']}"
        print(f"{i:4d}  {r['name']:28s}  {win_s:>6}  {wstr:>15}  {dw}  {r['seconds_mean']/60:5.1f}  {r['kills_mean']:6.0f}  {r['own_dmg_mean']:9,.0f}  {r['item_dmg_mean']:8,.0f}  {r['car_lost_mean']:7.0f}  {r['slots']:>11}")


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("-n", "--rounds", type=int, default=8, help="seeds per variant (default: 8)")
    p.add_argument("--seed", type=int, default=1, help="first seed (default: 1)")
    p.add_argument("--fps", type=float, default=120.0, help="frame rate (default: 120)")
    p.add_argument("-j", "--workers", type=int, default=default_workers(), help="parallel workers")
    p.add_argument("--show", action="store_true", help="only summarize existing cached runs")
    p.add_argument("--only", help="comma-separated prefixes or exact variant names to run/show")
    p.add_argument("--json", metavar="FILE", help="write full machine-readable summary JSON")
    o = p.parse_args()

    meta = load_metadata()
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
    summary = [summarize_variant(job, rows, meta) for job, rows in got]
    by_name = {r["name"]: r for r in summary}

    base = by_name.get("None_RamOnly")
    base_wave = base["wave_mean"] if base and base.get("rounds") else None
    pw1 = by_name.get("W_PersonalWave_L1")
    pw1_wave = pw1["wave_mean"] if pw1 and pw1.get("rounds") else None
    sp1 = by_name.get("W_SharkPack_L1")
    sp1_wave = sp1["wave_mean"] if sp1 and sp1.get("rounds") else None
    tctrl = by_name.get("T_MaxVolume_Control")
    tctrl_wave = tctrl["wave_mean"] if tctrl and tctrl.get("rounds") else None

    print(f"Every weapon and item — commit {git_commit()} | fps={o.fps:g} | seeds={o.seed}..{o.seed + o.rounds - 1} ({o.rounds} seeds) | Coast Medium Buggy NanaNitro garage=1 loot=off")

    groups = [
        ("Baseline", [r for r in summary if r["name"] == "None_RamOnly"], None),
        ("Base Weapons — Level 1 (Alone)", sorted([r for r in summary if r["name"].startswith("W_") and r["name"].endswith("_L1")], key=sort_key, reverse=True), base_wave),
        ("Base Weapons — Level 5 (Upgraded)", sorted([r for r in summary if r["name"].startswith("W_") and r["name"].endswith("_L5")], key=sort_key, reverse=True), base_wave),
        ("Base Weapons — Mini-Evolution (L5 + Key Effect L1)", sorted([r for r in summary if r["name"].startswith("W_") and r["name"].endswith("_Evo")], key=sort_key, reverse=True), base_wave),
        ("Super Weapons (Merged + Key Effect L1)", sorted([r for r in summary if r["name"].startswith("S_")], key=sort_key, reverse=True), base_wave),
        ("Passive Effects — Level 1 (on PersonalWave L1)", sorted([r for r in summary if r["name"].startswith("E_") and r["name"].endswith("_L1") and "_Shark_" not in r["name"]], key=sort_key, reverse=True), pw1_wave),
        ("Passive Effects — Level 3 (on PersonalWave L1)", sorted([r for r in summary if r["name"].startswith("E_") and r["name"].endswith("_L3") and "_Shark_" not in r["name"]], key=sort_key, reverse=True), pw1_wave),
        ("Duration-Weapon Effect Control (LongerLasting on SharkPack L1)", [r for r in summary if "_Shark_" in r["name"]], sp1_wave),
        ("Thrown Road Items (Free, 1/wave)", sorted([r for r in summary if r["name"].startswith("I_")], key=sort_key, reverse=True), base_wave),
        ("Tower-Anchor Controls (4x MaxVolume 0/0 = 0 tower dmg)", [r for r in summary if r["name"].startswith("T_")], tctrl_wave),
    ]
    for title, rows, bw in groups:
        if rows:
            print_table(title, rows, bw)

    winners = [r for r in summary if r.get("rounds") and r.get("won", 0) > 0]
    print("\n### Wins alone (won >= 1 seed)")
    if winners:
        for r in sorted(winners, key=sort_key, reverse=True):
            print(f"  - {r['name']}: won {r['won']}/{r['rounds']} ({r['win_rate']*100:.0f}%), avg wave {r['wave_mean']:.2f}, tank left {r['tank_left_mean']:.1f}%, cost {r['slots']}")
    else:
        print("  - None (0 solo wins across all tested variants).")

    # Check regressions: L5 <= L1, Evo < L5, Super < max(W1_Evo, W2_Evo)
    print("\n### Regressions & 'Never pick' flags")
    for w in meta["weapons"]:
        n = w["Name"]
        r1, r5, re_ = by_name.get(f"W_{n}_L1"), by_name.get(f"W_{n}_L5"), by_name.get(f"W_{n}_Evo")
        if r1 and r1.get("rounds") and base_wave is not None and r1["wave_mean"] <= base_wave + 0.25:
            print(f"  - Weak/dead L1: {n} L1 wave {r1['wave_mean']:.2f} vs baseline {base_wave:.2f} (own dmg {r1['own_dmg_mean']:.0f})")
        if r5 and r5.get("rounds") and base_wave is not None and r5["wave_mean"] <= base_wave + 0.5:
            print(f"  - Weak/dead L5: {n} L5 wave {r5['wave_mean']:.2f} vs baseline {base_wave:.2f} (own dmg {r5['own_dmg_mean']:.0f})")
        if r5 and re_ and r5.get("rounds") and re_.get("rounds") and re_["wave_mean"] < r5["wave_mean"] - 0.5:
            print(f"  - Evo regression: {n} L5 {r5['wave_mean']:.2f} -> Evo {re_['wave_mean']:.2f} ({re_['wave_mean']-r5['wave_mean']:+.2f} waves)")
    for s in meta["supers"]:
        sn, w1, w2 = s["Name"], s["Weapon1"], s["Weapon2"]
        rs = by_name.get(f"S_{sn}")
        e1, e2 = by_name.get(f"W_{w1}_Evo"), by_name.get(f"W_{w2}_Evo")
        if rs and rs.get("rounds") and e1 and e2 and e1.get("rounds") and e2.get("rounds"):
            best_p = max(e1["wave_mean"], e2["wave_mean"])
            if rs["wave_mean"] < best_p - 0.5:
                print(f"  - Super regression: {sn} ({rs['wave_mean']:.2f}) < best evolved parent ({w1}={e1['wave_mean']:.2f}, {w2}={e2['wave_mean']:.2f})")

    if o.json:
        payload = {
            "commit": git_commit(),
            "fps": o.fps,
            "rounds": o.rounds,
            "seed_start": o.seed,
            "scenario": str(SCENARIO.relative_to(REPO)),
            "variants": summary,
        }
        Path(o.json).write_text(json.dumps(payload, indent=2), encoding="utf-8")
        print(f"\nWrote JSON summary to {o.json}")


if __name__ == "__main__":
    main()
