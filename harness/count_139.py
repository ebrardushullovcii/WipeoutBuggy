#!/usr/bin/env python3
"""Count 13.9 (current next) across all 8 maps, Medium and Hard.

Plays 200 fresh seeds per robot for:
  - expert (Medium, Hard)
  - goal builder (Medium, Hard)
  - average (Medium)

Uses what a player owns on each map (docs/numbers-13.md: cheapest Buggy garage
upgrades for 0..8,600 points and towers open at 0..14 stars) at 120 FPS
(steps=1), keeping full mixes.short() output per round in exact.jsonl.
"""
import argparse, collections, concurrent.futures, csv, json, math, os, random, shutil, subprocess, sys, threading, time
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parent
sys.path.insert(0, str(HERE))

import harness, mixes, mixes_report, run_guard, scenario

MAPS = ("Coast", "Redwater", "Dam", "Ship", "Corn", "Airport", "Ski", "Moon")
MAP_OWNED = {
    "Coast":    {"points": 0,    "stars": 0,  "spots": 4},
    "Redwater": {"points": 1400, "stars": 2,  "spots": 4},
    "Dam":      {"points": 2600, "stars": 4,  "spots": 5},
    "Ship":     {"points": 3800, "stars": 6,  "spots": 6},
    "Corn":     {"points": 5000, "stars": 8,  "spots": 6},
    "Airport":  {"points": 6200, "stars": 10, "spots": 7},
    "Ski":      {"points": 7400, "stars": 12, "spots": 7},
    "Moon":     {"points": 8600, "stars": 14, "spots": 8},
}
# Medium goals from docs/numbers-13.md & docs/balance.md (descending Coast -> Moon, Ski ~53%).
# Hard goal: ~15-25% overall (rare wins, docs/numbers-13.md / docs/balance-goals.md).
GOALS = {
    ("Coast", "Medium"):    "~67%",
    ("Redwater", "Medium"): "~64%",
    ("Dam", "Medium"):      "~55-60%",
    ("Ship", "Medium"):     "~53-60%",
    ("Corn", "Medium"):     "~60%",
    ("Airport", "Medium"):  "~60-64%",
    ("Ski", "Medium"):      "~53%",
    ("Moon", "Medium"):     "~45-55%",
}
SUITES = (
    ("expert", "Medium"),
    ("goal_builder", "Medium"),
    ("average", "Medium"),
    ("expert", "Hard"),
    ("goal_builder", "Hard"),
)
SEED_BASE = 950000
BASE_TOWERS = ("WaterCannon", "Freezer", "GiantFan", "LightningTower")


def cheapest_levels(budget, data_dir=REPO / "data"):
    """Spend up to `budget` garage points on the cheapest Buggy upgrades."""
    offers = []
    with (data_dir / "garage_upgrades.csv").open(encoding="utf-8-sig") as f:
        for r in csv.DictReader(f):
            if r["Car"] == "Buggy":
                offers.append((int(r["Cost"]), r["Part"], int(r["Level"])))
    levels = {"Engine": 0, "Suspension": 0, "Tires": 0, "Armor": 0}
    left = budget
    while True:
        cand = [o for o in offers if levels[o[1]] + 1 == o[2] and o[0] <= left]
        if not cand:
            break
        cost, part, lvl = min(cand, key=lambda x: (x[0], x[1]))
        levels[part] = lvl
        left -= cost
    return levels


def open_towers(stars, data_dir=REPO / "data"):
    """Tower kinds unlocked at `stars` stars (always starting with the 4 base towers)."""
    got = list(BASE_TOWERS)
    with (data_dir / "unlocks.csv").open(encoding="utf-8-sig") as f:
        for r in csv.DictReader(f):
            if r["Kind"] == "Tower" and int(r["Amount"]) <= stars and r["Unlocks"] not in got:
                got.append(r["Unlocks"])
    return got


def task_spec(suite, m, diff, seed, th, levels_by_map, open_by_map):
    pool = open_by_map[m]
    levels = levels_by_map[m]
    if suite in ("expert", "goal_builder"):
        # Paired 1:1 on the exact same seed & tower draw (docs/numbers-13.md & docs/balance.md).
        if len(pool) <= 4:
            kinds = list(pool)
        else:
            want_extra = min(3, MAP_OWNED[m]["spots"] - 2)
            others = [k for k in pool if k not in ("WaterCannon", "Freezer")]
            d = random.Random(f"139-towers {m} {seed}")
            kinds = ["WaterCannon", "Freezer"] + d.sample(others, min(want_extra, len(others)))
        base_key = "expert" if suite == "expert" else "goal builder"
        style, extra = scenario.PLAYERS[base_key]
        player = {**scenario.MANY[style], **extra}
        each = {
            "style": style,
            "player": player,
            "state": {
                "difficulty": diff, "driver": "NanaNitro", "acting": "NanaNitro",
                "car": "Buggy", "wave": 0, "mode": "Normal",
                "picked": kinds, "kinds": kinds, "levels": levels,
            },
        }
        mix_info = {"kinds": kinds, "paths": {}, "split": "mixed", "wants": []}
    else:
        # average on Medium: mixes.py average mix drawn from the map's open towers.
        d = random.Random(f"139-average {m} {seed}")
        kinds = d.sample(pool, min(4, len(pool)))
        mx = {
            "skill": 0.6,
            "towers": d.choice([20, 25, 30]),
            "full": 15,
            "per_wave": d.choice([1.5, 2]),
            "place": "robot",
            "next": "even",
            "order": d.choice(["half", "good"]),
            "cards": "robot",
            "split": d.choice(["more car", "both", "both", "more towers"]),
            "wants": [],
            "hold_at": "",
            "hold_near": "",
            "kinds": kinds,
            "at_most": {"Bank": 2, "MaxVolume": 2},
            "paths": {k: d.choice("ab") for k in kinds},
        }
        each = mixes.orders(mx, seed)
        each["state"]["levels"] = levels
        mix_info = mx
    return {
        "group": suite,
        "n": seed - SEED_BASE,
        "map": m,
        "difficulty": diff,
        "waves": th.waves[m],
        "seed": seed,
        "levels": levels,
        "mix": mix_info,
        "each": each,
    }


def task_key(r):
    return f"{r['group']} {r['map']} {r['difficulty']} {r['seed']}"


def load_rows(path):
    out = {}
    if not path.exists():
        return out
    with path.open(encoding="utf-8") as f:
        for line in f:
            if line.endswith("\n") and line.strip():
                r = json.loads(line)
                out[task_key(r)] = r
    return out


def build_tasks(seeds_per_suite, th, levels_by_map, open_by_map, wave_size=25):
    """Interleave in waves of `wave_size` seeds across all 8 maps and 5 suites."""
    tasks = []
    for start in range(0, seeds_per_suite, wave_size):
        end = min(start + wave_size, seeds_per_suite)
        for suite, diff in SUITES:
            for m in MAPS:
                for i in range(start, end):
                    tasks.append(task_spec(suite, m, diff, SEED_BASE + i, th, levels_by_map, open_by_map))
    return tasks


def ci95(wins, n):
    if n <= 0:
        return 0.0, 0.0
    p = wins / n
    return 100.0 * p, 100.0 * 1.96 * math.sqrt(max(p * (1.0 - p), 0.25 / (n + 1)) / n)


def fmt_pct(wins, n):
    if n <= 0:
        return "-"
    p, m = ci95(wins, n)
    return f"{p:.1f} ± {m:.1f}% ({wins}/{n})"


def git_head():
    return subprocess.check_output(["git", "-C", str(REPO), "rev-parse", "--short", "HEAD"], text=True).strip()


def write_report(rows_dict, report_md, summary_json, total_target, commit):
    rows = [r for r in rows_dict.values() if not r.get("broken")]
    broken = [r for r in rows_dict.values() if r.get("broken")]
    done_n = len(rows)
    status = "FINAL" if done_n >= total_target else f"PARTIAL ({done_n}/{total_target} rounds)"

    # 1. Map x Difficulty table
    lines = [
        f"# How hard is 13.9 really? ({status})",
        "",
        f"Counted on `origin/next` (`{commit}`), 120 FPS (`steps=1`), fresh seeds `{SEED_BASE}..{SEED_BASE + 199}`, with what a player owns on each map (`0..8,600` Buggy garage points, `4..15` open towers, paired tower draws between `expert` and `goal builder`). Nothing in `Game/Source` or `data/` was changed.",
        "",
        f"- **Completed rounds:** {done_n} of {total_target} (broken: {len(broken)})",
        f"- **Confidence interval:** every win rate shows ±95% normal margin (`1.96 * sqrt(p(1-p)/n)`).",
        f"- **`count/balance-audit`:** branch does not exist on `origin` (checked with `git ls-remote origin`), so no numbers from it could be compared.",
        "",
        "## 1. Win rates by map and difficulty",
        "",
        "| Map | Owned pts / towers | Medium goal | Medium (expert + goal builder) | Medium expert | Medium goal builder | Medium average | Hard (expert + goal builder) | Hard expert | Hard goal builder |",
        "|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|",
    ]

    summary = {"commit": commit, "done": done_n, "target": total_target, "broken": len(broken), "maps": {}}

    def subset(m=None, diff=None, groups=None):
        return [r for r in rows if (m is None or r["map"] == m) and (diff is None or r["difficulty"] == diff) and (groups is None or r["group"] in groups)]

    for m in MAPS:
        med_eg = subset(m, "Medium", ("expert", "goal_builder"))
        med_e = subset(m, "Medium", ("expert",))
        med_g = subset(m, "Medium", ("goal_builder",))
        med_a = subset(m, "Medium", ("average",))
        hrd_eg = subset(m, "Hard", ("expert", "goal_builder"))
        hrd_e = subset(m, "Hard", ("expert",))
        hrd_g = subset(m, "Hard", ("goal_builder",))
        own = MAP_OWNED[m]
        n_open = len(open_towers(own["stars"]))
        lines.append(
            f"| {m} | {own['points']:,} / {n_open} | {GOALS[(m, 'Medium')]} | "
            f"{fmt_pct(sum(r['won'] for r in med_eg), len(med_eg))} | "
            f"{fmt_pct(sum(r['won'] for r in med_e), len(med_e))} | "
            f"{fmt_pct(sum(r['won'] for r in med_g), len(med_g))} | "
            f"{fmt_pct(sum(r['won'] for r in med_a), len(med_a))} | "
            f"{fmt_pct(sum(r['won'] for r in hrd_eg), len(hrd_eg))} | "
            f"{fmt_pct(sum(r['won'] for r in hrd_e), len(hrd_e))} | "
            f"{fmt_pct(sum(r['won'] for r in hrd_g), len(hrd_g))} |"
        )
        summary["maps"][m] = {
            "med_eg": [sum(r["won"] for r in med_eg), len(med_eg)],
            "med_e": [sum(r["won"] for r in med_e), len(med_e)],
            "med_g": [sum(r["won"] for r in med_g), len(med_g)],
            "med_a": [sum(r["won"] for r in med_a), len(med_a)],
            "hrd_eg": [sum(r["won"] for r in hrd_eg), len(hrd_eg)],
            "hrd_e": [sum(r["won"] for r in hrd_e), len(hrd_e)],
            "hrd_g": [sum(r["won"] for r in hrd_g), len(hrd_g)],
        }

    # Totals row
    med_eg = subset(None, "Medium", ("expert", "goal_builder"))
    med_e = subset(None, "Medium", ("expert",))
    med_g = subset(None, "Medium", ("goal_builder",))
    med_a = subset(None, "Medium", ("average",))
    hrd_eg = subset(None, "Hard", ("expert", "goal_builder"))
    hrd_e = subset(None, "Hard", ("expert",))
    hrd_g = subset(None, "Hard", ("goal_builder",))
    lines.append(
        f"| **All 8 maps** | | ~53-67% | "
        f"**{fmt_pct(sum(r['won'] for r in med_eg), len(med_eg))}** | "
        f"**{fmt_pct(sum(r['won'] for r in med_e), len(med_e))}** | "
        f"**{fmt_pct(sum(r['won'] for r in med_g), len(med_g))}** | "
        f"**{fmt_pct(sum(r['won'] for r in med_a), len(med_a))}** | "
        f"**{fmt_pct(sum(r['won'] for r in hrd_eg), len(hrd_eg))}** | "
        f"**{fmt_pct(sum(r['won'] for r in hrd_e), len(hrd_e))}** | "
        f"**{fmt_pct(sum(r['won'] for r in hrd_g), len(hrd_g))}** |"
    )

    # 2. Tower win impact (relative to same group/map/difficulty baseline) & damage-for-price
    baseline = {}
    grp = collections.defaultdict(list)
    for r in rows:
        grp[(r["group"], r["map"], r["difficulty"])].append(r["won"])
    for k, v in grp.items():
        baseline[k] = sum(v) / len(v)

    # For towers: count rounds where the tower was optional/drawn (exclude Coast for base 4, exclude WaterCannon/Freezer for expert/goal_builder where always brought)
    tower_deltas = collections.defaultdict(list)
    for r in rows:
        b = baseline[(r["group"], r["map"], r["difficulty"])]
        d = 100.0 * (float(r["won"]) - b)
        kinds = r.get("mix", {}).get("kinds", [])
        for k in kinds:
            if r["map"] == "Coast":
                continue
            if r["group"] in ("expert", "goal_builder") and k in ("WaterCannon", "Freezer"):
                continue
            tower_deltas[k].append(d)

    # Damage for price by phase (early / middle / late) across all rounds
    price_phases = mixes_report.phases(rows)

    def mean_ci(vals):
        n = len(vals)
        if n == 0:
            return 0.0, 0.0, 0
        mu = sum(vals) / n
        if n == 1:
            return mu, 0.0, 1
        var = sum((x - mu) ** 2 for x in vals) / (n - 1)
        return mu, 1.96 * math.sqrt(var / n), n

    tower_rows = []
    for k in sorted(set(tower_deltas) | set(price_phases)):
        mu, ci, n = mean_ci(tower_deltas.get(k, []))
        ph = price_phases.get(k, {})
        early = ph.get("early", {}).get("for its price", None)
        mid = ph.get("middle", {}).get("for its price", None)
        late = ph.get("late", {}).get("for its price", None)
        tower_rows.append((mu, ci, n, k, early, mid, late))
    tower_rows.sort(key=lambda x: -x[0])

    lines += [
        "",
        "## 2. Towers: win-rate edge and damage for price",
        "",
        "Win-rate edge is measured against the same `(robot, map, difficulty)` mean on rounds where the tower was randomly drawn (excluding Coast where all 4 starter towers are fixed, and excluding `WaterCannon`/`Freezer` on `expert`/`goal_builder` where they are always brought; `WaterCannon` and `Freezer` win edges come from `average` on maps 2–8). `For its price` compares damage share to XP-worth share within each round (`1.00` = average).",
        "",
        "| Tower | Win edge (±95%) | Drawn n | Early dmg/XP | Mid dmg/XP | Late dmg/XP |",
        "|---|---:|---:|---:|---:|---:|",
    ]
    for mu, ci, n, k, e, m_, l_ in tower_rows:
        ef = f"{e:.2f}" if e is not None else "-"
        mf = f"{m_:.2f}" if m_ is not None else "-"
        lf = f"{l_:.2f}" if l_ is not None else "-"
        edge_s = f"{mu:+.1f} ± {ci:.1f} pp" if n else "-"
        lines.append(f"| {k} | {edge_s} | {n} | {ef} | {mf} | {lf} |")

    # 3. Weapons & Super weapons (merges) — conditioned on reaching wave >= 12 to reduce survival bias
    late_rows = [r for r in rows if r.get("wave", 0) >= 12]
    late_base = {}
    lgrp = collections.defaultdict(list)
    for r in late_rows:
        lgrp[(r["group"], r["map"], r["difficulty"])].append(r["won"])
    for k, v in lgrp.items():
        late_base[k] = sum(v) / len(v)

    weapon_deltas = collections.defaultdict(list)
    weapon_share = collections.defaultdict(list)
    super_deltas = collections.defaultdict(list)
    tower_merge_deltas = collections.defaultdict(list)
    for r in late_rows:
        b = late_base[(r["group"], r["map"], r["difficulty"])]
        d = 100.0 * (float(r["won"]) - b)
        carries = set(r.get("carries") or [])
        supers = {s.split(" in wave ")[0] for s in (r.get("supers") or [])}
        tmerges = set(r.get("merged_into") or [])
        for w in carries:
            weapon_deltas[w].append(d)
        for s in supers:
            super_deltas[s].append(d)
        for tm in tmerges:
            tower_merge_deltas[tm].append(d)
        dmg = r.get("damage_by") or {}
        tot = sum(dmg.values()) or 1.0
        for w, v in dmg.items():
            if w in carries or w in supers:
                weapon_share[w].append(100.0 * v / tot)

    w_rows = []
    for w, vals in weapon_deltas.items():
        if len(vals) >= 15:
            mu, ci, n = mean_ci(vals)
            sh = sum(weapon_share[w]) / len(weapon_share[w]) if weapon_share[w] else 0.0
            w_rows.append((mu, ci, n, w, sh))
    w_rows.sort(key=lambda x: -x[0])

    s_rows = []
    for s, vals in super_deltas.items():
        if len(vals) >= 5:
            mu, ci, n = mean_ci(vals)
            sh = sum(weapon_share[s]) / len(weapon_share[s]) if weapon_share[s] else 0.0
            s_rows.append((mu, ci, n, s, sh))
    s_rows.sort(key=lambda x: -x[0])

    tm_rows = []
    for tm, vals in tower_merge_deltas.items():
        if len(vals) >= 5:
            mu, ci, n = mean_ci(vals)
            tm_rows.append((mu, ci, n, tm))
    tm_rows.sort(key=lambda x: -x[0])

    lines += [
        "",
        "## 3. Weapons, super weapons & tower merges (rounds reaching wave 12+)",
        "",
        "| Weapon | Win edge (±95%) | Rounds | Mean share of car dmg |",
        "|---|---:|---:|---:|",
    ]
    for mu, ci, n, w, sh in w_rows:
        lines.append(f"| {w} | {mu:+.1f} ± {ci:.1f} pp | {n} | {sh:.1f}% |")

    lines += [
        "",
        "### Merged (super) weapons",
        "",
        "| Super weapon | Win edge (±95%) | Rounds | Mean share of car dmg |",
        "|---|---:|---:|---:|",
    ]
    for mu, ci, n, s, sh in s_rows:
        lines.append(f"| {s} | {mu:+.1f} ± {ci:.1f} pp | {n} | {sh:.1f}% |")

    lines += [
        "",
        "### Tower merges",
        "",
        "| Tower merge | Win edge (±95%) | Rounds |",
        "|---|---:|---:|",
    ]
    for mu, ci, n, tm in tm_rows:
        lines.append(f"| {tm} | {mu:+.1f} ± {ci:.1f} pp | {n} |")

    # 4. Losses by wave and killer per map
    lines += [
        "",
        "## 4. Where rounds are lost and to whom",
        "",
        "| Map | Diff | Lost / Total | Tank / Car | Ended W1-16 / 17-22 / 23-29 / 30 | Top tank killers (lost rounds) |",
        "|---|---|---:|---:|---:|---|",
    ]
    for diff in ("Medium", "Hard"):
        for m in MAPS:
            sub = subset(m, diff)
            gone = [r for r in sub if not r["won"]]
            if not sub:
                continue
            tank_l = sum(1 for r in gone if "tank" in (r.get("result") or ""))
            car_l = sum(1 for r in gone if "car" in (r.get("result") or ""))
            w1 = sum(1 for r in gone if r["wave"] <= 16)
            w2 = sum(1 for r in gone if 17 <= r["wave"] <= 22)
            w3 = sum(1 for r in gone if 23 <= r["wave"] <= 29)
            w4 = sum(1 for r in gone if r["wave"] >= 30)
            killers = collections.Counter()
            for r in gone:
                for k, v in (r.get("tank_lost_by") or {}).items():
                    killers[k] += v
            tot_k = sum(killers.values()) or 1
            top_k = ", ".join(f"{k} {100.0 * v / tot_k:.0f}%" for k, v in killers.most_common(4))
            lines.append(f"| {m} | {diff} | {len(gone)}/{len(sub)} | {tank_l}/{car_l} | {w1} / {w2} / {w3} / {w4} | {top_k or '-'} |")

    report_md.parent.mkdir(parents=True, exist_ok=True)
    report_md.write_text("\n".join(lines) + "\n", encoding="utf-8")
    summary_json.parent.mkdir(parents=True, exist_ok=True)
    summary_json.write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")
    print(f"[report] {status}: wrote {report_md}", flush=True)


def push_snapshot(report_md, summary_json, out_file, done_n, total_target):
    import gzip
    try:
        gz_path = REPO / "harness" / "counts" / "count-139.exact.jsonl.gz"
        gz_path.parent.mkdir(parents=True, exist_ok=True)
        if out_file.exists():
            with out_file.open("rb") as src, gzip.open(gz_path, "wb") as dst:
                shutil.copyfileobj(src, dst)
        subprocess.run(["git", "-C", str(REPO), "add", str(report_md), str(summary_json), str(gz_path)], check=True)
        diff = subprocess.run(["git", "-C", str(REPO), "diff", "--cached", "--quiet"])
        if diff.returncode == 0:
            return
        msg = f"count-139: update results ({done_n}/{total_target} rounds)"
        subprocess.run(["git", "-C", str(REPO), "commit", "-m", msg], check=True)
        subprocess.run(["git", "-C", str(REPO), "push", "-u", "origin", "vm/count-139"], check=True)
        print(f"[push] pushed {done_n}/{total_target} rounds to origin vm/count-139", flush=True)
    except Exception as e:
        print(f"[push] warning: {e}", flush=True)


def run_batch(batch, folder, out_file, lock, fp, files, prices, worker_id):
    out = folder / f"work-{os.getpid()}-{worker_id}"
    shutil.rmtree(out, ignore_errors=True)
    out.mkdir(parents=True)
    m = batch[0]["map"]
    diff = batch[0]["difficulty"]
    job = {
        "name": "count139",
        "map": m,
        "switches": f"-Waves=Normal -Difficulty={diff}",
        "last_wave": 0,
        "garage": 0,
        "fast": True,
        "steps": 1,
        "style": "mixed",
        "player": {"skill": 0.6},
        "first": [],
        "then": [],
        "state": {"difficulty": diff, "driver": "NanaNitro", "acting": "NanaNitro", "car": "Buggy", "wave": 0, "mode": "Normal"},
        "each": {str(x["seed"]): x["each"] for x in batch},
        "seeds": [x["seed"] for x in batch],
        "workers": 1,
        "files": files,
    }
    (out / "job.json").write_text(json.dumps(job), encoding="utf-8")
    subprocess.run(
        [str(harness.BUILD / "play"), "job", str(harness.REPO), str(harness.maps()), str(out / "job.json"), str(out)],
        stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
    )
    written = []
    for x in batch:
        f = out / f"{x['seed']}.json"
        r = json.loads(f.read_text(encoding="utf-8")) if f.exists() else {"result": "missing"}
        row = {
            "fingerprint": fp,
            "group": x["group"],
            "n": x["n"],
            "map": x["map"],
            "difficulty": x["difficulty"],
            "waves": x["waves"],
            "seed": x["seed"],
            "levels": x["levels"],
            "mix": x["mix"],
            **(mixes.short(r, prices) if "car_damage" in r else {"result": r.get("result"), "won": False, "broken": True, "notes": r.get("notes")}),
        }
        written.append(row)
    with lock, out_file.open("a", encoding="utf-8") as to:
        for row in written:
            to.write(json.dumps(row, separators=(",", ":")) + "\n")
    shutil.rmtree(out, ignore_errors=True)
    return written


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--smoke", action="store_true", help="run 1 Coast Medium round to verify zero missing-asset notes")
    ap.add_argument("--run", action="store_true", help="run the full 13.9 count")
    ap.add_argument("--report", action="store_true", help="write report from existing exact.jsonl")
    ap.add_argument("--seeds", type=int, default=200, help="seeds per robot per map (default 200)")
    ap.add_argument("--workers", type=int, default=2, help="parallel workers (default 2)")
    ap.add_argument("--wave-size", type=int, default=25, help="interleaved seeds per wave (default 25)")
    ap.add_argument("--max-rounds", type=int, default=0, help="stop cleanly after completing at least N new rounds (0 = all)")
    ap.add_argument("--batch-size", type=int, default=4, help="rounds per map job (default 4)")
    ap.add_argument("--push", action="store_true", help="commit and push partial reports after each wave/run")
    ap.add_argument("--name", default="count-139", help="folder name under HARNESS_RUNS/mixes/")
    args = ap.parse_args()

    t = scenario.Tables()
    th = mixes.Things(t)
    files = mixes.everything(t).files()
    prices = mixes.worth(t)
    levels_by_map = {m: cheapest_levels(MAP_OWNED[m]["points"]) for m in MAPS}
    open_by_map = {m: open_towers(MAP_OWNED[m]["stars"]) for m in MAPS}

    folder = harness.RUNS / "mixes" / args.name
    folder.mkdir(parents=True, exist_ok=True)
    out_file = folder / "exact.jsonl"
    report_md = REPO / "docs" / "findings" / "count-139-progress.md"
    summary_json = REPO / "harness" / "counts" / "count-139-summary.json"

    if not (harness.BUILD / "play").exists():
        sys.exit(f"Harness binary not found at {harness.BUILD / 'play'}; build it first.")
    harness.maps()
    fp, parts = run_guard.exact_fingerprint(harness, t, maps=list(MAPS), steps=1, crowd=0, garage=0, data_dir=REPO / "data")
    commit = git_head()

    if args.smoke:
        smoke_dir = folder / "smoke"
        shutil.rmtree(smoke_dir, ignore_errors=True)
        smoke_dir.mkdir(parents=True)
        x = task_spec("expert", "Coast", "Medium", SEED_BASE, th, levels_by_map, open_by_map)
        lock = threading.Lock()
        smoke_out = smoke_dir / "smoke.jsonl"
        rows = run_batch([x], smoke_dir, smoke_out, lock, fp, files, prices, 0)
        r = rows[0]
        notes = r.get("notes") or []
        print(f"SMOKE Coast Medium expert seed={SEED_BASE}: result={r.get('result')} wave={r.get('wave')} sec={r.get('seconds')} kills={r.get('kills')} repairs={r.get('repairs')} notes={notes}")
        if any("missing-asset" in str(n) for n in notes) or r.get("broken"):
            sys.exit("SMOKE FAILED: broken or missing-asset note")
        shutil.rmtree(smoke_dir, ignore_errors=True)
        return

    total_target = args.seeds * len(MAPS) * len(SUITES)
    if args.report and not args.run:
        rows_dict = load_rows(out_file)
        write_report(rows_dict, report_md, summary_json, total_target, commit)
        return

    if args.run:
        info = run_guard.guard_jsonl(folder, "exact", fp, parts, fresh=False)
        rows_dict = load_rows(out_file)
        tasks = build_tasks(args.seeds, th, levels_by_map, open_by_map, wave_size=args.wave_size)
        lock = threading.Lock()
        print(f"[start] count-139 commit={commit} fp={fp} workers={args.workers} already={len(rows_dict)}/{total_target} max_rounds={args.max_rounds}", flush=True)
        t0 = time.time()
        started_this_run = 0
        done_this_run = 0
        # Execute wave by wave so partial results cover every map & suite evenly.
        wave_len = args.wave_size * len(MAPS) * len(SUITES)
        for w_idx in range(0, len(tasks), wave_len):
            if args.max_rounds > 0 and done_this_run >= args.max_rounds:
                break
            wave_tasks = [x for x in tasks[w_idx:w_idx + wave_len] if task_key(x) not in rows_dict]
            if not wave_tasks:
                continue
            groups = collections.defaultdict(list)
            for x in wave_tasks:
                groups[(x["group"], x["map"], x["difficulty"])].append(x)
            bsz = max(1, args.batch_size)
            batches = [lst[i:i + bsz] for lst in groups.values() for i in range(0, len(lst), bsz)]
            b_idx = 0
            b_lock = threading.Lock()
            done_in_wave = 0

            def worker(wid):
                nonlocal b_idx, done_in_wave, started_this_run, done_this_run
                while True:
                    with b_lock:
                        if b_idx >= len(batches):
                            return
                        if args.max_rounds > 0 and started_this_run >= args.max_rounds:
                            return
                        b = batches[b_idx]
                        b_idx += 1
                        started_this_run += len(b)
                    written = run_batch(b, folder, out_file, lock, fp, files, prices, wid)
                    with lock:
                        for row in written:
                            rows_dict[task_key(row)] = row
                        done_in_wave += len(written)
                        done_this_run += len(written)
                        el = (time.time() - t0) / 60.0
                        print(f"[progress] +{done_this_run} ({len(rows_dict)}/{total_target}, {el:.1f} min)", flush=True)

            with concurrent.futures.ThreadPoolExecutor(args.workers) as pool:
                for fut in [pool.submit(worker, i) for i in range(args.workers)]:
                    fut.result()

            write_report(rows_dict, report_md, summary_json, total_target, commit)
            if args.push:
                push_snapshot(report_md, summary_json, out_file, len(rows_dict), total_target)

        write_report(rows_dict, report_md, summary_json, total_target, commit)
        if args.push:
            push_snapshot(report_md, summary_json, out_file, len(rows_dict), total_target)
        print(f"[done] count-139 ran +{done_this_run} ({len(rows_dict)}/{total_target}) in {(time.time() - t0) / 60.0:.1f} min", flush=True)


if __name__ == "__main__":
    main()
