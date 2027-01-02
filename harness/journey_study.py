#!/usr/bin/env python3
"""Runs batches of full empty-save journeys (harness/journey.py) across beginner, average, and good players,
saves compact per-seed results under harness/counts/journey/, and prints timeline / dry-stretch / stuck-point tables.

Examples:
    HARNESS_MAPS=/path/to/maps python3 harness/journey_study.py run --player beginner --seeds 1000,2000,3000,4000 --workers 4
    python3 harness/journey_study.py report
"""
import argparse
import concurrent.futures
import csv
import json
import os
import statistics
import sys
import time
from collections import Counter, defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import harness
import journey
import mixes
import scenario

REPO = harness.REPO
OUT_DIR = HERE / "counts" / "journey"


class StudyTrip(journey.Trip):
    """Extends journey.Trip with the built-in 'beginner' robot (scenario.py 'beginner' + RaceTest 'careful')
    and keeps each player's own race skill without silently promoting beginner/average to good."""

    def __init__(self, out, first_hour, tries, who="average", shop="upgrades", start=None, medium=3, seed=0, race_tries=12, keep_skill=True):
        base_who = "average" if who == "beginner" else who
        super().__init__(out, first_hour, tries, base_who, shop, start, medium, seed)
        self.who = who
        self.race_tries = race_tries
        self.keep_skill = keep_skill
        if who == "beginner":
            self.player = scenario.parse("name: x\nmap: Coast\nrounds: 1\n\n[a]\ndifficulty: Easy\nplayer: beginner\n", "x")["jobs"][0]
            self.things = None

    def race_driver(self, attempt_idx):
        if self.who == "good":
            return "good"
        if self.who == "beginner":
            return "careful"
        if not self.keep_skill and attempt_idx >= self.tries * 2:
            return "good"
        return "average"

    def play(self):
        self.ready = {r["Name"] for r in csv.DictReader(open(REPO / "data" / "towers.csv", encoding="utf-8-sig")) if r.get("Ready", "True").strip().lower() in ("true", "1", "yes")}
        self.cars_ready = {r["Name"] for r in csv.DictReader(open(REPO / "data" / "car_extras.csv", encoding="utf-8-sig")) if r.get("Ready", "").strip().lower() == "true"}
        reached = []
        self.stuck_at = None
        for i, where in enumerate([] if self.start else journey.ORDER):
            won = False
            for n in range(self.tries):
                if where == "Redwater" and n == 0:
                    s = self.round(where, "Easy", close_at=4)
                    at = s["journey"].get("closed_at")
                    s = self.round(where, "Easy", **{"continue": True, "expect_wave": at})
                else:
                    s = self.round(where, "Easy")
                if not s["journey"].get("open", False):
                    break
                won = any(p["won"] and not p["short"] for p in s["journey"].get("paid", []))
                if won:
                    break
            if not won:
                self.stuck_at = f"map:{where}:Easy"
                self.bad(f"{where} wasn't won on Easy in {self.tries} tries, so the trip ends here")
                break
            reached.append(where)
            if i + 1 == len(journey.ORDER):
                break
            nxt, through = journey.ORDER[i + 1], False
            for n in range(self.race_tries):
                s = self.race(nxt, self.race_driver(n))
                through = bool(s.get("opened"))
                if through:
                    break
            if not through:
                self.stuck_at = f"race:{journey.RACE_TO[nxt]}->{nxt}"
                self.bad(f"the race to {nxt} wasn't won in {self.race_tries} tries, so the trip ends here")
                break
        self.reached = reached
        self.stars = {}
        if len(reached) == len(journey.ORDER) or self.start:
            if not self.start:
                self.round("Coast", "Easy", endless=True, last_wave=35)
            for where in [m for m in journey.ORDER if m not in self.skip]:
                s = None
                for n in range(self.medium):
                    s = self.round(where, "Medium")
                    if s["result"] == "won":
                        break
                self.stars[where] = (n + 1) if (s and s["result"] == "won") else None
            if self.last:
                self.owed(self.last, at_end=True)
        return self


def compact_step(s):
    """Strip bulky nested fields while keeping every progression, unlock, timing, and error fact."""
    out = {k: s.get(k) for k in ("no", "kind", "map", "difficulty", "result", "wave", "took", "seconds", "earned", "new", "race", "to", "who", "place", "sign", "points", "opened", "won", "close_at", "continue", "endless")}
    j = s.get("journey") or {}
    if j:
        out["short"] = bool(j.get("short"))
        out["bought"] = j.get("bought", [])
        out["paid"] = j.get("paid", [])
        for tag in ("before", "after"):
            st = j.get(tag)
            if st:
                out[tag] = {
                    k: st.get(k)
                    for k in ("points", "stars", "rounds", "spots", "stickers", "stars_on", "maps", "races_open", "races_won", "towers", "cars", "drivers", "hats", "earned", "seconds", "new_start", "gentle")
                }
    return {k: v for k, v in out.items() if v is not None}


def run_one(player, seed, tries, race_tries, medium, shop, maps_dir):
    os.environ["HARNESS_MAPS"] = str(maps_dir)
    out_file = OUT_DIR / f"{player}_{seed}.json"
    if out_file.exists():
        return {"player": player, "seed": seed, "cached": True, "path": str(out_file)}
    work = harness.RUNS / "journey-study" / f"{player}_{seed}"
    t0 = time.time()
    trip = StudyTrip(work, first_hour=None, tries=tries, who=player, shop=shop, start=None, medium=medium, seed=seed, race_tries=race_tries, keep_skill=True)
    trip.play()
    trip.report()
    payload = {
        "player": player,
        "seed": seed,
        "tries": tries,
        "race_tries": race_tries,
        "medium": medium,
        "shop": shop,
        "maps_dir": Path(maps_dir).name,
        "first_hour": trip.first_hour,
        "stuck_at": trip.stuck_at,
        "reached": trip.reached,
        "medium_tries": trip.stars,
        "summary": trip.summary,
        "wrong": trip.wrong,
        "notes": trip.notes,
        "wall_seconds": round(time.time() - t0, 1),
        "steps": [compact_step(s) for s in trip.steps],
    }
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    out_file.write_text(json.dumps(payload, indent=1), encoding="utf-8")
    # Clean large per-step run folder once compact JSON is saved
    import shutil
    shutil.rmtree(work, ignore_errors=True)
    return {
        "player": player,
        "seed": seed,
        "cached": False,
        "reached": len(trip.reached),
        "stuck_at": trip.stuck_at,
        "hours": trip.summary.get("hours"),
        "stars": (trip.last or {}).get("stars"),
        "earned": trip.summary.get("earned"),
        "wall_s": payload["wall_seconds"],
        "wrong": len(trip.wrong),
    }


def load_tables():
    cars = [(r["Name"], int(r["UnlockCost"])) for r in csv.DictReader(open(REPO / "data" / "cars.csv", encoding="utf-8-sig")) if int(r["UnlockCost"]) > 0]
    cars.sort(key=lambda x: (x[1], x[0]))
    unlocks = list(csv.DictReader(open(REPO / "data" / "unlocks.csv", encoding="utf-8-sig")))
    towers = [r["Unlocks"] for r in unlocks if r["Kind"] == "Tower"]
    spots = [int(r["Unlocks"]) for r in unlocks if r["Kind"] == "TowerSpot"]
    drivers = [r["Unlocks"] for r in unlocks if r["Kind"] == "Driver"]
    hats = [r["Name"] for r in csv.DictReader(open(REPO / "data" / "tank_hats.csv", encoding="utf-8-sig")) if r.get("Ready", "True").strip().lower() in ("true", "1", "yes")]
    maps = [m for m in journey.ORDER if m != "Coast"]
    return {"cars": cars, "towers": towers, "spots": spots, "drivers": drivers, "hats": hats, "maps": maps, "unlocks": unlocks}


def analyze_run(data, tables):
    """Extract per-unlock timestamps (minutes), dry stretches, repeats, and duplicate-unlock flags from one journey JSON."""
    steps = data["steps"]
    clock_s = 0.0
    first_seen = {}
    opened_counts = Counter()
    disappeared = []
    prev_sets = {"maps": {"Coast"}, "towers": {"WaterCannon", "Freezer", "GiantFan", "LightningTower"}, "drivers": {"NanaNitro"}, "hats": set(), "spots": 4}
    dry_all = []      # stretches without any new thing (including first win, sticker)
    dry_unlock = []   # stretches without any concrete unlock (map, tower, spot, driver, hat, car-afford)
    cur_all_start, cur_all_steps = 0.0, []
    cur_unl_start, cur_unl_steps = 0.0, []

    car_prices = tables["cars"]
    cum_car_cost = 0
    cum_car_targets = []
    for cname, price in car_prices:
        cum_car_cost += price
        cum_car_targets.append((cname, price, cum_car_cost))

    easy_tries = Counter()
    race_tries = Counter()
    med_tries = Counter()

    for idx, s in enumerate(steps):
        dt = float(s.get("seconds") or 0.0)
        clock_s += dt
        mins = clock_s / 60.0

        if s["kind"] == "round" and not s.get("close_at") and not s.get("endless"):
            if s.get("difficulty") == "Easy" and not s.get("short"):
                easy_tries[s["map"]] += 1
            elif s.get("difficulty") == "Medium":
                med_tries[s["map"]] += 1
        elif s["kind"] == "race":
            race_tries[s["race"]] += 1

        got_unlock = False
        # Track paid.opened duplicates
        for p in s.get("paid", []):
            for item in p.get("opened", []):
                opened_counts[item] += 1

        # Track maps
        if s["kind"] == "race" and s.get("opened"):
            to = s["to"]
            if to not in prev_sets["maps"]:
                prev_sets["maps"].add(to)
                first_seen.setdefault(f"map:{to}", mins)
                got_unlock = True

        after = s.get("after")
        if after:
            for m in after.get("maps", []):
                if m not in prev_sets["maps"]:
                    prev_sets["maps"].add(m)
                    first_seen.setdefault(f"map:{m}", mins)
                    got_unlock = True
            for t in after.get("towers", []):
                if t not in prev_sets["towers"]:
                    prev_sets["towers"].add(t)
                    first_seen.setdefault(f"tower:{t}", mins)
                    got_unlock = True
            for d in after.get("drivers", []):
                if d not in prev_sets["drivers"]:
                    prev_sets["drivers"].add(d)
                    first_seen.setdefault(f"driver:{d}", mins)
                    got_unlock = True
            for h in after.get("hats", []):
                if h not in prev_sets["hats"]:
                    prev_sets["hats"].add(h)
                    first_seen.setdefault(f"hat:{h}", mins)
                    got_unlock = True
            sp = int(after.get("spots", 4))
            while sp > prev_sets["spots"]:
                prev_sets["spots"] += 1
                first_seen.setdefault(f"spot:{prev_sets['spots']}", mins)
                got_unlock = True
            # Check disappearance
            for k in ("maps", "towers", "drivers", "hats"):
                cur = set(after.get(k, []))
                missing = prev_sets[k] - cur
                if missing:
                    disappeared.append((idx + 1, k, sorted(missing)))

        # Track car affordability (by cumulative earned points if saving for cars, or after 50% Buggy = 2190 pts)
        earned = int(s.get("earned") or 0)
        for cname, price, cum_price in cum_car_targets:
            if earned >= price and f"car_alone:{cname}" not in first_seen:
                first_seen[f"car_alone:{cname}"] = mins
            if earned >= cum_price and f"car_cum:{cname}" not in first_seen:
                first_seen[f"car_cum:{cname}"] = mins
            if earned >= 2190 + cum_price and f"car_halfbuggy:{cname}" not in first_seen:
                first_seen[f"car_halfbuggy:{cname}"] = mins
        # Track car affordability by unspent points after Buggy upgrades
        if after:
            pts = int(after.get("points") or 0)
            for cname, price, _ in cum_car_targets:
                if pts >= price and f"car_spare:{cname}" not in first_seen:
                    first_seen[f"car_spare:{cname}"] = mins

        # Dry stretches
        if s.get("new"):
            if cur_all_steps:
                dry_all.append(((clock_s - dt - cur_all_start) / 60.0, cur_all_steps[0], cur_all_steps[-1]))
                cur_all_steps = []
            cur_all_start = clock_s
        else:
            cur_all_steps.append(f"{idx+1}:{s['kind']}:{s.get('map') or s.get('race')}:{s.get('difficulty') or s.get('place')}")

        if got_unlock:
            if cur_unl_steps:
                dry_unlock.append(((clock_s - dt - cur_unl_start) / 60.0, cur_unl_steps[0], cur_unl_steps[-1]))
                cur_unl_steps = []
            cur_unl_start = clock_s
        else:
            cur_unl_steps.append(f"{idx+1}:{s['kind']}:{s.get('map') or s.get('race')}:{s.get('difficulty') or s.get('place')}")

    if cur_all_steps:
        dry_all.append(((clock_s - cur_all_start) / 60.0, cur_all_steps[0], cur_all_steps[-1]))
    if cur_unl_steps:
        dry_unlock.append(((clock_s - cur_unl_start) / 60.0, cur_unl_steps[0], cur_unl_steps[-1]))

    dry_all.sort(reverse=True)
    dry_unlock.sort(reverse=True)
    dupes = {k: v for k, v in opened_counts.items() if v > 1}
    last_after = next((s["after"] for s in reversed(steps) if s.get("after")), {})
    return {
        "player": data["player"],
        "seed": data["seed"],
        "minutes": clock_s / 60.0,
        "reached": len(data.get("reached", [])),
        "stuck_at": data.get("stuck_at"),
        "stars": last_after.get("stars", 0),
        "earned": data.get("summary", {}).get("earned", 0),
        "stickers": last_after.get("stickers", 0),
        "hats": len(last_after.get("hats", [])),
        "first_seen": first_seen,
        "dry_all": dry_all[:5],
        "dry_unlock": dry_unlock[:5],
        "easy_tries": dict(easy_tries),
        "race_tries": dict(race_tries),
        "med_tries": dict(med_tries),
        "dupes": dupes,
        "disappeared": disappeared,
        "wrong": data.get("wrong", []),
    }


def wilson(k, n, z=1.96):
    if n <= 0:
        return (0.0, 0.0)
    p = k / n
    denom = 1.0 + z * z / n
    center = (p + z * z / (2 * n)) / denom
    half = z * ((p * (1 - p) / n + z * z / (4 * n * n)) ** 0.5) / denom
    return (max(0.0, center - half), min(1.0, center + half))


def fmt_stat(vals):
    if not vals:
        return "-"
    s = sorted(vals)
    med = statistics.median(s)
    lo, hi = s[0], s[-1]
    return f"{med:.1f}m ({lo:.1f}–{hi:.1f})"


def fmt_rate(k, n):
    lo, hi = wilson(k, n)
    return f"{k:2d}/{n:2d} ({100*k/n:5.1f}%, 95% CI {100*lo:.0f}–{100*hi:.0f}%)"


def cmd_report(args):
    tables = load_tables()
    files = sorted(OUT_DIR.glob("*.json"))
    if not files:
        print("No saved journey results in", OUT_DIR)
        return
    by_player = defaultdict(list)
    raw_by_player = defaultdict(list)
    for f in files:
        d = json.loads(f.read_text(encoding="utf-8"))
        by_player[d["player"]].append(analyze_run(d, tables))
        raw_by_player[d["player"]].append(d)

    all_hats = [f"hat:{h}" for h in tables["hats"]]

    for player in ("beginner", "average", "good"):
        runs = by_player.get(player, [])
        raws = raw_by_player.get(player, [])
        if not runs:
            continue
        n = len(runs)
        print(f"\n==================== {player.upper()} (n={n}) ====================")
        reached_all = sum(r["reached"] == 8 for r in runs)
        print(f"Reached all 8 maps: {fmt_rate(reached_all, n)} | "
              f"Median total time: {statistics.median(r['minutes'] for r in runs):.1f} min | "
              f"Median stars: {statistics.median(r['stars'] for r in runs):.1f} | "
              f"Median earned: {statistics.median(r['earned'] for r in runs):.0f} pts | "
              f"Median stickers: {statistics.median(r['stickers'] for r in runs):.1f}")
        stuck = Counter(r["stuck_at"] for r in runs if r["stuck_at"])
        if stuck:
            print("Stuck at:", dict(stuck))
        print("\nEasy map attempts (repeats = attempts - 1):")
        for m in journey.ORDER:
            vals = [r["easy_tries"][m] for r in runs if m in r["easy_tries"]]
            if vals:
                reps = sum(v - 1 for v in vals)
                print(f"  {m:10s}: med={statistics.median(vals):.1f}, mean={statistics.mean(vals):.2f}, max={max(vals)}, total_repeats={reps} (n={len(vals)})")
        print("Race attempts:")
        for to in journey.ORDER[1:]:
            rn = journey.RACE_TO[to]
            vals = [r["race_tries"][rn] for r in runs if rn in r["race_tries"]]
            if vals:
                reps = sum(v - 1 for v in vals)
                print(f"  {rn:18s}->{to:8s}: med={statistics.median(vals):.1f}, mean={statistics.mean(vals):.2f}, max={max(vals)}, total_repeats={reps} (n={len(vals)})")
        print("Medium map attempts (won / tried, median tries when won):")
        for m in journey.ORDER:
            tried = [d for d in raws if m in (d.get("medium_tries") or {})]
            if tried:
                won_vals = [d["medium_tries"][m] for d in tried if d["medium_tries"][m] is not None]
                all_vals = [r["med_tries"][m] for r in runs if m in r["med_tries"]]
                w_str = f"med_tries_if_won={statistics.median(won_vals):.1f}" if won_vals else "none won"
                print(f"  {m:10s}: won {fmt_rate(len(won_vals), len(tried))}  {w_str}  mean_att={statistics.mean(all_vals):.2f}")

        for label, keys in [
            ("Maps", [f"map:{m}" for m in tables["maps"]]),
            ("Towers", [f"tower:{t}" for t in tables["towers"]]),
            ("Tower Spots", [f"spot:{sp}" for sp in tables["spots"]]),
            ("Drivers", [f"driver:{d}" for d in tables["drivers"]]),
            ("Tank Hats (all 24 ready)", all_hats),
            ("Cars (cumulative earned >= single price)", [f"car_alone:{c}" for c, _ in tables["cars"]]),
            ("Cars (cumulative earned >= cumulative all-cars)", [f"car_cum:{c}" for c, _ in tables["cars"]]),
            ("Cars (after 50% Buggy 2190 pts + cumulative cars)", [f"car_halfbuggy:{c}" for c, _ in tables["cars"]]),
            ("Cars (unspent pts after Buggy upgrades >= price)", [f"car_spare:{c}" for c, _ in tables["cars"]]),
        ]:
            if not keys:
                continue
            print(f"\n{label}:")
            for k in keys:
                vals = [r["first_seen"][k] for r in runs if k in r["first_seen"]]
                print(f"  {k:34s}: {fmt_rate(len(vals), n):34s}  {fmt_stat(vals)}")

        print("\nLongest dry stretches (no new anything, incl. first win / sticker):")
        for rank in range(3):
            vals = [r["dry_all"][rank][0] for r in runs if len(r["dry_all"]) > rank]
            if vals:
                print(f"  Rank #{rank+1} per save: median {statistics.median(vals):.1f}m ({min(vals):.1f}–{max(vals):.1f}m, n={len(vals)})")
        flat_all = sorted([(dur, r["seed"], a, b) for r in runs for dur, a, b in r["dry_all"]], reverse=True)
        for dur, sd, a, b in flat_all[:5]:
            print(f"    {dur:5.1f}m  seed={sd}  {a} .. {b}")

        print("Longest dry stretches (no concrete unlock: map/tower/spot/driver/hat):")
        for rank in range(3):
            vals = [r["dry_unlock"][rank][0] for r in runs if len(r["dry_unlock"]) > rank]
            if vals:
                print(f"  Rank #{rank+1} per save: median {statistics.median(vals):.1f}m ({min(vals):.1f}–{max(vals):.1f}m, n={len(vals)})")
        flat_u = sorted([(dur, r["seed"], a, b) for r in runs for dur, a, b in r["dry_unlock"]], reverse=True)
        for dur, sd, a, b in flat_u[:5]:
            print(f"    {dur:5.1f}m  seed={sd}  {a} .. {b}")

        dupes = [(r["seed"], r["dupes"]) for r in runs if r["dupes"]]
        dis = [(r["seed"], r["disappeared"]) for r in runs if r["disappeared"]]
        wrongs = [(r["seed"], r["wrong"]) for r in runs if r["wrong"]]
        print(f"Duplicate paid.opened entries: {len(dupes)}/{n}" + (f" e.g. {dupes[:3]}" if dupes else ""))
        print(f"Disappeared unlocks: {len(dis)}/{n}" + (f" e.g. {dis[:3]}" if dis else ""))
        print(f"Journey invariant errors (excl. stuck): {sum(1 for _, w in wrongs if any('wasn\'t won' not in x for x in w))}/{n}")


def cmd_run(args):
    harness.build(quiet=True)
    maps_dir = harness.maps()
    missing = [m for m in journey.ORDER + list(journey.RACE_TO.values()) if not (maps_dir / f"{m}.bin").exists()]
    if missing:
        sys.exit(f"Missing map bins in {maps_dir}: {', '.join(missing)}")
    pairs = []
    if args.jobs:
        for item in args.jobs.split(","):
            item = item.strip()
            if not item:
                continue
            pl, sd = item.split(":", 1)
            pairs.append((pl.strip(), int(sd.strip())))
    else:
        if not args.player or not args.seeds:
            sys.exit("Pass either --jobs player:seed,... or both --player and --seeds")
        pairs = [(args.player, int(x)) for x in args.seeds.split(",") if x.strip()]
    print(f"Running {len(pairs)} journeys {pairs} (tries={args.tries}, race_tries={args.race_tries}, medium={args.medium}, shop={args.shop}, maps={maps_dir}, workers={args.workers})", flush=True)
    t0 = time.time()
    with concurrent.futures.ProcessPoolExecutor(max_workers=args.workers) as pool:
        futs = [pool.submit(run_one, pl, sd, args.tries, args.race_tries, args.medium, args.shop, str(maps_dir)) for pl, sd in pairs]
        for fut in concurrent.futures.as_completed(futs):
            res = fut.result()
            print("DONE:", json.dumps(res), flush=True)
    print(f"Batch finished in {time.time() - t0:.1f}s", flush=True)


def main():
    p = argparse.ArgumentParser()
    sub = p.add_subparsers(dest="cmd", required=True)
    r = sub.add_parser("run")
    r.add_argument("--player", choices=["beginner", "average", "average-four", "good"])
    r.add_argument("--seeds", help="Comma-separated starting seeds (space by 1000 so runs never overlap)")
    r.add_argument("--jobs", help="Comma-separated player:seed pairs (e.g. beginner:1000,average:21000,good:41000)")
    r.add_argument("--tries", type=int, default=6)
    r.add_argument("--race-tries", type=int, default=12)
    r.add_argument("--medium", type=int, default=1)
    r.add_argument("--shop", default="upgrades", choices=["upgrades", "cars", "nothing"])
    r.add_argument("--workers", type=int, default=4)
    sub.add_parser("report")
    args = p.parse_args()
    if args.cmd == "run":
        cmd_run(args)
    else:
        cmd_report(args)


if __name__ == "__main__":
    main()
