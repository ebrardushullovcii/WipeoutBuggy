#!/usr/bin/env python3
"""Runs play jobaudit across routes and prints summary tables for jobs, exit perks, sight prizes, and land events."""
import collections, json, os, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)
PLAY = os.path.join(HERE, "build", "play")

ROUTES = ["CoastRoad", "RedDust", "Sluice", "Harvest", "Cruise", "LastCall", "SnowChains", "MoonShot", "WorldTour"]


def run_batch(driver="player", seeds_per_route=2, level="Medium", seconds="1260", out_jsonl="/tmp/job10-audit.jsonl"):
    import concurrent.futures
    existing = []
    have_routes = collections.Counter()
    if os.path.exists(out_jsonl):
        with open(out_jsonl) as f:
            for line in f:
                if line.startswith("{"):
                    row = json.loads(line)
                    existing.append(row)
                    have_routes[row["route"]] += 1
    todo = [r for r in ROUTES if have_routes[r] < seeds_per_route]
    if not todo:
        return existing

    def run_route(route):
        env = {
            **os.environ,
            "TRIP_ROUTE": route,
            "TRIP_LEVEL": level,
            "HARNESS_AT_ONCE": "1",
        }
        proc = subprocess.run(
            [PLAY, "jobaudit", REPO, driver, str(seeds_per_route), str(seconds)],
            env=env,
            stdout=subprocess.PIPE,
            stderr=subprocess.DEVNULL,
            text=True,
            check=True,
        )
        return [line for line in proc.stdout.splitlines() if line.startswith("{")]

    rows = list(existing)
    workers = min(len(todo), os.cpu_count() or 4)
    with open(out_jsonl, "a") as out, concurrent.futures.ThreadPoolExecutor(max_workers=workers) as pool:
        futs = [pool.submit(run_route, r) for r in todo]
        for fut in concurrent.futures.as_completed(futs):
            for line in fut.result():
                out.write(line + "\n")
                rows.append(json.loads(line))
            out.flush()
    return rows


def summarize(rows):
    n = len(rows)
    total_sec = sum(r["seconds"] for r in rows)
    total_money = sum(r["money"] for r in rows)
    print(f"=== Trips: {n}, total time: {total_sec/60:.1f} min, wins: {sum(r['won'] for r in rows)}/{n}, avg trip money: {total_money/max(n,1):.1f} ===\n")

    # Land occupancy
    land_sec = collections.Counter()
    for r in rows:
        for k, v in r["landSec"].items():
            land_sec[k] += v
    print("Land minutes:", {k: round(v / 60, 1) for k, v in land_sec.most_common()})
    print()

    # 1. Jobs
    jobs = collections.defaultdict(lambda: {
        "kind": "", "prize": "", "offered": 0, "ignored": 0, "started": 0,
        "done": 0, "failed": 0, "left": 0, "big": 0,
        "dur": [], "prog": [], "xp": [], "lvlf": [], "hp": [], "money": [], "ch": 0, "gch": 0
    })
    for r in rows:
        for j in r["jobs"]:
            d = jobs[j["name"]]
            d["kind"] = j["kind"]
            d["prize"] = j["prize"]
            d["offered"] += 1
            if j["out"] == "ignored":
                d["ignored"] += 1
            else:
                d["started"] += 1
                if j["out"] == "done":
                    d["done"] += 1
                    d["dur"].append(j["dur"])
                    if j["big"]:
                        d["big"] += 1
                    if j["xp"] > 0:
                        d["xp"].append(j["xp"])
                    if j.get("xpNeed", 0) > 0 and j["prize"] == "Stars":
                        d["lvlf"].append(j["xp"] / j["xpNeed"])
                    if j["hp"] > 0:
                        d["hp"].append(j["hp"])
                    if j["prize"] == "Money":
                        d["money"].append(j["money"])
                    d["ch"] += j["ch"]
                    d["gch"] += j["gch"]
                elif j["out"] == "failed":
                    d["failed"] += 1
                    d["prog"].append(j["did"] / max(j["need"], 0.01))
                else:
                    d["left"] += 1
    print("## JOBS")
    print(f"{'Name':18s} {'Kind':8s} {'Prize':7s} {'Off':>4s} {'Ign':>4s} {'Strt':>4s} {'Done':>4s} {'Fail':>4s} {'Win%':>5s} {'AvgDur':>6s} {'Fail%':>5s} {'PayNote'}")
    for name, d in sorted(jobs.items(), key=lambda kv: (kv[1]["kind"], kv[0])):
        rate = 100 * d["done"] / max(d["started"], 1)
        dur = sum(d["dur"]) / max(len(d["dur"]), 1)
        fprog = 100 * sum(d["prog"]) / max(len(d["prog"]), 1)
        note = []
        if d["ch"] or d["gch"]:
            note.append(f"ch={d['ch']},gch={d['gch']}")
        if d["xp"]:
            s = f"xp={sum(d['xp'])/len(d['xp']):.0f}"
            if d["lvlf"]:
                s += f" ({100*sum(d['lvlf'])/len(d['lvlf']):.0f}%lvl)"
            note.append(s)
        if d["hp"]:
            note.append(f"hp={sum(d['hp'])/len(d['hp']):.0f}")
        if d["money"]:
            note.append(f"money={sum(d['money'])/len(d['money']):.1f}")
        print(f"{name:18s} {d['kind']:8s} {d['prize']:7s} {d['offered']:4d} {d['ignored']:4d} {d['started']:4d} {d['done']:4d} {d['failed']:4d} {rate:4.0f}% {dur:5.1f}s {fprog:4.0f}% {' '.join(note)}")
    print()

    # 2. Exit perks
    perks = collections.defaultdict(lambda: {"offered": 0, "taken": 0, "xp": [], "lvlf": [], "hp": [], "money": [], "ch": 0, "gch": 0})
    exits_opened = 0
    exits_taken = 0
    for r in rows:
        for e in r["exits"]:
            exits_opened += 1
            perks[e["perk"]]["offered"] += 1
            perks[e["otherPerk"]]["offered"] += 1
            if e["taken"]:
                exits_taken += 1
                p = perks[e["perk"]]
                p["taken"] += 1
                if e["xp"] > 0:
                    p["xp"].append(e["xp"])
                if e.get("xpNeed", 0) > 0 and e["perk"] == "Stars":
                    p["lvlf"].append(e["xp"] / e["xpNeed"])
                if e["hp"] > 0:
                    p["hp"].append(e["hp"])
                if e["perk"] == "Money":
                    p["money"].append(e["money"])
                p["ch"] += e["ch"]
                p["gch"] += e["gch"]
    c_sec = sum(r["crowdedSec"] for r in rows)
    c_xp = sum(r["crowdedXp"] for r in rows)
    n_sec = sum(r["normalSec"] for r in rows)
    n_xp = sum(r["normalXp"] for r in rows)
    print(f"## EXITS (opened={exits_opened}, taken={exits_taken}, skipped={exits_opened-exits_taken})")
    print(f"{'Perk':10s} {'Offered':>7s} {'Taken':>6s} {'Take%':>6s} {'PayNote'}")
    for k in ["Chest", "Repair", "Stars", "Money", "Crowded"]:
        p = perks[k]
        note = []
        if p["ch"] or p["gch"]:
            note.append(f"ch={p['ch']},gch={p['gch']}")
        if p["xp"]:
            s = f"avgXp={sum(p['xp'])/len(p['xp']):.0f}"
            if p["lvlf"]:
                s += f" ({100*sum(p['lvlf'])/len(p['lvlf']):.0f}%lvl)"
            note.append(s)
        if p["hp"]:
            note.append(f"avgHp={sum(p['hp'])/len(p['hp']):.0f}")
        if p["money"]:
            note.append(f"avgMoney={sum(p['money'])/len(p['money']):.1f}")
        if k == "Crowded" and c_sec > 0 and n_sec > 0:
            note.append(f"xp/min={c_xp/(c_sec/60):.1f} vs normal {n_xp/(n_sec/60):.1f}")
        print(f"{k:10s} {p['offered']:7d} {p['taken']:6d} {100*p['taken']/max(p['offered'],1):5.1f}% {' '.join(note)}")
    print()

    # 3. Sights
    seen_near = collections.Counter()
    sights = collections.defaultdict(lambda: {"entered": 0, "done": 0, "fix": 0, "hp": []})
    for r in rows:
        for k, v in r["sightsNear"].items():
            seen_near[k] += v
        for s in r["sights"]:
            d = sights[s["prize"]]
            d["entered"] += 1
            if s["done"]:
                d["done"] += 1
            if s["fix"]:
                d["fix"] += 1
            if s["hp"] > 0:
                d["hp"].append(s["hp"])
    print("## SIGHTS")
    print(f"{'Prize':10s} {'SeenNear':>8s} {'Entered':>8s} {'Done':>6s} {'FixMode':>7s} {'AvgHpHealed':>11s}")
    for k in ["Chest", "Repair", "Stars", "Boost"]:
        d = sights[k]
        hp = sum(d["hp"]) / max(len(d["hp"]), 1)
        print(f"{k:10s} {seen_near[k]:8d} {d['entered']:8d} {d['done']:6d} {d['fix']:7d} {hp:11.1f}")
    print()

    # 4. Land events
    shows = collections.defaultdict(lambda: {"land": "", "fired": 0, "hits": [], "carHit": 0, "carDmg": [], "over": 0})
    for r in rows:
        for s in r["shows"]:
            d = shows[s["name"]]
            d["land"] = s["land"]
            d["fired"] += 1
            d["hits"].append(s["hits"])
            if s["carHit"]:
                d["carHit"] += 1
                d["carDmg"].append(s["carDmg"])
            if s["over"]:
                d["over"] += 1
    print("## LAND EVENTS (TripShows)")
    print(f"{'Name':14s} {'Land':10s} {'Fired':>5s} {'/10m':>5s} {'AvgHits':>8s} {'ZeroHit':>7s} {'CarHit':>6s} {'AvgDmg':>7s} {'Jumped':>6s}")
    for name, d in sorted(shows.items(), key=lambda kv: (kv[1]["land"], kv[0])):
        lmin = land_sec[d["land"]] / 60.0
        per10 = d["fired"] / max(lmin / 10.0, 0.01)
        ah = sum(d["hits"]) / max(d["fired"], 1)
        zh = sum(1 for x in d["hits"] if x == 0)
        ad = sum(d["carDmg"]) / max(len(d["carDmg"]), 1)
        print(f"{name:14s} {d['land']:10s} {d['fired']:5d} {per10:5.1f} {ah:8.1f} {zh:7d} {d['carHit']:6d} {ad:7.1f} {d['over']:6d}")


PROPOSED_ROWS = [
    "FlatTire,Deliver,Emergency spare,A flat tire waits at the marker. Hurry!,Dam|Corn|Moon,1,0,Repair,spare-tire",
    "StrayLuggage,Collect,Fallen luggage,Pick every bag off the road before the crowd does,Airport|Dam|Corn,4,56,Repair,roof-rack",
    "CanyonSprint,Rings,Canyon sprint,Through every ring. Each one gives you time,Redwater|Dam|Corn,6,12,Chest,trophy",
    "DeckSweep,Ram,Deck sweep,Clear a lane through the crowd with the bumper,Coast|Ship|Redwater,20,30,Chest,battering-ram",
    "SnowPlow,Ram,Snow plow,Push right through them with the car,Ski|Dam|Corn,22,32,Stars,battering-ram",
    "FragileCargo,Clean,Fragile cargo,Ten seconds without a scratch,Coast|Moon|Airport,1,10,Repair,cracked-windshield",
    "IceRink,Drift,Ice rink,Hold a long slide on the slick stuff,Ski|Dam,5,32,Stars,slippery-road",
    "DustDevils,Drift,Dust clouds,Kick up dust by drifting as long as it says,Redwater|Corn|Coast,5.5,34,Chest,doughnut",
    "Searchlight,Follow,Stay on the beam,Keep the car inside the moving light,Airport|Ship|Moon,6,32,Chest,scenic-route",
    "DuneHopper,Air,Big air,Catch air off the humps for as long as it says,Coast|Ski|Moon,3,45,Chest,bunny-hop",
]


def prove_proposed(seeds_per_job=6):
    import shutil
    tmp = "/tmp/job10-proposed-data"
    if os.path.exists(tmp):
        shutil.rmtree(tmp)
    shutil.copytree(os.path.join(REPO, "data"), tmp)
    csv_path = os.path.join(tmp, "trip_jobs.csv")
    with open(csv_path, "r") as f:
        base = f.read().rstrip("\n")
    with open(csv_path, "w") as f:
        f.write(base + "\n" + "\n".join(PROPOSED_ROWS) + "\n")
    subprocess.run([PLAY, "jobprove", REPO, str(seeds_per_job), tmp, "20"], check=True)


if __name__ == "__main__":
    if len(sys.argv) >= 2 and sys.argv[1] == "read":
        rows = [json.loads(l) for l in open(sys.argv[2]) if l.startswith("{")]
        summarize(rows)
    elif len(sys.argv) >= 2 and sys.argv[1] == "propose":
        prove_proposed(int(sys.argv[2]) if len(sys.argv) > 2 else 6)
    else:
        drv = sys.argv[1] if len(sys.argv) > 1 else "player"
        cnt = int(sys.argv[2]) if len(sys.argv) > 2 else 2
        out = sys.argv[3] if len(sys.argv) > 3 else f"/tmp/job10-{drv}.jsonl"
        rows = run_batch(driver=drv, seeds_per_route=cnt, out_jsonl=out)
        summarize(rows)
