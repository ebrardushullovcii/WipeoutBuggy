#!/usr/bin/env python3
"""Fairness audit runner and summarizer for Wipeout Buggy races.

Runs batches of simulated races via harness/build/play, extracts compact JSONL
records (preserving per-racer troubles, stuck/falls/wipeouts/cuts, 1s circling
checks, checkpoints at 10%..95%, rival waiting speeds, and item variants), and
summarizes paired comparisons with 95% confidence margins.
"""
import argparse, csv, json, math, os, re, shutil, statistics, subprocess, sys, tempfile
from collections import Counter, defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parent
PLAY = HERE / "build" / "play"

TRACKS = [
    "SaltRush",
    "PipeDream",
    "DownTheDrain",
    "AbandonShip",
    "ShortCut",
    "FinalBoardingCall",
    "BlackRun",
]

CARS = [
    "Buggy",
    "Motorcycle",
    "MonsterTruck",
    "TowTruck",
    "IceCreamTruck",
    "Lawnmower",
    "BumperCar",
    "SwanBoat",
    "Dragster",
    "StretchLimo",
    "SnowCat",
    "PopcornHarvester",
    "RunawayPiano",
    "LostLuggage",
    "FlyingSaucer",
    "ShoppingCart",
]

CHECKPOINTS = [0.10, 0.20, 0.33, 0.50, 0.67, 0.80, 0.90, 0.95]


def make_variant_repo(variant: str) -> tuple[Path, list[str], Path | None]:
    """Return (repo_path, extra_switches, temp_dir_to_clean)."""
    if variant == "base":
        return REPO, [], None
    if variant.startswith("crash_"):
        pct = int(variant.split("_", 1)[1]) / 100.0
        return REPO, [f"-RaceCrashAt={pct:.2f}"], None
    if variant.startswith("stand_"):
        pct = int(variant.split("_", 1)[1]) / 100.0
        return REPO, [f"-RaceStandAt={pct:.2f}:25"], None
    if variant == "no_boost":
        return REPO, ["-RaceNoBoost"], None
    if variant == "full_boost":
        return REPO, ["-RaceFullBoost"], None

    # Data-table variant (race_items.csv or race_rules.csv) in a lightweight symlinked repo root.
    tmp = Path(tempfile.mkdtemp(prefix=f"race-var-{variant}-"))
    for entry in REPO.iterdir():
        if entry.name == "data":
            continue
        os.symlink(entry, tmp / entry.name)
    data_dst = tmp / "data"
    data_dst.mkdir()
    for f in (REPO / "data").iterdir():
        if f.name in ("race_items.csv", "race_rules.csv"):
            shutil.copy2(f, data_dst / f.name)
        else:
            os.symlink(f, data_dst / f.name)

    items_path = data_dst / "race_items.csv"
    with items_path.open("r", encoding="utf-8", newline="") as fh:
        rows = list(csv.DictReader(fh))
        fields = list(rows[0].keys())
    names = {r["Name"] for r in rows}

    if variant == "no_items":
        for r in rows:
            r["FrontWeight"] = "0"
            r["MiddleWeight"] = "0"
            r["BackWeight"] = "0"
            if r["Name"] == "Banana":
                r["Damage"] = "0"
                r["SpinSeconds"] = "0"
                r["Radius"] = "0"
                r["Seconds"] = "0.01"
    elif variant.startswith("no_") and variant[3:] in names:
        drop = variant[3:]
        for r in rows:
            if r["Name"] == drop:
                r["FrontWeight"] = "0"
                r["MiddleWeight"] = "0"
                r["BackWeight"] = "0"
    elif variant.startswith("only_") and variant[5:] in names:
        keep = variant[5:]
        for r in rows:
            if r["Name"] == keep:
                r["FrontWeight"] = "1"
                r["MiddleWeight"] = "1"
                r["BackWeight"] = "1"
            else:
                r["FrontWeight"] = "0"
                r["MiddleWeight"] = "0"
                r["BackWeight"] = "0"
    elif variant == "no_boxes":
        rules_path = data_dst / "race_rules.csv"
        with rules_path.open("r", encoding="utf-8", newline="") as fh:
            rrows = list(csv.DictReader(fh))
            rfields = list(rrows[0].keys())
        for r in rrows:
            if r["Name"] == "BoxSeconds":
                r["Value"] = "99999"
        with rules_path.open("w", encoding="utf-8", newline="") as fh:
            w = csv.DictWriter(fh, fieldnames=rfields)
            w.writeheader()
            w.writerows(rrows)
    else:
        shutil.rmtree(tmp, ignore_errors=True)
        raise ValueError(f"Unknown variant: {variant}")

    with items_path.open("w", encoding="utf-8", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=fields)
        w.writeheader()
        w.writerows(rows)
    return tmp, [], tmp


def spearman(ranks_a: list[int], ranks_b: list[int]) -> float:
    n = len(ranks_a)
    if n < 2:
        return 0.0
    d2 = sum((a - b) ** 2 for a, b in zip(ranks_a, ranks_b))
    return round(1.0 - (6.0 * d2) / (n * (n * n - 1)), 4)


def extract_row(track: str, car: str, player: str, variant: str, seed: int, race: dict, watch: dict) -> dict:
    length = float(watch.get("length", 0.0))
    racers = race["racers"]
    by_name = {r["name"]: r for r in racers}
    me = by_name["You"]
    winner_name = racers[0]["name"] if racers and racers[0]["time"] > 0 else ""

    who = watch.get("who", [])
    at_rows = watch.get("at", [])

    # Checkpoint analysis (first second when leader reaches f * length)
    checkpoints = {}
    if who and at_rows and length > 0:
        me_idx = who.index("You") if "You" in who else -1
        final_place = {r["name"]: r["place"] for r in racers}
        cp_i = 0
        for row in at_rows:
            if cp_i >= len(CHECKPOINTS):
                break
            vals = row[1:]
            lead_s = max(vals)
            while cp_i < len(CHECKPOINTS) and lead_s >= CHECKPOINTS[cp_i] * length:
                f = CHECKPOINTS[cp_i]
                order = sorted(range(len(who)), key=lambda i: -vals[i])
                lead_name = who[order[0]]
                place_at = {who[idx]: rank + 1 for rank, idx in enumerate(order)}
                p_place = place_at.get("You", 0)
                p_gap = round(lead_s - vals[me_idx], 1) if me_idx >= 0 else 0.0
                # If player is leading, gap to 2nd as negative
                if p_place == 1 and len(order) > 1:
                    p_gap = round(vals[order[1]] - vals[me_idx], 1)
                ra = [place_at[n] for n in who if n in final_place]
                rb = [final_place[n] for n in who if n in final_place]
                checkpoints[f"{int(round(f * 100))}"] = {
                    "t": round(row[0], 1),
                    "leader": lead_name,
                    "leader_won": lead_name == winner_name,
                    "p_place": p_place,
                    "p_gap": p_gap,
                    "rho": spearman(ra, rb),
                }
                cp_i += 1

    # Detect circling / stalling per rival from 1-second S trace in watch.at
    # Circle/stall: moving < 25 m forward over 10 s while 10 < S < length - 20, or backwards > 15 m without reset.
    rival_stalls = []
    if who and at_rows and length > 0:
        for i, name in enumerate(who):
            if name == "You":
                continue
            rinfo = by_name.get(name, {})
            finish_t = rinfo.get("time", 0.0) or 1e9
            series = [(row[0], row[1 + i]) for row in at_rows if row[0] >= 5.0 and row[0] <= finish_t and 10.0 < row[1 + i] < length - 20.0]
            # Check 10-second windows with < 20 m net progress (and non-zero stuck/circle behavior)
            n = len(series)
            j = 0
            while j < n:
                t0, s0 = series[j]
                # Find sample ~10s later
                k = j
                while k < n and series[k][0] - t0 < 10.0:
                    k += 1
                if k < n and series[k][0] - t0 <= 12.5:
                    t1, s1 = series[k]
                    ds = s1 - s0
                    if ds < 20.0:
                        # Extend stall until moving > 5 m/s again
                        end = k
                        while end + 1 < n and (series[end + 1][1] - series[end][1]) < 5.0 and (series[end + 1][0] - series[end][0]) <= 2.5:
                            end += 1
                        s_vals = [x[1] for x in series[j : end + 1]]
                        # Count reversals (circling / oscillating)
                        back_m = sum(max(0.0, s_vals[m] - s_vals[m + 1]) for m in range(len(s_vals) - 1))
                        rival_stalls.append({
                            "rival": name,
                            "t0": round(t0, 1),
                            "dur": round(series[end][0] - t0, 1),
                            "s0": round(s0, 1),
                            "s1": round(series[end][1], 1),
                            "back_m": round(back_m, 1),
                        })
                        j = end + 1
                        continue
                j += 1

    # Player crawl >= 8s count
    crawls = 0
    crawl_max = 0.0
    slow = [x for x in watch.get("slow", []) if x[17] < 0]  # shortcuts through the corn are slow on purpose
    start = 0
    for i in range(1, len(slow) + 1) if slow else ():
        if i == len(slow) or slow[i][0] - slow[i - 1][0] > 1.2:
            dur = slow[i - 1][0] - slow[start][0]
            if dur >= 8.0:
                crawls += 1
                crawl_max = max(crawl_max, dur)
            start = i

    inside_4 = sum(1 for o in watch.get("inside", []) if o[3] >= 4.0)

    rivals_out = []
    for r in racers:
        if r["name"] == "You":
            continue
        rivals_out.append({
            "name": r["name"],
            "place": r["place"],
            "time": r["time"],
            "reached": r.get("reached", 0.0),
            "falls": r["falls"],
            "stuck": r["stuck"],
            "wipeouts": r["wipeouts"],
            "cuts": r.get("cuts", 0),
            "hits": r.get("hits", 0),
            "taken": r.get("taken", 0),
            "rammed": r.get("rammed", 0),
            "troubles": r["troubles"],
        })

    return {
        "track": track,
        "car": car,
        "player": player,
        "variant": variant,
        "seed": seed,
        "ok": True,
        "length": round(length, 1),
        "top_kmh": round(watch.get("top", 0.0) * 3.6, 1),
        "boost_kmh": round(watch.get("boost_top", 0.0) * 3.6, 1),
        "won": me["place"] == 1 and me["time"] > 0,
        "place": me["place"],
        "time": me["time"],
        "reached": me.get("reached", 0.0),
        "never_arrives": me["time"] <= 0,
        "falls": me["falls"],
        "stuck": me["stuck"],
        "wipeouts": me["wipeouts"],
        "cuts": me.get("cuts", 0),
        "hits": me.get("hits", 0),
        "taken": me.get("taken", 0),
        "rammed": me.get("rammed", 0),
        "troubles": me["troubles"],
        "crawls": crawls,
        "crawl_max": round(crawl_max, 1),
        "inside_4": inside_4,
        "missed_plane": bool(watch.get("missed_end")),
        "lead_changes": race.get("lead_changes", 0),
        "company": race.get("company", 0.0),
        "speed_ahead": race.get("speed_ahead", 0.0),
        "speed_ahead_most": race.get("speed_ahead_most", 0.0),
        "speed_behind": race.get("speed_behind", 0.0),
        "clean_ahead": race.get("clean_ahead", 0.0),
        "clean_chaser": race.get("clean_chaser", 0.0),
        "usual": race.get("usual", 0.0),
        "taken_out": race.get("taken_out", 0),
        "winner": winner_name,
        "cp": checkpoints,
        "rivals": rivals_out,
        "rival_stalls": rival_stalls,
    }


def load_existing(path: Path) -> set[tuple]:
    seen = set()
    if not path.exists():
        return seen
    with path.open("r", encoding="utf-8") as fh:
        for line in fh:
            if not line.strip():
                continue
            r = json.loads(line)
            if not r.get("ok"):
                continue  # broke off, so it gets another try
            seen.add((r["track"], r["car"], r["player"], r["variant"], int(r["seed"])))
    return seen


def run_batch(maps: Path, out: Path, track: str, car: str, player: str, variant: str, seeds: list[int], jobs: int):
    seen = load_existing(out)
    todo = [s for s in seeds if (track, car, player, variant, s) not in seen]
    if not todo:
        print(f"SKIP {track} {car} {player} {variant}: all {len(seeds)} seeds already in {out.name}")
        return
    repo_path, extra, tmp_repo = make_variant_repo(variant)
    work = Path(tempfile.mkdtemp(prefix=f"race-run-{track}-"))
    try:
        switches = ["-RaceTest=1", f"-RacePlayer={player}", f"-RaceGarage={car}", "-RaceTag=race", *extra]
        env = {
            **os.environ,
            "HARNESS_SAVED": str(work),
            "HARNESS_SECONDS": "600",
            "HARNESS_LOG": "1",
            "HARNESS_WATCH": "1",
            "HARNESS_SEEDS": " ".join(str(s) for s in todo),
            "HARNESS_AT_ONCE": str(jobs),
        }
        p = subprocess.run([str(PLAY), str(repo_path), str(maps), track, *switches], capture_output=True, text=True, env=env)
        out.parent.mkdir(parents=True, exist_ok=True)
        ok_n = 0
        rows_out = []
        for s in todo:
            there = work / str(s)
            race_f, watch_f = there / "RaceTests" / "race.json", there / "watch.json"
            if race_f.exists() and watch_f.exists():
                race_doc = json.loads(race_f.read_text(encoding="utf-8"))["races"][0]
                watch_doc = json.loads(watch_f.read_text(encoding="utf-8"))
                rows_out.append(extract_row(track, car, player, variant, s, race_doc, watch_doc))
                ok_n += 1
            else:
                said_f = there / "stderr.txt"
                why = (said_f.read_text(encoding="utf-8", errors="replace") if said_f.exists() else p.stderr)[-400:]
                rows_out.append({
                    "track": track, "car": car, "player": player, "variant": variant, "seed": s,
                    "ok": False, "why": why,
                })
        with out.open("a", encoding="utf-8") as fh:
            for r in rows_out:
                fh.write(json.dumps(r) + "\n")
        won_n = sum(1 for r in rows_out if r.get("ok") and r.get("won"))
        print(f"DONE {track} {car} {player} {variant}: {ok_n}/{len(todo)} ok, won {won_n}/{max(ok_n,1)} ({100.0*won_n/max(ok_n,1):.1f}%)")
    finally:
        shutil.rmtree(work, ignore_errors=True)
        if tmp_repo:
            shutil.rmtree(tmp_repo, ignore_errors=True)


def ci95(p: float, n: int) -> float:
    return 1.96 * math.sqrt(max(p * (1.0 - p), 0.0) / max(n, 1)) * 100.0


def cmd_run(args):
    maps = Path(args.maps)
    out = Path(args.out)
    seeds = list(range(args.first, args.first + args.races))
    tracks = TRACKS if args.tracks == ["all"] else args.tracks
    cars = [f"{c}:{st}" for c in CARS for st in ("new", "full")] if args.cars == ["all"] else args.cars
    players = args.players
    variants = args.variants
    for t in tracks:
        for v in variants:
            for pl in players:
                for c in cars:
                    run_batch(maps, out, t, c, pl, v, seeds, args.jobs)


def cmd_summarize(args):
    rows = []
    for p in args.files:
        with open(p, "r", encoding="utf-8") as fh:
            for line in fh:
                if line.strip():
                    rows.append(json.loads(line))
    ok = [r for r in rows if r.get("ok")]
    bad = [r for r in rows if not r.get("ok")]
    print(f"Total rows: {len(rows)} ({len(ok)} ok, {len(bad)} failed)")

    if args.mode in ("all", "tracks"):
        print("\n## Per-track summary")
        groups = defaultdict(list)
        for r in ok:
            groups[(r["track"], r["car"], r["player"], r["variant"])].append(r)
        print("| Track | Car | Player | Variant | N | Won% (±95%) | Place | MedTime | Falls | Stuck | Wipes | Cuts | LeadChg | Comp | SpdAhead | CleanAhd | SpdBhd | CleanChs | RivalStuck/r | RivalFalls/r |")
        print("|---|---|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|")
        for key in sorted(groups.keys(), key=lambda k: (TRACKS.index(k[0]) if k[0] in TRACKS else 99, k[3], k[1], k[2])):
            g = groups[key]
            n = len(g)
            w = sum(x["won"] for x in g) / n
            times = [x["time"] for x in g if x["time"] > 0]
            mt = statistics.median(times) if times else 0.0
            rstuck = sum(sum(rv["stuck"] for rv in x["rivals"]) for x in g) / n
            rfalls = sum(sum(rv["falls"] for rv in x["rivals"]) for x in g) / n
            print(
                f"| {key[0]} | {key[1]} | {key[2]} | {key[3]} | {n} | {w*100:.1f}% (±{ci95(w,n):.1f}) | "
                f"{sum(x['place'] for x in g)/n:.2f} | {mt:.1f}s | {sum(x['falls'] for x in g)/n:.2f} | "
                f"{sum(x['stuck'] for x in g)/n:.2f} | {sum(x['wipeouts'] for x in g)/n:.2f} | "
                f"{sum(x['cuts'] for x in g)/n:.2f} | {sum(x['lead_changes'] for x in g)/n:.1f} | "
                f"{sum(x['company'] for x in g)/n:.2f} | {sum(x['speed_ahead'] for x in g)/n:.2f} | "
                f"{sum(x['clean_ahead'] for x in g)/n:.2f} | {sum(x['speed_behind'] for x in g)/n:.2f} | "
                f"{sum(x['clean_chaser'] for x in g)/n:.2f} | {rstuck:.2f} | {rfalls:.2f} |"
            )

    if args.mode in ("all", "cars"):
        print("\n## Per-car summary (pooled across tracks)")
        print("The robot never uses a car's own trick, so this can't say which car is the best. New against full of the same car is fair.\n")
        groups = defaultdict(list)
        for r in ok:
            if r["variant"] == "base":
                groups[(r["car"], r["player"])].append(r)
        print("| Car | Player | N | Tracks | Top/Boost km/h | Won% (±95%) | Place | MedTime | Falls | Stuck | Wipes | Crawls% | DNF% |")
        print("|---|---|---:|---:|---|---:|---:|---:|---:|---:|---:|---:|---:|")
        for key in sorted(groups.keys(), key=lambda k: (-sum(x["won"] for x in groups[k]) / len(groups[k]), k[0])):
            g = groups[key]
            n = len(g)
            w = sum(x["won"] for x in g) / n
            times = [x["time"] for x in g if x["time"] > 0]
            mt = statistics.median(times) if times else 0.0
            ntracks = len({x["track"] for x in g})
            top = statistics.median([x["top_kmh"] for x in g])
            btop = statistics.median([x["boost_kmh"] for x in g])
            print(
                f"| {key[0]} | {key[1]} | {n} | {ntracks} | {top:.0f}/{btop:.0f} | {w*100:.1f}% (±{ci95(w,n):.1f}) | "
                f"{sum(x['place'] for x in g)/n:.2f} | {mt:.1f}s | {sum(x['falls'] for x in g)/n:.2f} | "
                f"{sum(x['stuck'] for x in g)/n:.2f} | {sum(x['wipeouts'] for x in g)/n:.2f} | "
                f"{100.0*sum(x['crawls']>0 for x in g)/n:.1f}% | {100.0*sum(x['never_arrives'] for x in g)/n:.1f}% |"
            )

    if args.mode in ("all", "decided"):
        print("\n## When races are decided (base variant)")
        groups = defaultdict(list)
        for r in ok:
            if r["variant"] == "base":
                groups[(r["track"], r["player"])].append(r)
        print("| Track | Player | N | LeadWon@10% | LeadWon@33% | LeadWon@67% | LeadWon@80% | LeadWon@90% | LeadWon@95% | P(YouWin\\|1st@10%) | P(YouWin\\|1st@67%) | rho@10% | rho@67% | rho@90% |")
        print("|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|")
        for key in sorted(groups.keys(), key=lambda k: (TRACKS.index(k[0]) if k[0] in TRACKS else 99, k[1])):
            g = groups[key]
            n = len(g)
            def lw(k):
                vals = [x["cp"][k]["leader_won"] for x in g if k in x.get("cp", {})]
                return f"{100.0*sum(vals)/len(vals):.1f}%" if vals else "-"
            def pwin_if_1st(k):
                sub = [x["won"] for x in g if k in x.get("cp", {}) and x["cp"][k]["p_place"] == 1]
                return f"{100.0*sum(sub)/len(sub):.1f}% ({len(sub)})" if sub else "-"
            def rho(k):
                vals = [x["cp"][k]["rho"] for x in g if k in x.get("cp", {})]
                return f"{sum(vals)/len(vals):.2f}" if vals else "-"
            print(f"| {key[0]} | {key[1]} | {n} | {lw('10')} | {lw('33')} | {lw('67')} | {lw('80')} | {lw('90')} | {lw('95')} | {pwin_if_1st('10')} | {pwin_if_1st('67')} | {rho('10')} | {rho('67')} | {rho('90')} |")

    if args.mode in ("all", "rivals"):
        print("\n## Stuck, falling, DNF, and circling rivals")
        stuck_spots = defaultdict(list)
        fall_spots = defaultdict(list)
        dnf_events = []
        stall_spots = defaultdict(list)
        by_rival = defaultdict(lambda: Counter())
        for r in ok:
            for rv in r["rivals"]:
                c = by_rival[rv["name"]]
                c["races"] += 1
                c["won"] += int(rv["place"] == 1 and rv["time"] > 0)
                c["stuck"] += rv["stuck"]
                c["falls"] += rv["falls"]
                c["wipeouts"] += rv["wipeouts"]
                c["dnf"] += int(rv["time"] <= 0 and (r["length"] - rv["reached"]) > 300.0)
                if rv["time"] <= 0 and (r["length"] - rv["reached"]) > 300.0:
                    dnf_events.append((r["track"], round(rv["reached"]), rv["name"], r["seed"], r["car"], r["player"], rv["troubles"]))
                for tr in rv["troubles"]:
                    m = re.match(r"(.+?) at ([0-9.]+)", tr)
                    if not m:
                        continue
                    what, s_m = m.group(1), float(m.group(2))
                    bucket = round(s_m / 25.0) * 25
                    rec = (r["seed"], round(s_m, 1), rv["name"], r["car"], r["player"], r["variant"])
                    if "stuck" in what:
                        stuck_spots[(r["track"], bucket)].append(rec)
                    else:
                        fall_spots[(r["track"], what, bucket)].append(rec)
            for st in r.get("rival_stalls", []):
                bucket = round(st["s0"] / 25.0) * 25
                stall_spots[(r["track"], bucket)].append((r["seed"], st["s0"], st["dur"], st["back_m"], st["rival"], r["car"], r["player"]))
        print("\n### Per-rival totals")
        print("| Rival | Starts | Wins | Stuck | Falls | Wipeouts | DNF |")
        print("|---|---:|---:|---:|---:|---:|---:|")
        for name, c in sorted(by_rival.items()):
            print(f"| {name} | {c['races']} | {c['won']} ({100*c['won']/max(c['races'],1):.1f}%) | {c['stuck']} | {c['falls']} | {c['wipeouts']} | {c['dnf']} |")
        print("\n### Top rival stuck spots (25 m bins, with example seed)")
        print("| Track | Bin (m) | Count | Example (seed, exact m, rival, car, player) |")
        print("|---|---:|---:|---|")
        for (tr, b), items in sorted(stuck_spots.items(), key=lambda kv: -len(kv[1]))[:40]:
            ex = items[0]
            print(f"| {tr} | {b} | {len(items)} | seed {ex[0]} at {ex[1]} m ({ex[2]}, {ex[3]}, {ex[4]}) |")
        print("\n### Top rival fall / off-course / missed-jump spots (25 m bins)")
        print("| Track | Cause | Bin (m) | Count | Example |")
        print("|---|---|---:|---:|---|")
        for (tr, what, b), items in sorted(fall_spots.items(), key=lambda kv: -len(kv[1]))[:30]:
            ex = items[0]
            print(f"| {tr} | {what} | {b} | {len(items)} | seed {ex[0]} at {ex[1]} m ({ex[2]}, {ex[3]}, {ex[4]}) |")
        print("\n### Top rival stall / circling stretches (>=10s <20m progress, 25 m bins)")
        print("| Track | Bin (m) | Count | Max dur (s) | Backtracks (>15m) | Example |")
        print("|---|---:|---:|---:|---:|---|")
        for (tr, b), items in sorted(stall_spots.items(), key=lambda kv: -len(kv[1]))[:30]:
            ex = max(items, key=lambda x: x[2])
            bt = sum(1 for x in items if x[3] > 15.0)
            print(f"| {tr} | {b} | {len(items)} | {ex[2]} | {bt} | seed {ex[0]} at {ex[1]} m ({ex[4]}, dur {ex[2]}s, back {ex[3]}m) |")
        print(f"\n### Rival DNF count: {len(dnf_events)}")
        by_dnf = Counter((e[0], round(e[1] / 50) * 50) for e in dnf_events)
        for (tr, b), cnt in by_dnf.most_common(15):
            ex = next(e for e in dnf_events if e[0] == tr and round(e[1] / 50) * 50 == b)
            print(f"- {tr} near {b} m: {cnt} DNFs (e.g. seed {ex[3]}, {ex[2]} stopped at {ex[1]} m, {ex[4]}, {ex[5]})")

    if args.mode in ("all", "paired"):
        print("\n## Paired variant comparisons vs base (same track, car, player, seed)")
        by_key = {}
        variants = set()
        for r in ok:
            by_key[(r["track"], r["car"], r["player"], r["seed"], r["variant"])] = r
            if r["variant"] != "base":
                variants.add(r["variant"])
        print("| Variant | Paired N | Base Won% | Var Won% | Delta pp (±95% paired) | Base Place | Var Place | Base Wipes | Var Wipes | Base LeadChg | Var LeadChg |")
        print("|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|")
        for v in sorted(variants):
            pairs = []
            for (tr, car, pl, sd, var), vr in by_key.items():
                if var != v:
                    continue
                br = by_key.get((tr, car, pl, sd, "base"))
                if br:
                    pairs.append((br, vr))
            if not pairs:
                continue
            n = len(pairs)
            diffs = [int(vr["won"]) - int(br["won"]) for br, vr in pairs]
            mean_d = sum(diffs) / n
            var_d = sum((d - mean_d) ** 2 for d in diffs) / max(n - 1, 1)
            se_d = math.sqrt(var_d / n) * 1.96 * 100.0
            bw = 100.0 * sum(br["won"] for br, _ in pairs) / n
            vw = 100.0 * sum(vr["won"] for _, vr in pairs) / n
            print(
                f"| {v} | {n} | {bw:.1f}% | {vw:.1f}% | {mean_d*100:+.1f} (±{se_d:.1f}) | "
                f"{sum(br['place'] for br, _ in pairs)/n:.2f} | {sum(vr['place'] for _, vr in pairs)/n:.2f} | "
                f"{sum(br['wipeouts'] for br, _ in pairs)/n:.2f} | {sum(vr['wipeouts'] for _, vr in pairs)/n:.2f} | "
                f"{sum(br['lead_changes'] for br, _ in pairs)/n:.1f} | {sum(vr['lead_changes'] for _, vr in pairs)/n:.1f} |"
            )


def main():
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    r = sub.add_parser("run")
    r.add_argument("--maps", required=True)
    r.add_argument("--out", required=True)
    r.add_argument("--tracks", nargs="+", default=["all"])
    r.add_argument("--cars", nargs="+", default=["Buggy:new", "Buggy:full"])
    r.add_argument("--players", nargs="+", default=["average"])
    r.add_argument("--variants", nargs="+", default=["base"])
    r.add_argument("--first", type=int, default=1)
    r.add_argument("--races", type=int, default=200)
    r.add_argument("--jobs", type=int, default=os.cpu_count() or 4)
    s = sub.add_parser("summarize")
    s.add_argument("files", nargs="+")
    s.add_argument("--mode", default="all", choices=["all", "tracks", "cars", "decided", "rivals", "paired"])
    args = ap.parse_args()
    if args.cmd == "run":
        cmd_run(args)
    else:
        cmd_summarize(args)


if __name__ == "__main__":
    main()
