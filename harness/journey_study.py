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
    """Extends journey.Trip with the built-in 'beginner' robot (scenario.py 'beginner' + RaceTest 'careful'),
    keeps each player's own race skill, and checkpoints after every step so runs resume cleanly across short batches."""

    def __init__(self, out, first_hour, tries, who="average", shop="upgrades", start=None, medium=1, seed=0, race_tries=12, keep_skill=True, resume=True):
        self.out = Path(out).resolve()
        self.ckpt_path = self.out / "checkpoint.json"
        has_ckpt = resume and self.ckpt_path.exists() and (self.out / "save").exists()
        if has_ckpt:
            # Avoid journey.Trip.__init__'s shutil.rmtree(self.out) by initializing attributes directly
            self.first_hour, self.tries, self.who, self.shop = first_hour, tries, who, shop
            self.save = self.out / "save"
            self.start, self.medium = start, medium
            self.files = {}
            rules = (REPO / "data" / "rules.csv").read_text(encoding="utf-8-sig")
            import re
            row = re.search(r"\nFirstHour,([01]),", rules)
            assert row, "data/rules.csv has no FirstHour row with 0 or 1"
            ships = row.group(1) == "1"
            if first_hour is None:
                self.first_hour = first_hour = ships
            elif first_hour != ships:
                self.files = {"rules.csv": rules.replace(row.group(0), f"\nFirstHour,{int(first_hour)},")}
            self.ships = ships
            self.data = (self.out / "data") if self.files else (REPO / "data")
            base_who = "average" if who == "beginner" else who
            self.player = scenario.parse(f"name: x\nmap: Coast\nrounds: 1\n\n[a]\ndifficulty: Easy\nplayer: {'planner' if base_who == 'good' else 'average'}\n", "x")["jobs"][0]
            self.things = mixes.Things(scenario.Tables()) if base_who in ("good", "average-four") else None
            self.skip = []
            ck = json.loads(self.ckpt_path.read_text(encoding="utf-8"))
            self.phase = ck["phase"]
            self.idx = ck["idx"]
            self.attempt = ck["attempt"]
            self.no = ck["no"]
            self.hours = ck["hours"]
            self.reached = ck["reached"]
            self.stars = ck["stars"]
            self.stuck_at = ck["stuck_at"]
            self.last = ck["last"]
            self.wrong = ck["wrong"]
            self.notes = ck["notes"]
            self.steps = ck["steps"]
            self.wall_acc = float(ck.get("wall_seconds", 0.0))
        else:
            base_who = "average" if who == "beginner" else who
            super().__init__(out, first_hour, tries, base_who, shop, start, medium, seed)
            self.who = who
            self.phase = "easy" if not start else "medium"
            self.idx = 0
            self.attempt = 0
            self.reached = []
            self.stars = {}
            self.stuck_at = None
            self.wall_acc = 0.0

        self.race_tries = race_tries
        self.keep_skill = keep_skill
        if who == "beginner":
            self.player = scenario.parse("name: x\nmap: Coast\nrounds: 1\n\n[a]\ndifficulty: Easy\nplayer: beginner\n", "x")["jobs"][0]
            self.things = None
        self.ready = {r["Name"] for r in csv.DictReader(open(REPO / "data" / "towers.csv", encoding="utf-8-sig")) if r.get("Ready", "True").strip().lower() in ("true", "1", "yes")}
        self.cars_ready = {r["Name"] for r in csv.DictReader(open(REPO / "data" / "car_extras.csv", encoding="utf-8-sig")) if r.get("Ready", "").strip().lower() == "true"}

    def race_driver(self, attempt_idx):
        if self.who == "good":
            return "good"
        if self.who == "beginner":
            return "careful"
        if not self.keep_skill and attempt_idx >= self.tries * 2:
            return "good"
        return "average"

    def save_ckpt(self, wall_delta):
        self.wall_acc += wall_delta
        compact_steps = [compact_step(s) if "journey" in s else s for s in self.steps]
        self.steps = compact_steps
        ck = {
            "phase": self.phase,
            "idx": self.idx,
            "attempt": self.attempt,
            "no": self.no,
            "hours": self.hours,
            "reached": self.reached,
            "stars": self.stars,
            "stuck_at": self.stuck_at,
            "last": self.last,
            "wrong": self.wrong,
            "notes": self.notes,
            "wall_seconds": round(self.wall_acc, 1),
            "steps": compact_steps,
        }
        tmp = self.out / "checkpoint.json.tmp"
        tmp.write_text(json.dumps(ck, indent=1), encoding="utf-8")
        os.replace(tmp, self.ckpt_path)

    def play(self, deadline=None):
        med_maps = [m for m in journey.ORDER if m not in self.skip]
        while self.phase != "done":
            if deadline is not None and time.time() >= deadline:
                return False
            t_step = time.time()
            if self.phase == "easy":
                where = journey.ORDER[self.idx]
                if where == "Redwater" and self.attempt == 0:
                    s = self.round(where, "Easy", close_at=4)
                    at = s["journey"].get("closed_at")
                    s = self.round(where, "Easy", **{"continue": True, "expect_wave": at})
                else:
                    s = self.round(where, "Easy")
                is_open = s["journey"].get("open", False)
                won = is_open and any(p["won"] and not p["short"] for p in s["journey"].get("paid", []))
                if won:
                    self.reached.append(where)
                    if self.idx + 1 == len(journey.ORDER):
                        self.phase, self.attempt = "endless", 0
                    else:
                        self.phase, self.attempt = "race", 0
                elif (not is_open) or (self.attempt + 1 >= self.tries):
                    self.stuck_at = f"map:{where}:Easy"
                    self.bad(f"{where} wasn't won on Easy in {self.tries} tries, so the trip ends here")
                    self.phase = "done"
                else:
                    self.attempt += 1
            elif self.phase == "race":
                nxt = journey.ORDER[self.idx + 1]
                s = self.race(nxt, self.race_driver(self.attempt))
                if bool(s.get("opened")):
                    self.idx += 1
                    self.phase, self.attempt = "easy", 0
                elif self.attempt + 1 >= self.race_tries:
                    self.stuck_at = f"race:{journey.RACE_TO[nxt]}->{nxt}"
                    self.bad(f"the race to {nxt} wasn't won in {self.race_tries} tries, so the trip ends here")
                    self.phase = "done"
                else:
                    self.attempt += 1
            elif self.phase == "endless":
                self.round("Coast", "Easy", endless=True, last_wave=35)
                self.phase, self.idx, self.attempt = "medium", 0, 0
            elif self.phase == "medium":
                if self.idx >= len(med_maps):
                    if self.last:
                        self.owed(self.last, at_end=True)
                    self.phase = "done"
                else:
                    where = med_maps[self.idx]
                    s = self.round(where, "Medium")
                    if s["result"] == "won":
                        self.stars[where] = self.attempt + 1
                        self.idx += 1
                        self.attempt = 0
                    elif self.attempt + 1 >= self.medium:
                        self.stars[where] = None
                        self.idx += 1
                        self.attempt = 0
                    else:
                        self.attempt += 1
                    if self.idx >= len(med_maps):
                        if self.last:
                            self.owed(self.last, at_end=True)
                        self.phase = "done"
            self.save_ckpt(time.time() - t_step)
        return True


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


def run_one(player, seed, tries, race_tries, medium, shop, maps_dir, deadline=None):
    os.environ["HARNESS_MAPS"] = str(maps_dir)
    out_file = OUT_DIR / f"{player}_{seed}.json"
    if out_file.exists():
        return {"player": player, "seed": seed, "status": "cached", "path": str(out_file)}
    if deadline is not None and time.time() >= deadline:
        return {"player": player, "seed": seed, "status": "deferred"}
    work = harness.RUNS / "journey-study" / f"{player}_{seed}"
    trip = StudyTrip(work, first_hour=None, tries=tries, who=player, shop=shop, start=None, medium=medium, seed=seed, race_tries=race_tries, keep_skill=True, resume=True)
    finished = trip.play(deadline=deadline)
    if not finished:
        return {
            "player": player,
            "seed": seed,
            "status": "paused",
            "phase": trip.phase,
            "idx": trip.idx,
            "steps": len(trip.steps),
            "reached": len(trip.reached),
            "wall_s": round(trip.wall_acc, 1),
        }
    trip.report()
    prof = trip.profile()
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
        "final_unlocked": prof.get("unlocked", {}),
        "final_challenges": prof.get("challenges", {}),
        "wrong": trip.wrong,
        "notes": trip.notes,
        "wall_seconds": round(trip.wall_acc, 1),
        "steps": [compact_step(s) if "journey" in s else s for s in trip.steps],
    }
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    out_file.write_text(json.dumps(payload, indent=1), encoding="utf-8")
    import shutil
    shutil.rmtree(work, ignore_errors=True)
    return {
        "player": player,
        "seed": seed,
        "status": "done",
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

        # Dry stretches (skip 0-second Redwater mid-round close_at save/continue probes)
        if not s.get("close_at"):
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
    n = len(s)
    med = statistics.median(s)
    mean = statistics.mean(s)
    lo, hi = s[0], s[-1]
    if n >= 2:
        se = statistics.stdev(s) / (n ** 0.5)
        ci = 1.96 * se
        return f"med {med:.1f}m | mean {mean:.1f}±{ci:.1f}m ({lo:.1f}–{hi:.1f})"
    return f"med {med:.1f}m ({lo:.1f}–{hi:.1f})"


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
        mins_list = [r["minutes"] for r in runs]
        stars_list = [r["stars"] for r in runs]
        earned_list = [r["earned"] for r in runs]
        stick_list = [r["stickers"] for r in runs]
        print(f"Reached all 8 maps: {fmt_rate(reached_all, n)} | "
              f"Total time: {fmt_stat(mins_list)} | "
              f"Median stars: {statistics.median(stars_list):.1f} ({min(stars_list)}–{max(stars_list)}) | "
              f"Median earned: {statistics.median(earned_list):.0f} pts ({min(earned_list)}–{max(earned_list)}) | "
              f"Median stickers: {statistics.median(stick_list):.1f}")
        stuck = Counter(r["stuck_at"] for r in runs if r["stuck_at"])
        if stuck:
            print("Stuck at:", dict(stuck))

        easy_rep_per_save = [sum(v - 1 for v in r["easy_tries"].values()) for r in runs]
        race_rep_per_save = [sum(v - 1 for v in r["race_tries"].values()) for r in runs]
        print(f"Total Easy map repeats/save: med={statistics.median(easy_rep_per_save):.1f}, mean={statistics.mean(easy_rep_per_save):.2f}, max={max(easy_rep_per_save)}, saves_with_repeat={fmt_rate(sum(x > 0 for x in easy_rep_per_save), n)}")
        print(f"Total Race repeats/save:     med={statistics.median(race_rep_per_save):.1f}, mean={statistics.mean(race_rep_per_save):.2f}, max={max(race_rep_per_save)}, saves_with_repeat={fmt_rate(sum(x > 0 for x in race_rep_per_save), n)}")

        print("\nEasy map attempts (repeats = attempts - 1):")
        for m in journey.ORDER:
            vals = [r["easy_tries"][m] for r in runs if m in r["easy_tries"]]
            if vals:
                reps = sum(v - 1 for v in vals)
                first_try = sum(v == 1 for v in vals)
                print(f"  {m:10s}: 1st-try {fmt_rate(first_try, len(vals)):30s} med={statistics.median(vals):.1f}, mean={statistics.mean(vals):.2f}, max={max(vals)}, repeats={reps}")
        print("Race attempts:")
        for to in journey.ORDER[1:]:
            rn = journey.RACE_TO[to]
            vals = [r["race_tries"][rn] for r in runs if rn in r["race_tries"]]
            if vals:
                reps = sum(v - 1 for v in vals)
                first_try = sum(v == 1 for v in vals)
                four_plus = sum(v >= 4 for v in vals)
                print(f"  {rn:18s}->{to:8s}: 1st-try {fmt_rate(first_try, len(vals)):30s} med={statistics.median(vals):.1f}, mean={statistics.mean(vals):.2f}, max={max(vals)}, 4+tries={four_plus}, repeats={reps}")
        print("Medium map attempts (won / tried):")
        for m in journey.ORDER:
            tried = [d for d in raws if m in (d.get("medium_tries") or {})]
            if tried:
                won_vals = [d["medium_tries"][m] for d in tried if d["medium_tries"][m] is not None]
                all_vals = [r["med_tries"][m] for r in runs if m in r["med_tries"]]
                w_str = f"med_tries_if_won={statistics.median(won_vals):.1f}" if won_vals else "none won"
                print(f"  {m:10s}: won {fmt_rate(len(won_vals), len(tried)):30s}  {w_str}  mean_att={statistics.mean(all_vals):.2f}")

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
                print(f"  Rank #{rank+1} per save: {fmt_stat(vals)} (n={len(vals)})")
        flat_all = sorted([(dur, r["seed"], a, b) for r in runs for dur, a, b in r["dry_all"]], reverse=True)
        for dur, sd, a, b in flat_all[:8]:
            print(f"    {dur:5.1f}m  seed={sd}  {a} .. {b}")

        print("Longest dry stretches (no concrete unlock: map/tower/spot/driver/hat):")
        for rank in range(3):
            vals = [r["dry_unlock"][rank][0] for r in runs if len(r["dry_unlock"]) > rank]
            if vals:
                print(f"  Rank #{rank+1} per save: {fmt_stat(vals)} (n={len(vals)})")
        flat_u = sorted([(dur, r["seed"], a, b) for r in runs for dur, a, b in r["dry_unlock"]], reverse=True)
        for dur, sd, a, b in flat_u[:8]:
            print(f"    {dur:5.1f}m  seed={sd}  {a} .. {b}")

        print("\nDriver challenge progress (median across saves, incl. locked):")
        for d in tables["drivers"]:
            cvals = [float((raw.get("final_challenges") or {}).get(d, 0.0)) for raw in raws]
            need = next((float(r["Amount"]) for r in tables["unlocks"] if r["Kind"] == "Driver" and r["Unlocks"] == d), 0.0)
            unlocked = sum(f"driver:{d}" in r["first_seen"] for r in runs)
            print(f"  {d:20s}: unlocked {unlocked:2d}/{n:2d} | med={statistics.median(cvals):6.1f} / {need:6.1f} (max={max(cvals):.1f})")

        sec_counts = Counter()
        for raw in raws:
            u = raw.get("final_unlocked") or {}
            if "Gnorman" in u.get("towers", []):
                sec_counts["Gnorman"] += 1
            for cw in ("CartWheel_01", "CartWheel_02", "CartWheel_03", "CartWheel_04", "ShoppingCart"):
                if cw in u.get("cars", []):
                    sec_counts[cw] += 1
        print("Secret unlocks:", dict(sec_counts) if sec_counts else "none (0)")

        dupes = [(r["seed"], r["dupes"]) for r in runs if r["dupes"]]
        dis = [(r["seed"], r["disappeared"]) for r in runs if r["disappeared"]]
        wrongs = [(r["seed"], r["wrong"]) for r in runs if r["wrong"]]
        print(f"Duplicate paid.opened entries: {len(dupes)}/{n}" + (f" e.g. {dupes[:3]}" if dupes else ""))
        print(f"Disappeared unlocks: {len(dis)}/{n}" + (f" e.g. {dis[:3]}" if dis else ""))
        print(f"Journey invariant errors (excl. stuck): {sum(1 for _, w in wrongs if any('wasn\'t won' not in x for x in w))}/{n}")


def all_study_jobs():
    """Canonical 50-save study queue (20 beginner, 20 average, 10 good) with disjoint 1000-spaced seeds,
    interleaved 2 beginner + 2 average + 1 good per block of 5 so partial runs stay balanced."""
    beg = [("beginner", 1000 * i) for i in range(1, 21)]
    avg = [("average", 20000 + 1000 * i) for i in range(1, 21)]
    good = [("good", 40000 + 1000 * i) for i in range(1, 11)]
    out = []
    for k in range(10):
        out.append(beg[2 * k])
        out.append(beg[2 * k + 1])
        out.append(avg[2 * k])
        out.append(avg[2 * k + 1])
        out.append(good[k])
    return out


def cmd_run(args):
    harness.build(quiet=True)
    maps_dir = harness.maps()
    missing = [m for m in journey.ORDER + list(journey.RACE_TO.values()) if not (maps_dir / f"{m}.bin").exists()]
    if missing:
        sys.exit(f"Missing map bins in {maps_dir}: {', '.join(missing)}")
    pairs = []
    if args.all:
        pairs = all_study_jobs()
    elif args.jobs:
        for item in args.jobs.split(","):
            item = item.strip()
            if not item:
                continue
            pl, sd = item.split(":", 1)
            pairs.append((pl.strip(), int(sd.strip())))
    else:
        if not args.player or not args.seeds:
            sys.exit("Pass --all, --jobs player:seed,..., or both --player and --seeds")
        pairs = [(args.player, int(x)) for x in args.seeds.split(",") if x.strip()]

    cached = sum(1 for pl, sd in pairs if (OUT_DIR / f"{pl}_{sd}.json").exists())
    todo = [(pl, sd) for pl, sd in pairs if not (OUT_DIR / f"{pl}_{sd}.json").exists()]
    # Always resume already-started checkpoints before starting fresh seeds.
    todo.sort(key=lambda item: 0 if (harness.RUNS / "journey-study" / f"{item[0]}_{item[1]}" / "checkpoint.json").exists() else 1)
    if not todo:
        print(f"All {len(pairs)} journeys are already cached in {OUT_DIR}", flush=True)
        return

    t0 = time.time()
    deadline = (t0 + args.max_wall) if args.max_wall and args.max_wall > 0 else None
    print(f"Running up to {len(todo)} remaining journeys ({cached}/{len(pairs)} cached; first 8: {todo[:8]}) "
          f"(tries={args.tries}, race_tries={args.race_tries}, medium={args.medium}, shop={args.shop}, "
          f"max_wall={args.max_wall}s, maps={maps_dir}, workers={args.workers})", flush=True)
    counts = Counter()
    with concurrent.futures.ProcessPoolExecutor(max_workers=args.workers) as pool:
        futs = [pool.submit(run_one, pl, sd, args.tries, args.race_tries, args.medium, args.shop, str(maps_dir), deadline) for pl, sd in todo]
        for fut in concurrent.futures.as_completed(futs):
            res = fut.result()
            counts[res["status"]] += 1
            if res["status"] != "deferred":
                print("DONE:", json.dumps(res), flush=True)
    done_now = sum(1 for pl, sd in pairs if (OUT_DIR / f"{pl}_{sd}.json").exists())
    print(f"Batch finished in {time.time() - t0:.1f}s | status={dict(counts)} | total_cached={done_now}/{len(pairs)}", flush=True)


def main():
    p = argparse.ArgumentParser()
    sub = p.add_subparsers(dest="cmd", required=True)
    r = sub.add_parser("run")
    r.add_argument("--all", action="store_true", help="Run the canonical 50-save study (20 beginner, 20 average, 10 good)")
    r.add_argument("--player", choices=["beginner", "average", "average-four", "good"])
    r.add_argument("--seeds", help="Comma-separated starting seeds (space by 1000 so runs never overlap)")
    r.add_argument("--jobs", help="Comma-separated player:seed pairs (e.g. beginner:1000,average:21000,good:41000)")
    r.add_argument("--tries", type=int, default=6)
    r.add_argument("--race-tries", type=int, default=12)
    r.add_argument("--medium", type=int, default=1)
    r.add_argument("--shop", default="upgrades", choices=["upgrades", "cars", "nothing"])
    r.add_argument("--max-wall", type=int, default=420, help="Shared batch pause deadline in seconds (0 = unlimited)")
    r.add_argument("--workers", type=int, default=4)
    sub.add_parser("report")
    args = p.parse_args()
    if args.cmd == "run":
        cmd_run(args)
    else:
        cmd_report(args)


if __name__ == "__main__":
    main()
