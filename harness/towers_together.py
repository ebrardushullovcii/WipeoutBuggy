#!/usr/bin/env python3
"""Benchmark pairs, threes, and merged towers together against mixed crowds,
boss/KO stress tests, elemental reactions, and real Coast waves.

One command runs the whole suite at 120 FPS (default) and prints ranked tables:
  python3 harness/towers_together.py

Options:
  --suite pairs,merged,triples,reactions   Run a subset (default: all four)
  --fps 120                                Simulation frame rate (default: 120)
  --seed 1                                 Round seed (default: 1)
  -j 4                                     Parallel worker processes (default: CPU count)
  --json FILE                              Write structured JSON results to FILE
  --report                                 Summarize cached results without running new rounds
"""
import argparse
import concurrent.futures
import csv
import hashlib
import json
import os
import subprocess
import sys
import time
from collections import defaultdict
from itertools import combinations
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import harness
import scenario

REPO = scenario.REPO
BUILD = harness.BUILD
RUNS = harness.RUNS / "towers-together"

# Representative primary finished build per Ready tower for the complete 15x15 all-pairs matrix.
PRIMARY_BUILD = {
    "WaterCannon":    (6, 0),
    "Freezer":        (0, 6),
    "GiantFan":       (6, 0),
    "LightningTower": (6, 0),
    "Decoy":          (6, 0),
    "Whirlpool":      (6, 0),
    "RampTower":      (0, 6),
    "Lighthouse":     (0, 6),
    "LifeguardPost":  (6, 0),
    "MaxVolume":      (6, 0),
    "UrchinNursery":  (6, 0),
    "HermitCrab":     (6, 0),
    "ShirtCannon":    (6, 0),
    "Signpost":       (0, 6),
    "Bank":           (6, 0),
}

# Curated alternate-path synergy & anti-synergy pairs (towerA, tierA, towerB, tierB, tag).
ALT_PAIRS = [
    # Cheap 50 XP MaxVolume 0/0 vs 1,370 XP MaxVolume 0/6 (Audiobook) with top carries
    ("UrchinNursery", (6, 0), "MaxVolume", (0, 0), "max_budget"),
    ("WaterCannon",   (0, 6), "MaxVolume", (0, 0), "max_budget"),
    ("Freezer",       (0, 6), "MaxVolume", (0, 0), "max_budget"),
    ("Lighthouse",    (0, 6), "MaxVolume", (0, 0), "max_budget"),
    ("LightningTower",(0, 6), "MaxVolume", (0, 0), "max_budget"),
    ("Whirlpool",     (6, 0), "MaxVolume", (0, 0), "max_budget"),
    ("Decoy",         (0, 3), "MaxVolume", (0, 0), "max_budget"),
    ("UrchinNursery", (6, 0), "MaxVolume", (0, 6), "max_audiobook"),
    ("WaterCannon",   (0, 6), "MaxVolume", (0, 6), "max_audiobook"),
    ("LightningTower",(0, 6), "MaxVolume", (0, 6), "max_audiobook"),
    ("LightningTower",(0, 6), "MaxVolume", (6, 0), "max_overcharge"),
    ("WaterCannon",   (0, 6), "MaxVolume", (6, 0), "max_pressure"),
    # Lighthouse Lookout 0/6 (1.5x LitDamageTaken) vs Searchlight 6/0 (no LitTaken) + burn-slot overlap
    ("UrchinNursery", (6, 0), "Lighthouse", (6, 0), "lighthouse_path"),
    ("WaterCannon",   (0, 6), "Lighthouse", (0, 6), "lighthouse_path"),
    ("WaterCannon",   (0, 6), "Lighthouse", (6, 0), "lighthouse_path"),
    ("WaterCannon",   (0, 5), "Lighthouse", (0, 6), "burn_overlap"),
    ("WaterCannon",   (0, 5), "Lighthouse", (6, 0), "burn_overlap"),
    ("LightningTower",(0, 6), "Lighthouse", (0, 6), "lighthouse_path"),
    # Wet synergy: WaterCannon / Whirlpool wetting + LightningTower Storm (6/0) & Overcharge (0/6)
    ("WaterCannon",   (0, 6), "LightningTower", (6, 0), "wet_storm"),
    ("WaterCannon",   (6, 0), "LightningTower", (0, 6), "wet_overcharge"),
    ("Whirlpool",     (6, 0), "LightningTower", (0, 6), "wet_overcharge"),
    ("Whirlpool",     (0, 6), "LightningTower", (6, 0), "wet_storm"),
    # Decoy 0/3 (HitBack AoE poke loop) with CC, knockback, detour, convert, and amplifiers
    ("Decoy", (0, 3), "Freezer",       (6, 0), "decoy_cc"),
    ("Decoy", (0, 3), "Freezer",       (0, 6), "decoy_cc"),
    ("Decoy", (0, 3), "GiantFan",      (6, 0), "decoy_push"),
    ("Decoy", (0, 3), "WaterCannon",   (6, 0), "decoy_push"),
    ("Decoy", (0, 3), "Signpost",      (6, 0), "decoy_detour"),
    ("Decoy", (0, 3), "ShirtCannon",   (6, 0), "decoy_convert"),
    ("Decoy", (0, 3), "Lighthouse",    (0, 6), "decoy_amp"),
    ("Decoy", (0, 3), "MaxVolume",     (6, 0), "decoy_amp"),
    ("Decoy", (0, 3), "Whirlpool",     (6, 0), "decoy_aoe"),
    ("Decoy", (0, 3), "UrchinNursery", (6, 0), "decoy_aoe"),
    ("Decoy", (0, 3), "Decoy",         (0, 3), "decoy_dup"),
    # Signpost ScenicRoute 6/0 (detour) with kill-zone towers
    ("Signpost", (6, 0), "UrchinNursery", (6, 0), "signpost_detour"),
    ("Signpost", (6, 0), "Whirlpool",     (6, 0), "signpost_detour"),
    ("Signpost", (6, 0), "Lighthouse",    (0, 6), "signpost_detour"),
    ("Signpost", (6, 0), "WaterCannon",   (0, 6), "signpost_detour"),
    ("Signpost", (6, 0), "Bank",          (6, 0), "signpost_detour"),
    # LifeguardPost Rescue 0/6 (revive support) with fragile towers
    ("LifeguardPost", (0, 6), "UrchinNursery", (0, 6), "rescue_revive"),
    ("LifeguardPost", (0, 6), "LightningTower",(6, 0), "rescue_revive"),
    ("LifeguardPost", (0, 6), "Lighthouse",    (0, 6), "rescue_revive"),
    ("LifeguardPost", (0, 6), "Bank",          (6, 0), "rescue_revive"),
    # MaxVolume double stacking check (bAdd = false)
    ("MaxVolume", (6, 0), "MaxVolume", (0, 6), "max_stack"),
    # ShirtCannon StarSigning 0/6 & Bank LoanShark 0/6 checks
    ("ShirtCannon", (0, 6), "MaxVolume", (6, 0), "weak_pair"),
    ("Bank",        (0, 6), "MaxVolume", (6, 0), "weak_pair"),
    # Cross-path 6/2 & 2/6 standouts with MaxVolume
    ("Decoy",       (6, 2), "MaxVolume", (6, 0), "amp_top"),
    ("GiantFan",    (6, 2), "MaxVolume", (6, 0), "amp_top"),
    ("WaterCannon", (2, 6), "MaxVolume", (6, 0), "amp_top"),
]

# Curated 3-tower trios: (name, [(tower, (a,b)), ...], merge_pair_or_None, category)
TRIPLES_DUEL = [
    # Multiplier stacks: MaxVolume + Lighthouse + Carry
    ("Amp_Urchin_Max6_Light06",    [("UrchinNursery",(6,0)), ("Lighthouse",(0,6)), ("MaxVolume",(6,0))], None, "multiplier"),
    ("Amp_Urchin_Max0_Light06",    [("UrchinNursery",(6,0)), ("Lighthouse",(0,6)), ("MaxVolume",(0,0))], None, "multiplier"),
    ("Amp_Cannon06_Max6_Light06",  [("WaterCannon",(0,6)),   ("Lighthouse",(0,6)), ("MaxVolume",(6,0))], None, "multiplier"),
    ("Amp_Freezer06_Max6_Light06", [("Freezer",(0,6)),       ("Lighthouse",(0,6)), ("MaxVolume",(6,0))], None, "multiplier"),
    ("Amp_Whirl6_Max6_Light06",    [("Whirlpool",(6,0)),     ("Lighthouse",(0,6)), ("MaxVolume",(6,0))], None, "multiplier"),
    ("Amp_Lightn06_Max6_Light06",  [("LightningTower",(0,6)),("Lighthouse",(0,6)), ("MaxVolume",(6,0))], None, "multiplier"),
    ("Amp_Decoy62_Max6_Light06",   [("Decoy",(6,2)),         ("Lighthouse",(0,6)), ("MaxVolume",(6,0))], None, "multiplier"),
    ("Amp_Fan62_Max6_Light06",     [("GiantFan",(6,2)),      ("Lighthouse",(0,6)), ("MaxVolume",(6,0))], None, "multiplier"),
    # CC + Kill-zone trios
    ("CC_Decoy03_Whirl6_Max6",     [("Decoy",(0,3)),         ("Whirlpool",(6,0)),  ("MaxVolume",(6,0))], None, "cc_killzone"),
    ("CC_Decoy03_Urchin6_Light06", [("Decoy",(0,3)),         ("UrchinNursery",(6,0)),("Lighthouse",(0,6))], None, "cc_killzone"),
    ("CC_Sign6_Urchin6_Light06",   [("Signpost",(6,0)),      ("UrchinNursery",(6,0)),("Lighthouse",(0,6))], None, "cc_killzone"),
    ("CC_Fan6_Freez6_Cannon6",     [("GiantFan",(6,0)),      ("Freezer",(6,0)),    ("WaterCannon",(6,0))], None, "cc_killzone"),
    ("CC_Rescue06_Urchin6_Max6",   [("LifeguardPost",(0,6)), ("UrchinNursery",(6,0)),("MaxVolume",(6,0))], None, "cc_killzone"),
    # Wet + Storm / EelOfFortune helpers
    ("Wet_Cannon6_Storm6_Freez6",  [("WaterCannon",(6,0)),   ("LightningTower",(6,0)),("Freezer",(6,0))], None, "wet_synergy"),
    ("Wet_Whirl6_Storm6_Max6",     [("Whirlpool",(6,0)),     ("LightningTower",(6,0)),("MaxVolume",(6,0))], None, "wet_synergy"),
    ("Merge_Eel62_Plus_Whirl6",    [("WaterCannon",(6,2)),   ("LightningTower",(6,2)),("Whirlpool",(6,0))], (1,2), "merged_helper"),
    ("Merge_Eel26_NoHelper",       [("WaterCannon",(2,6)),   ("LightningTower",(2,6))], (1,2), "merged_helper"),
    ("Merge_Eel26_Plus_Cannon6",   [("WaterCannon",(2,6)),   ("LightningTower",(2,6)),("WaterCannon",(6,0))], (1,2), "merged_helper"),
    ("Merge_Flume62_Plus_Max6",    [("Whirlpool",(6,2)),     ("RampTower",(0,6)),  ("MaxVolume",(6,0))], (1,2), "merged_helper"),
    ("Merge_Slushie62_Plus_Max6",  [("WaterCannon",(6,2)),   ("Freezer",(6,2)),    ("MaxVolume",(6,0))], (1,2), "merged_helper"),
    ("Merge_GoFlow_Plus_Max6",     [("MaxVolume",(6,2)),     ("Whirlpool",(6,2)),  ("MaxVolume",(6,0))], (1,2), "merged_helper"),
    # Anti-synergy & stacking-waste trios
    ("Waste_2xMax6_Urchin6",       [("UrchinNursery",(6,0)), ("MaxVolume",(6,0)),  ("MaxVolume",(6,0))], None, "anti_synergy"),
    ("Waste_Max6_Max06_Urchin6",   [("UrchinNursery",(6,0)), ("MaxVolume",(6,0)),  ("MaxVolume",(0,6))], None, "anti_synergy"),
    ("Waste_2xLight06_Urchin6",    [("UrchinNursery",(6,0)), ("Lighthouse",(0,6)), ("Lighthouse",(0,6))], None, "anti_synergy"),
    ("Anti_Decoy03_Freez6_Fan6",   [("Decoy",(0,3)),         ("Freezer",(6,0)),    ("GiantFan",(6,0))], None, "anti_synergy"),
    ("Anti_Decoy03_Sign6_Shirt6",  [("Decoy",(0,3)),         ("Signpost",(6,0)),   ("ShirtCannon",(6,0))], None, "anti_synergy"),
    ("Anti_3xDecoy03",             [("Decoy",(0,3)),         ("Decoy",(0,3)),      ("Decoy",(0,3))], None, "anti_synergy"),
    ("Anti_Shirt6_Guard6_Bank6",   [("ShirtCannon",(6,0)),   ("LifeguardPost",(6,0)),("Bank",(6,0))], None, "anti_synergy"),
]

# Real-Wave (Coast 1-30) budget-matched 3-tower unmerged teams vs ~6,400 XP merged pairs (on sq 12, 14, 13)
TRIPLES_REAL = [
    ("Real3_Decoy62_Light06_Max0",    [("Decoy",(6,2)),         ("Lighthouse",(0,6)),    ("MaxVolume",(0,0))], None),
    ("Real3_Decoy62_Light06_Max6",    [("Decoy",(6,2)),         ("Lighthouse",(0,6)),    ("MaxVolume",(6,0))], None),
    ("Real3_Fan62_Light06_Max6",      [("GiantFan",(6,2)),      ("Lighthouse",(0,6)),    ("MaxVolume",(6,0))], None),
    ("Real3_Cannon26_Freez62_Max0",   [("WaterCannon",(2,6)),   ("Freezer",(6,2)),       ("MaxVolume",(0,0))], None),
    ("Real3_Cannon62_Freez62_Urch6",  [("WaterCannon",(6,2)),   ("Freezer",(6,2)),       ("UrchinNursery",(6,0))], None),
    ("Real3_Cannon62_Fan62_Max0",     [("WaterCannon",(6,2)),   ("GiantFan",(6,2)),      ("MaxVolume",(0,0))], None),
    ("Real3_Whirl62_Light06_Max6",    [("Whirlpool",(6,2)),     ("Lighthouse",(0,6)),    ("MaxVolume",(6,0))], None),
    ("Real3_Urch6_Light06_Max6",      [("UrchinNursery",(6,0)), ("Lighthouse",(0,6)),    ("MaxVolume",(6,0))], None),
    ("Real3_Urch6_Max6_Max6",         [("UrchinNursery",(6,0)), ("MaxVolume",(6,0)),     ("MaxVolume",(6,0))], None),
    ("Real3_Decoy03_Freez6_Fan6",     [("Decoy",(0,3)),         ("Freezer",(6,0)),       ("GiantFan",(6,0))], None),
    ("Real3_Cannon6_Storm6_Freez6",   [("WaterCannon",(6,0)),   ("LightningTower",(6,0)),("Freezer",(6,0))], None),
    ("Real3_Eel62_Plus_Whirl6",       [("WaterCannon",(6,2)),   ("LightningTower",(6,2)),("Whirlpool",(6,0))], (1,2)),
    ("Real3_Light06_Guard62_Max0",    [("Lighthouse",(0,6)),    ("LifeguardPost",(6,2)), ("MaxVolume",(0,0))], None),
    ("Real3_Decoy03_Whirl6_Max0",     [("Decoy",(0,3)),         ("Whirlpool",(6,0)),     ("MaxVolume",(0,0))], None),
]

# Elemental-state representative towers for testing all 15 reactions in data/reactions.csv
STATE_TOWER = {
    "Wet":    ("WaterCannon", (6, 0)),
    "Cold":   ("Freezer", (0, 6)),
    "Hot":    ("Lighthouse", (0, 6)),
    "Zappy":  ("LightningTower", (6, 0)),
    "Floaty": ("GiantFan", (6, 0)),
    "Bonked": ("Decoy", (6, 0)),
}
MISSING_LEAVES_TOWERS = [
    ("UrchinNursery", (6, 0)),
    ("HermitCrab",    (6, 0)),
    ("ShirtCannon",   (6, 0)),
    ("Signpost",      (0, 6)),
    ("Bank",          (6, 0)),
]


def git_commit():
    try:
        return subprocess.check_output(["git", "rev-parse", "--short", "HEAD"], cwd=REPO, text=True).strip()
    except Exception:
        return "unknown"


def load_tables():
    with open(REPO / "data/towers.csv", encoding="utf-8-sig") as f:
        towers_raw = [r for r in csv.DictReader(f) if r.get("Ready") == "True"]
    with open(REPO / "data/tower_upgrades.csv", encoding="utf-8-sig") as f:
        ups_raw = list(csv.DictReader(f))
    with open(REPO / "data/merged_towers.csv", encoding="utf-8-sig") as f:
        merged_raw = [r for r in csv.DictReader(f) if r.get("Ready") == "True"]
    with open(REPO / "data/rules.csv", encoding="utf-8-sig") as f:
        rules = {r["Name"]: r["Value"] for r in csv.DictReader(f)}
    with open(REPO / "data/difficulties.csv", encoding="utf-8-sig") as f:
        diffs = {r["Name"]: r for r in csv.DictReader(f)}
    with open(REPO / "data/reactions.csv", encoding="utf-8-sig") as f:
        reactions = [r for r in csv.DictReader(f) if r.get("Ready") == "True"]

    up_cost = {(r["Tower"], r["Path"], int(r["Tier"])): int(float(r["XpCost"])) for r in ups_raw}
    towers = {}
    for r in towers_raw:
        name = r["Name"]
        towers[name] = {
            "name": name,
            "display": r["DisplayName"],
            "build_xp": int(float(r["BuildXp"])),
            "path_a": r["PathA"],
            "path_b": r["PathB"],
        }

    def price(kind, a, b):
        t = towers[kind]
        return (
            t["build_xp"]
            + sum(up_cost.get((kind, t["path_a"], i), 0) for i in range(1, a + 1))
            + sum(up_cost.get((kind, t["path_b"], i), 0) for i in range(1, b + 1))
        )

    merge_xp = int(float(rules.get("MergeXp", 3500)))
    return towers, price, merged_raw, merge_xp, diffs, reactions


def data_fingerprint():
    h = hashlib.sha256()
    for f in sorted((REPO / "data").glob("*.csv")):
        h.update(f.name.encode())
        h.update(f.read_bytes())
    play_bin = BUILD / "play"
    if play_bin.exists():
        h.update(play_bin.read_bytes())
    return h.hexdigest()[:12]


def build_mixed_duel_job(name, tower_specs, merge_pair, fps, difficulty, diffs, reactions_on=False):
    """45 s mixed tough crowd duel on Coast linked Group 3 squares (11, 9, 10) beside Road 1."""
    d = diffs[difficulty]
    eh = float(d["EnemyHealth"])
    bh = float(d["BossHealth"])
    lines = [
        f"name: {name}",
        "map: Coast",
        f"difficulty: {difficulty}",
        f"fps: {fps}",
        "waves: 6-6",
        "player: idle",
        "xp: 0",
        "drop: PersonalWave",
        "place: 32 96 0",
        "seconds: 45",
        "rounds: 1",
        "seed: 1",
        "set: rules.NonstopFirstSeconds = 0.5",
        "wave 6: 1 Surfer in groups of 1 on road 1 from 99 over 1",
    ]
    if reactions_on:
        lines.append("f1: Reactions in normal waves too = 1")
    for i in range(4):
        t = round(0.5 + i * 9.0, 2)
        lines.append(f"in wave 6 after {t}: enemies 10 SurferNoodles on road 1 at 212 health {eh}")
        lines.append(f"in wave 6 after {round(t + 1.0, 2)}: enemies 3 SurferKitchen on road 1 at 212 health {eh}")
        lines.append(f"in wave 6 after {round(t + 2.0, 2)}: enemies 8 RubberSurfer on road 1 at 212 health {eh}")
        lines.append(f"in wave 6 after {round(t + 3.0, 2)}: enemies 8 KiteSurfer on road 1 at 212 health {eh}")
        lines.append(f"in wave 6 after {round(t + 4.0, 2)}: enemies 2 TowerBreaker on road 1 at 212 health {eh}")
    lines.append(f"in wave 6 after 5.0: enemies 1 SurfVan on road 1 at 212 health {bh}")
    lines.append(f"in wave 6 after 22.0: enemies 1 SurfVan on road 1 at 212 health {bh}")
    for kind, (a, b), sq in tower_specs:
        lines.append(f"tower: {kind} {a}/{b} on square {sq}")
    if merge_pair:
        lines.append(f"merge: {merge_pair[0]} and {merge_pair[1]}")
    return scenario.parse("\n".join(lines), name)["jobs"][0]


def build_boss_ko_job(name, tower_specs, merge_pair, fps, difficulty, diffs):
    """45 s high-HP & KO stress duel (BoardGiant + TowerBreaker + 2x SurferKitchen) to expose ShareHealth KOs and merged damage."""
    d = diffs[difficulty]
    eh2 = round(float(d["EnemyHealth"]) * 2.0, 3)
    bh = float(d["BossHealth"])
    lines = [
        f"name: {name}",
        "map: Coast",
        f"difficulty: {difficulty}",
        f"fps: {fps}",
        "waves: 6-6",
        "player: idle",
        "xp: 0",
        "drop: PersonalWave",
        "place: 32 96 0",
        "seconds: 45",
        "rounds: 1",
        "seed: 1",
        "set: rules.NonstopFirstSeconds = 0.5",
        "wave 6: 1 Surfer in groups of 1 on road 1 from 99 over 1",
    ]
    for i in range(3):
        t = round(0.5 + i * 12.0, 2)
        lines.append(f"in wave 6 after {t}: enemies 4 SurferKitchen on road 1 at 212 health {eh2}")
        lines.append(f"in wave 6 after {round(t + 1.5, 2)}: enemies 2 TowerBreaker on road 1 at 212 health {eh2}")
        lines.append(f"in wave 6 after {round(t + 3.0, 2)}: enemies 1 BoardGiant on road 1 at 212 health {bh}")
    for kind, (a, b), sq in tower_specs:
        lines.append(f"tower: {kind} {a}/{b} on square {sq}")
    if merge_pair:
        lines.append(f"merge: {merge_pair[0]} and {merge_pair[1]}")
    return scenario.parse("\n".join(lines), name)["jobs"][0]


def build_real_waves_job(name, tower_specs, merge_pair, fps, difficulty, wave_spec="all", seconds=None):
    """Unmodified Coast waves on linked Group 4 squares (12, 14, 13)."""
    lines = [
        f"name: {name}",
        "map: Coast",
        f"difficulty: {difficulty}",
        f"fps: {fps}",
        f"waves: {wave_spec}",
        "player: idle",
        "xp: 0",
        "drop: PersonalWave",
        "place: 32 96 0",
        "rounds: 1",
        "seed: 1",
    ]
    if seconds is not None:
        lines.append(f"seconds: {seconds}")
        lines.append("set: rules.NonstopFirstSeconds = 0.5")
    for kind, (a, b), sq in tower_specs:
        lines.append(f"tower: {kind} {a}/{b} on square {sq}")
    if merge_pair:
        lines.append(f"merge: {merge_pair[0]} and {merge_pair[1]}")
    return scenario.parse("\n".join(lines), name)["jobs"][0]


def cache_path(cache_dir, fp, key, job, seed):
    h = hashlib.sha256((fp + "\n" + json.dumps(job, sort_keys=True) + f"\n{seed}").encode()).hexdigest()[:14]
    safe = "".join(c if c.isalnum() or c in "_-" else "_" for c in key)[:64]
    return cache_dir / f"{safe}-{h}.json"


def run_single(task):
    key, meta, job, seed, out_file, maps_dir = task
    if out_file.exists():
        return key, meta, json.loads(out_file.read_text(encoding="utf-8")), True
    work = out_file.parent / ("tmp_" + out_file.stem)
    work.mkdir(parents=True, exist_ok=True)
    jf = work / "job.json"
    jf.write_text(json.dumps({**job, "seeds": [seed], "workers": 1}), encoding="utf-8")
    p = subprocess.run(
        [str(BUILD / "play"), "job", str(REPO), str(maps_dir), str(jf), str(work)],
        capture_output=True,
        text=True,
    )
    res_file = work / f"{seed}.json"
    if not res_file.exists():
        res = {"result": "crashed", "notes": [f"play exited {p.returncode}: {p.stderr[-200:]}"], "seed": seed}
    else:
        res = json.loads(res_file.read_text(encoding="utf-8"))
    out_file.write_text(json.dumps(res), encoding="utf-8")
    for f in work.iterdir():
        try:
            f.unlink()
        except OSError:
            pass
    try:
        work.rmdir()
    except OSError:
        pass
    return key, meta, res, False


def extract_metrics(meta, res, price_xp):
    sec = float(res.get("seconds") or 0.0)
    pre = 20.0 if meta.get("real_all") else 0.5
    active_sec = max(sec - pre, 0.1)
    tdmg = float(res.get("tower_damage") or 0.0)
    cdmg = float(res.get("car_damage") or 0.0)
    kills = int(res.get("kills") or 0)
    wave = int(res.get("wave") or 0)
    result = res.get("result", "")
    waves_cleared = wave if result == "won" else max(wave - 1, 0)
    dps = tdmg / active_sec if sec > pre else 0.0
    leaks = sum(sum((w.get("reached_tank") or {}).values()) for w in (res.get("waves") or []))
    return {
        **meta,
        "price_xp": price_xp,
        "result": result,
        "wave": wave,
        "waves_cleared": waves_cleared,
        "seconds": round(sec, 2),
        "active_seconds": round(active_sec, 2),
        "tower_damage": round(tdmg, 2),
        "car_damage": round(cdmg, 2),
        "dps": round(dps, 2),
        "kills": kills,
        "leaks": int(leaks),
        "knocked_out": int(res.get("knocked_out") or 0),
        "tank_left": round(float(res.get("tank") or 0.0), 1),
        "by_source": res.get("damage_by_source") or {},
        "dmg_per_xp": round(tdmg / max(price_xp, 1), 3),
        "dps_per_100xp": round(dps / max(price_xp, 1) * 100.0, 2),
        "notes": res.get("notes") or [],
    }


def print_summary(rows, meta_info):
    print(f"\nTowers Together — commit {meta_info['commit']} | {meta_info['fps']} FPS | {meta_info['map']} {meta_info['difficulty']} | seed {meta_info['seed']}")
    print("=" * 108)

    solos = {}
    for r in rows:
        if r["suite"] == "pairs" and r["kind"] == "solo":
            solos[(r["t1"], r["tier1"], r["sq1"])] = r

    pairs = [r for r in rows if r["suite"] == "pairs" and r["kind"] in ("pair", "alt_pair")]
    if pairs:
        scored = []
        for r in pairs:
            sa = solos.get((r["t1"], r["tier1"], 11))
            sb = solos.get((r["t2"], r["tier2"], 9))
            if not sa or not sb:
                continue
            sum_dmg = sa["tower_damage"] + sb["tower_damage"]
            max_dmg = max(sa["tower_damage"], sb["tower_damage"])
            ratio = (r["tower_damage"] / sum_dmg) if sum_dmg > 1.0 else 0.0
            vs_best = (r["tower_damage"] / max_dmg) if max_dmg > 1.0 else 0.0
            scored.append((r, sa, sb, sum_dmg, ratio, vs_best))

        print("\n## Pairs — Top 20 Synergies (Pair / (Solo_A + Solo_B), MixedDuel 45 s)")
        print(f"{'Tower A':18s} {'Tower B':18s} {'SoloA':>8s} {'SoloB':>8s} {'Sum':>8s} {'Pair':>8s} {'Ratio':>6s} {'Kills':>5s} {'KO':>2s} {'DPS/100':>7s}")
        for r, sa, sb, ssum, ratio, _ in sorted(scored, key=lambda x: -x[4])[:20]:
            la = f"{r['t1']} {r['tier1']}"
            lb = f"{r['t2']} {r['tier2']}"
            print(f"{la:18s} {lb:18s} {sa['tower_damage']:8.1f} {sb['tower_damage']:8.1f} {ssum:8.1f} {r['tower_damage']:8.1f} {ratio:5.2f}x {r['kills']:5d} {r['knocked_out']:2d} {r['dps_per_100xp']:7.2f}")

        print("\n## Pairs — Worst 20 Anti-Synergies / Interference (Pair / (Solo_A + Solo_B), Sum > 500)")
        print(f"{'Tower A':18s} {'Tower B':18s} {'SoloA':>8s} {'SoloB':>8s} {'Sum':>8s} {'Pair':>8s} {'Ratio':>6s} {'vsBest':>6s} {'Kills':>5s} {'KO':>2s}")
        anti = [x for x in scored if x[3] > 500.0]
        for r, sa, sb, ssum, ratio, vbest in sorted(anti, key=lambda x: x[4])[:20]:
            la = f"{r['t1']} {r['tier1']}"
            lb = f"{r['t2']} {r['tier2']}"
            print(f"{la:18s} {lb:18s} {sa['tower_damage']:8.1f} {sb['tower_damage']:8.1f} {ssum:8.1f} {r['tower_damage']:8.1f} {ratio:5.2f}x {vbest:5.2f}x {r['kills']:5d} {r['knocked_out']:2d}")

    merged_rows = [r for r in rows if r["suite"] == "merged"]
    if merged_rows:
        for mode_name, title in [
            ("duel_A", "Merged vs Unmerged — MixedDuel 45 s (Path A 6/2 + 6/2)"),
            ("duel_B", "Merged vs Unmerged — MixedDuel 45 s (Path B 2/6 + 2/6)"),
            ("boss_ko", "Merged vs Unmerged — Boss & KO Stress Duel 45 s (6/2 + 6/2)"),
            ("real", "Merged vs Unmerged — Real Waves 1-30 (Coast Medium, 6/2 + 6/2)"),
            ("w23", "Merged vs Unmerged — Wave 23 Late Armor 60 s (6/2 + 6/2)"),
        ]:
            sub = [r for r in merged_rows if r["mode"] == mode_name]
            if not sub:
                continue
            by_m = defaultdict(dict)
            for r in sub:
                by_m[r["merge_name"]][r["merged"]] = r
            print(f"\n## {title}")
            print(f"{'Merged Tower':18s} {'UnmDmg':>9s} {'MrgDmg':>9s} {'Delta':>7s} {'UnmK':>5s} {'MrgK':>5s} {'UnmKO':>5s} {'MrgKO':>5s} {'UnmW':>4s} {'MrgW':>4s} {'Unm/XP':>6s} {'Mrg/XP':>6s}")
            items = []
            for mname, d in by_m.items():
                u, m = d.get(False), d.get(True)
                if not u or not m:
                    continue
                delta = ((m["tower_damage"] - u["tower_damage"]) / u["tower_damage"] * 100.0) if u["tower_damage"] > 0 else 0.0
                items.append((mname, u, m, delta))
            for mname, u, m, delta in sorted(items, key=lambda x: x[3]):
                print(f"{mname:18s} {u['tower_damage']:9.1f} {m['tower_damage']:9.1f} {delta:+6.1f}% {u['kills']:5d} {m['kills']:5d} {u['knocked_out']:5d} {m['knocked_out']:5d} {u['wave']:4d} {m['wave']:4d} {u['dmg_per_xp']:6.2f} {m['dmg_per_xp']:6.2f}")

    triples = [r for r in rows if r["suite"] == "triples"]
    if triples:
        td = [r for r in triples if r["mode"] == "duel"]
        if td:
            print("\n## Triples — MixedDuel 45 s (Ranked by Damage)")
            print(f"{'Trio':30s} {'Cat':13s} {'XP':>5s} {'Damage':>9s} {'DPS':>7s} {'Kills':>5s} {'KO':>2s} {'DPS/100':>7s}")
            for r in sorted(td, key=lambda x: -x["tower_damage"]):
                print(f"{r['label']:30s} {r['category']:13s} {r['price_xp']:5d} {r['tower_damage']:9.1f} {r['dps']:7.1f} {r['kills']:5d} {r['knocked_out']:2d} {r['dps_per_100xp']:7.2f}")
        tr = [r for r in triples if r["mode"] == "real"]
        if tr:
            print("\n## Triples — Real Waves 1-30 (Coast Medium, Ranked by Wave then Damage)")
            print(f"{'Trio':30s} {'XP':>5s} {'Wave':>4s} {'Kills':>5s} {'Damage':>9s} {'DPS':>7s} {'Dmg/XP':>7s} {'KO':>2s} {'End'}")
            for r in sorted(tr, key=lambda x: (-x["waves_cleared"], -x["tower_damage"])):
                print(f"{r['label']:30s} {r['price_xp']:5d} {r['wave']:4d} {r['kills']:5d} {r['tower_damage']:9.1f} {r['dps']:7.1f} {r['dmg_per_xp']:7.2f} {r['knocked_out']:2d} {r['result']}")

    react = [r for r in rows if r["suite"] == "reactions"]
    if react:
        by_r = defaultdict(dict)
        for r in react:
            by_r[r["label"]][r["reactions_on"]] = r
        print("\n## Elemental Reactions — MixedDuel 45 s (Reactions OFF vs ON)")
        print(f"{'Reaction / Pair':30s} {'OffDmg':>9s} {'OnDmg':>9s} {'Delta':>7s} {'OffK':>5s} {'OnK':>5s}")
        items = []
        for lbl, d in by_r.items():
            off, on = d.get(False), d.get(True)
            if not off or not on:
                continue
            delta = ((on["tower_damage"] - off["tower_damage"]) / off["tower_damage"] * 100.0) if off["tower_damage"] > 0 else 0.0
            items.append((lbl, off, on, delta))
        for lbl, off, on, delta in sorted(items, key=lambda x: -x[3]):
            print(f"{lbl:30s} {off['tower_damage']:9.1f} {on['tower_damage']:9.1f} {delta:+6.1f}% {off['kills']:5d} {on['kills']:5d}")


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--suite", default="pairs,merged,triples,reactions", help="Comma-separated: pairs,merged,triples,reactions")
    p.add_argument("--fps", type=int, default=120, help="Frame rate (default: 120)")
    p.add_argument("--difficulty", default="Medium", choices=("Easy", "Medium", "Hard"))
    p.add_argument("--seed", type=int, default=1)
    p.add_argument("-j", "--workers", type=int, default=os.cpu_count() or 4)
    p.add_argument("--json", type=Path, default=RUNS / "results.json")
    p.add_argument("--report", action="store_true", help="Only print summary from existing --json file")
    o = p.parse_args()

    if o.report:
        if not o.json.exists():
            sys.exit(f"No results file at {o.json}")
        data = json.loads(o.json.read_text(encoding="utf-8"))
        print_summary(data["rows"], data["meta"])
        return

    if not (BUILD / "play").exists():
        harness.build(quiet=False)
    maps_dir = harness.maps()

    towers, price_fn, merged_raw, merge_xp, diffs, reactions = load_tables()
    tower_names = list(towers.keys())

    suites = {s.strip() for s in o.suite.split(",") if s.strip()}
    if "all" in suites:
        suites = {"pairs", "merged", "triples", "reactions"}

    fp = data_fingerprint()
    cache_dir = RUNS / "cache"
    cache_dir.mkdir(parents=True, exist_ok=True)
    for stale in cache_dir.glob("tmp_*"):
        if stale.is_dir():
            for f in stale.iterdir():
                try:
                    f.unlink()
                except OSError:
                    pass
            try:
                stale.rmdir()
            except OSError:
                pass

    tasks = []
    seen_keys = set()

    def add_task(key, meta, job, xp):
        if key in seen_keys:
            return
        seen_keys.add(key)
        tasks.append((key, {**meta, "_xp": xp}, job, o.seed, cache_path(cache_dir, fp, key, job, o.seed), maps_dir))

    if "pairs" in suites:
        needed_solos = set()
        for t in tower_names:
            b = PRIMARY_BUILD[t]
            needed_solos.add((t, b, 11))
            needed_solos.add((t, b, 9))
        for t1, b1, t2, b2, _ in ALT_PAIRS:
            needed_solos.add((t1, b1, 11))
            needed_solos.add((t2, b2, 9))

        for t, (a, b), sq in sorted(needed_solos):
            key = f"solo__{t}_{a}_{b}__sq{sq}"
            job = build_mixed_duel_job(key, [(t, (a, b), sq)], None, o.fps, o.difficulty, diffs)
            meta = {"suite": "pairs", "kind": "solo", "t1": t, "tier1": f"{a}/{b}", "sq1": sq}
            add_task(key, meta, job, price_fn(t, a, b))

        # All 105 unordered distinct pairs + 15 same-tower pairs
        for i, t1 in enumerate(tower_names):
            for t2 in tower_names[i:]:
                b1, b2 = PRIMARY_BUILD[t1], PRIMARY_BUILD[t2]
                key = f"pair__{t1}_{b1[0]}_{b1[1]}__{t2}_{b2[0]}_{b2[1]}"
                job = build_mixed_duel_job(key, [(t1, b1, 11), (t2, b2, 9)], None, o.fps, o.difficulty, diffs)
                meta = {"suite": "pairs", "kind": "pair", "t1": t1, "tier1": f"{b1[0]}/{b1[1]}", "t2": t2, "tier2": f"{b2[0]}/{b2[1]}", "tag": "same" if t1 == t2 else "primary"}
                add_task(key, meta, job, price_fn(t1, *b1) + price_fn(t2, *b2))

        for t1, b1, t2, b2, tag in ALT_PAIRS:
            key = f"pair__{t1}_{b1[0]}_{b1[1]}__{t2}_{b2[0]}_{b2[1]}"
            job = build_mixed_duel_job(key, [(t1, b1, 11), (t2, b2, 9)], None, o.fps, o.difficulty, diffs)
            meta = {"suite": "pairs", "kind": "alt_pair", "t1": t1, "tier1": f"{b1[0]}/{b1[1]}", "t2": t2, "tier2": f"{b2[0]}/{b2[1]}", "tag": tag}
            add_task(key, meta, job, price_fn(t1, *b1) + price_fn(t2, *b2))

    if "merged" in suites:
        for row in merged_raw:
            mname = row["Name"]
            t1, t2 = row["Tower1"], row["Tower2"]
            # Path A (6/2 + 6/2) and Path B (2/6 + 2/6) on MixedDuel (sq 11 & 9)
            for mode, tier in [("duel_A", (6, 2)), ("duel_B", (2, 6))]:
                for is_m in (False, True):
                    key = f"mrg_{mode}__{mname}__{'M' if is_m else 'U'}"
                    job = build_mixed_duel_job(key, [(t1, tier, 11), (t2, tier, 9)], (1, 2) if is_m else None, o.fps, o.difficulty, diffs)
                    xp = price_fn(t1, *tier) + price_fn(t2, *tier) + (merge_xp if is_m else 0)
                    meta = {"suite": "merged", "mode": mode, "merge_name": mname, "t1": t1, "t2": t2, "tier": f"{tier[0]}/{tier[1]}", "merged": is_m}
                    add_task(key, meta, job, xp)

            # Boss & KO Stress Duel (6/2 + 6/2 on sq 11 & 9)
            for is_m in (False, True):
                key = f"mrg_bossko__{mname}__{'M' if is_m else 'U'}"
                job = build_boss_ko_job(key, [(t1, (6, 2), 11), (t2, (6, 2), 9)], (1, 2) if is_m else None, o.fps, o.difficulty, diffs)
                xp = price_fn(t1, 6, 2) + price_fn(t2, 6, 2) + (merge_xp if is_m else 0)
                meta = {"suite": "merged", "mode": "boss_ko", "merge_name": mname, "t1": t1, "t2": t2, "tier": "6/2", "merged": is_m}
                add_task(key, meta, job, xp)

            # Real Waves 1-30 (6/2 + 6/2 on linked sq 12 & 14)
            for is_m in (False, True):
                key = f"mrg_real__{mname}__{'M' if is_m else 'U'}"
                job = build_real_waves_job(key, [(t1, (6, 2), 12), (t2, (6, 2), 14)], (1, 2) if is_m else None, o.fps, o.difficulty, wave_spec="all")
                xp = price_fn(t1, 6, 2) + price_fn(t2, 6, 2) + (merge_xp if is_m else 0)
                meta = {"suite": "merged", "mode": "real", "real_all": True, "merge_name": mname, "t1": t1, "t2": t2, "tier": "6/2", "merged": is_m}
                add_task(key, meta, job, xp)

            # Wave 23 Late Armor (60 s, 6/2 + 6/2 on linked sq 12 & 14)
            for is_m in (False, True):
                key = f"mrg_w23__{mname}__{'M' if is_m else 'U'}"
                job = build_real_waves_job(key, [(t1, (6, 2), 12), (t2, (6, 2), 14)], (1, 2) if is_m else None, o.fps, o.difficulty, wave_spec="23-23", seconds=60)
                xp = price_fn(t1, 6, 2) + price_fn(t2, 6, 2) + (merge_xp if is_m else 0)
                meta = {"suite": "merged", "mode": "w23", "merge_name": mname, "t1": t1, "t2": t2, "tier": "6/2", "merged": is_m}
                add_task(key, meta, job, xp)

    if "triples" in suites:
        duel_sqs = (11, 9, 10)
        for label, specs, mpair, cat in TRIPLES_DUEL:
            placed = [(t, tier, duel_sqs[i]) for i, (t, tier) in enumerate(specs)]
            key = f"trio_duel__{label}"
            job = build_mixed_duel_job(key, placed, mpair, o.fps, o.difficulty, diffs)
            xp = sum(price_fn(t, *tier) for t, tier in specs) + (merge_xp if mpair else 0)
            meta = {"suite": "triples", "mode": "duel", "label": label, "category": cat, "towers": [f"{t} {a}/{b}" for t, (a, b) in specs], "merged": bool(mpair)}
            add_task(key, meta, job, xp)

        real_sqs = (12, 14, 13)
        for label, specs, mpair in TRIPLES_REAL:
            placed = [(t, tier, real_sqs[i]) for i, (t, tier) in enumerate(specs)]
            key = f"trio_real__{label}"
            job = build_real_waves_job(key, placed, mpair, o.fps, o.difficulty, wave_spec="all")
            xp = sum(price_fn(t, *tier) for t, tier in specs) + (merge_xp if mpair else 0)
            meta = {"suite": "triples", "mode": "real", "real_all": True, "label": label, "towers": [f"{t} {a}/{b}" for t, (a, b) in specs], "merged": bool(mpair)}
            add_task(key, meta, job, xp)

    if "reactions" in suites:
        for r in reactions:
            rname, s1, s2 = r["Name"], r["State1"], r["State2"]
            t1, b1 = STATE_TOWER[s1]
            t2, b2 = STATE_TOWER[s2]
            lbl = f"{rname} ({s1}+{s2})"
            for on in (False, True):
                key = f"react__{rname}__{'ON' if on else 'OFF'}"
                job = build_mixed_duel_job(key, [(t1, b1, 11), (t2, b2, 9)], None, o.fps, o.difficulty, diffs, reactions_on=on)
                xp = price_fn(t1, *b1) + price_fn(t2, *b2)
                meta = {"suite": "reactions", "label": lbl, "reaction": rname, "s1": s1, "s2": s2, "t1": t1, "t2": t2, "reactions_on": on}
                add_task(key, meta, job, xp)
        # Verify the 5 combat towers missing from data/leaves.csv get 0% reaction benefit with WaterCannon
        for t, b in MISSING_LEAVES_TOWERS:
            lbl = f"Missing_{t}+WaterCannon"
            for on in (False, True):
                key = f"react_miss__{t}__{'ON' if on else 'OFF'}"
                job = build_mixed_duel_job(key, [("WaterCannon", (6, 0), 11), (t, b, 9)], None, o.fps, o.difficulty, diffs, reactions_on=on)
                xp = price_fn("WaterCannon", 6, 0) + price_fn(t, *b)
                meta = {"suite": "reactions", "label": lbl, "reaction": "None", "t1": "WaterCannon", "t2": t, "reactions_on": on}
                add_task(key, meta, job, xp)

    total = len(tasks)
    cached = sum(1 for x in tasks if x[4].exists())
    print(f"Running {total} jobs ({cached} cached, {total - cached} to play) at {o.fps} FPS with {o.workers} workers...", file=sys.stderr)

    t0 = time.time()
    rows = []
    done = 0
    played = 0
    with concurrent.futures.ThreadPoolExecutor(max_workers=o.workers) as ex:
        for key, meta, res, was_cached in ex.map(run_single, tasks):
            done += 1
            if not was_cached:
                played += 1
            xp = meta.pop("_xp")
            rows.append(extract_metrics(meta, res, xp))
            if done % 25 == 0 or done == total:
                elapsed = max(time.time() - t0, 0.1)
                rate = played / elapsed * 60.0 if played else 0.0
                print(f"  [{done}/{total}] played={played} elapsed={elapsed:.1f}s ({rate:.0f}/min)", file=sys.stderr, flush=True)

    meta_info = {
        "commit": git_commit(),
        "fps": o.fps,
        "map": "Coast",
        "difficulty": o.difficulty,
        "seed": o.seed,
        "suites": sorted(suites),
        "merge_xp": merge_xp,
        "data_fingerprint": fp,
        "total_runs": len(rows),
        "command": "python3 harness/towers_together.py" + (f" --fps {o.fps}" if o.fps != 120 else ""),
    }
    o.json.parent.mkdir(parents=True, exist_ok=True)
    o.json.write_text(json.dumps({"meta": meta_info, "rows": rows}, indent=1), encoding="utf-8")
    print(f"Wrote {len(rows)} results to {o.json} in {time.time() - t0:.1f}s", file=sys.stderr)
    print_summary(rows, meta_info)


if __name__ == "__main__":
    main()
