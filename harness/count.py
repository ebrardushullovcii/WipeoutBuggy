"""The count of how hard the game is, the same for everybody who plays a part of it.

    python3 harness/count.py list                 the versions
    python3 harness/count.py play good            plays one version: 24 rounds on each of the eight maps, at 120 pictures a second
    python3 harness/count.py play good --rounds 48    fewer, for a trial. Rounds that are played are kept
    python3 harness/count.py show good hard ...   the numbers, also from result files of other machines
    python3 harness/count.py lost good hard ...   what the lost rounds die of, map by map

The seeds are fixed, so two machines play the same rounds. Results: harness/counts/<version>.jsonl, one line a round.
It needs all eight maps where the harness looks for them (HARNESS_MAPS, see docs/harness.md).
"""
import argparse, collections, csv, io, json, os, shutil, subprocess, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parent
MAPS = "Coast Redwater Dam Ship Corn Airport Ski Moon"
OUT = HERE / "counts"


def armor(scale):
    """Changes how many surfers in kitchen armor come in each wave. scale(list, wave, counts) gives the factor."""
    def change(folder):
        p = folder / "waves.csv"
        raw = p.read_text(encoding="utf-8-sig")
        rows = [r for r in csv.reader(io.StringIO(raw))]
        h = rows[0]
        m, w, e, c = h.index("Mode"), h.index("Wave"), h.index("Enemy"), h.index("Count")
        had = collections.Counter()
        for r in rows[1:]:
            if r and r[e] == "SurferKitchen":
                had[(r[m], int(r[w]))] += int(r[c])
        for r in rows[1:]:
            if r and r[e] == "SurferKitchen" and r[m] not in ("Off", "Playtest"):
                r[c] = str(max(1, round(int(r[c]) * scale(r[m], int(r[w]), had))))
        to = io.StringIO()
        csv.writer(to, lineterminator="\n").writerows(rows)
        p.write_text(to.getvalue(), encoding="utf-8")
    return change


def rule(key, value):
    def change(folder):
        p = folder / "rules.csv"
        lines, found = p.read_text(encoding="utf-8-sig").split("\n"), 0
        for i, l in enumerate(lines):
            if l.startswith(key + ","):
                a = l.split(",", 2)
                a[1] = str(value)
                lines[i], found = ",".join(a), found + 1
        if found != 1:
            sys.exit(f"rules.csv has no row {key}")
        p.write_text("\n".join(lines), encoding="utf-8")
    return change


# name: (what it is, players, difficulty, the robot always drives into the crowd, changes to the tables)
VERSIONS = {
    "good": ("The good setup on medium, as the game is", "good", "Medium", 0, []),
    "average": ("An average player on medium", "average", "Medium", 0, []),
    "crowd": ("The good setup with a robot that always drives into the biggest crowd, like the owner does", "good", "Medium", 1, []),
    "hard": ("The good setup on hard", "good", "Hard", 0, []),
    "flush-rest": ("Royal Flush takes each boss only once in 120 seconds", "good", "Medium", 0, [rule("RoyalFlushRest", 120)]),
    "give-up": ("The last 40 of the last wave give up once no boss is left", "good", "Medium", 0, [rule("LastWaveGivesUp", 40)]),
    "reach": ("Surfers out of reach are brought back after 8 seconds", "good", "Medium", 0, [rule("OutOfReachSeconds", 8)]),
    "no-riders": ("Without the riders between the big crowds", "good", "Medium", 0, [rule("SurfOn", 0)]),
    "armor-later": ("Kitchen armor comes two waves later, from wave 17 on", "good", "Medium", 0, [armor(lambda m, w, had: had[(m, w - 2)] / had[(m, w)] if w >= 17 and had[(m, w)] else 1)]),
    "armor-fewer": ("Six of ten surfers in kitchen armor in waves 17 to 22", "good", "Medium", 0, [armor(lambda m, w, had: 0.6 if 17 <= w <= 22 else 1)]),
    "merge": ("The good setup, and every round lets one pair of finished towers merge", "good", "Medium", 0, [rule("MergeChance", 100)]),
    "pairs-off": ("The good setup that builds for a merged tower on purpose, but can never merge", "good", "Medium", 0, [rule("MergeChance", 0)]),
    "pairs-on": ("The same, and every round lets one pair merge", "good", "Medium", 0, [rule("MergeChance", 100)]),
    "pairs-off-hard": ("Builds for a merged tower on hard, but can never merge", "good", "Hard", 0, [rule("MergeChance", 0)]),
    "pairs-on-hard": ("The same on hard, and every round lets one pair merge", "good", "Hard", 0, [rule("MergeChance", 100)]),
    "reroll": ("The good setup that also rolls for new cards and throws one thing out", "good", "Medium", 0, []),
    "average-reroll": ("An average player who also rolls for new cards and throws one thing out", "average", "Medium", 0, []),
    "armor-softer": ("Twice as much gets through kitchen armor without upgrades (ArmorLeast 0.4)", "good", "Medium", 0, [rule("ArmorLeast", 0.4)]),
}

# These use the two buttons on the chest's screen. The others never do, so they can be compared with counts from before there were any.
REROLLS = ("reroll", "average-reroll")
# These build two towers that fit side by side and finish both first.
PAIRS = ("pairs-off", "pairs-on", "pairs-off-hard", "pairs-on-hard")


def play(name, rounds, fresh=False):
    sys.path.insert(0, str(HERE))
    import harness, run_guard, scenario
    what, players, level, crowd, changes = VERSIONS[name]
    runs = Path(os.environ.get("HARNESS_RUNS", HERE / "runs"))
    data = runs / "count-data" / name
    shutil.rmtree(data, ignore_errors=True)
    shutil.copytree(REPO / "data", data, ignore=shutil.ignore_patterns("*.gz", "*.md"))
    for change in changes:
        change(data)
    if not (harness.BUILD / "play").exists():
        harness.build(True)
    harness.maps()
    env = {**os.environ, "MIX_MAPS": MAPS, "MIX_STEPS": "1", "MIX_CROWD": str(crowd), "MIX_REROLL": "1" if name in REROLLS else "0", "MIX_PAIRS": "1" if name in PAIRS else "0"}
    folder = runs / "mixes" / f"count-{name}"
    fp, parts = run_guard.exact_fingerprint(harness, scenario.Tables(folder=data), maps=MAPS.split(), steps=1, crowd=crowd, garage=0, data_dir=data, env=env)
    print(f"{name}: {what}. {rounds} rounds, {level}", flush=True)
    print(f"  {run_guard.describe_start(folder, 'exact', fp, parts, fresh=fresh)}", flush=True)
    cmd = [sys.executable, str(HERE / "harness.py"), "mixes", "--name", f"count-{name}", "--data", str(data), "--only", players, "--level", level, "--minutes", "600", "--check", str(rounds)]
    if fresh:
        cmd.append("--fresh")
    r = subprocess.run(cmd, env=env)
    if r.returncode != 0:
        sys.exit(r.returncode)
    done = folder / "exact.jsonl"
    if not done.exists():
        sys.exit(f"No results for {name}")
    try:
        n_rows, got_fp = run_guard.verify_jsonl_fingerprint(done, expected_fp=fp)
    except scenario.Wrong as e:
        sys.exit(f"Fingerprint check failed for {name}: {e}")
    OUT.mkdir(exist_ok=True)
    # Only what the count reads: with every mix and every tower a version would be two megabytes.
    keep = ("fingerprint", "map", "seed", "n", "difficulty", "result", "won", "wave", "seconds", "tank", "kills", "repairs", "car_share", "tank_lost_by", "car_lost_by", "tank_half_seconds", "lost", "pair_from", "merged_in", "merged_into")
    with (OUT / f"{name}.jsonl").open("w", encoding="utf-8") as to:
        for l in done.read_text(encoding="utf-8").splitlines():
            if l.strip():
                row = json.loads(l)
                to.write(json.dumps({k: row[k] for k in ("broken", *keep) if k in row}, separators=(",", ":")) + "\n")
    print(f"Results: {OUT / (name + '.jsonl')} ({n_rows} rounds, fingerprint {got_fp})")
    return r.returncode


def show(names):
    maps = MAPS.split()
    print(f"{'version':<13}{'won':>11}  " + "".join(f"{m:>9}" for m in maps) + "   wave   lost by wave 16 / 17-22 / 23-29 / 30   last wave")
    for name in names:
        f = Path(name) if name.endswith(".jsonl") else OUT / f"{name}.jsonl"
        if not f.exists():
            print(f"{name:<13} not played yet")
            continue
        rows = [json.loads(l) for l in f.read_text(encoding="utf-8").splitlines() if l.strip()]
        fps = {r.get("fingerprint") for r in rows}
        if len(fps) > 1:
            print(f"WARNING: {f} mixes {len(fps)} fingerprints ({', '.join(sorted(x or '<none>' for x in fps))})", file=sys.stderr)
        rows = [r for r in rows if not r.get("broken")]
        by = {m: [r for r in rows if r["map"] == m] for m in maps}
        lost = [r["wave"] for r in rows if not r["won"]]
        last = sorted(r["lost"][-1][3] for r in rows if r["won"] and r.get("lost"))
        print(f"{f.stem:<13}{sum(r['won'] for r in rows):>4} of {len(rows):<4} " + "".join(f"{sum(r['won'] for r in by[m]):>4} of {len(by[m]):<2}" for m in maps)
              + f"  {sum(r['wave'] for r in rows) / max(len(rows), 1):5.1f}   {sum(w <= 16 for w in lost)} / {sum(17 <= w <= 22 for w in lost)} / {sum(23 <= w <= 29 for w in lost)} / {sum(w >= 30 for w in lost)}"
              + (f"   {last[len(last) // 2]:.0f} s" if last else ""))


def lost(names):
    """Where and of what the lost rounds die: one place or one enemy on a map needs a fix there, not a new number for everybody."""
    for name in names:
        f = Path(name) if name.endswith(".jsonl") else OUT / f"{name}.jsonl"
        if not f.exists():
            print(f"{name}: not played yet")
            continue
        rows = [json.loads(l) for l in f.read_text(encoding="utf-8").splitlines() if l.strip()]
        rows = [r for r in rows if not r.get("broken")]
        print(f"\n{f.stem}: what the lost rounds die of")
        for m in MAPS.split():
            mine = [r for r in rows if r["map"] == m]
            gone = [r for r in mine if not r["won"]]
            if not mine:
                continue
            ends = collections.Counter("tank" if "tank" in r["result"] else "car" if "car" in r["result"] else r["result"] for r in gone)
            by, car = collections.Counter(), collections.Counter()
            for r in gone:
                for k, v in (r.get("tank_lost_by") or {}).items():
                    by[k] += v
                for k, v in (r.get("car_lost_by") or {}).items():
                    car[k] += v
            share = lambda c: ", ".join(f"{k} {100 * v / max(sum(c.values()), 1):.0f}%" for k, v in c.most_common(3))
            # The wave that took the most off the tank in each lost round says where it tipped, which is often earlier than where it ended.
            worst = collections.Counter(max(range(len(r["lost"])), key=lambda i: r["lost"][i][0]) + 1 for r in gone if r.get("lost"))
            print(f"  {m:<9} lost {len(gone):>2} of {len(mine):<2}  " + " ".join(f"{k}: {v}" for k, v in ends.most_common()))
            if gone:
                print(f"            ended in waves {' '.join(str(w) for w in sorted(r['wave'] for r in gone))}")
                print(f"            the wave that cost the tank most: {', '.join(f'{w} ({n} times)' for w, n in sorted(worst.items()))}")
                print(f"            the tank lost to: {share(by)}")
                if ends.get("car"):
                    print(f"            the car lost to: {share(car)}")


def main():
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument("what", choices=["list", "play", "show", "lost"])
    a.add_argument("names", nargs="*")
    a.add_argument("--rounds", type=int, default=192, help="all of them together: 192 is 24 on each map")
    a.add_argument("--fresh", action="store_true", help="move aside old rounds from another build/fingerprint and start fresh")
    o = a.parse_args()
    if o.what == "list":
        for n, v in VERSIONS.items():
            print(f"{n:<13}{v[0]}")
        return
    names = o.names or list(VERSIONS)
    wrong = [n for n in names if n not in VERSIONS and not (o.what in ("show", "lost") and n.endswith(".jsonl"))]
    if wrong:
        sys.exit(f"There is no version {', '.join(wrong)}. There are: {', '.join(VERSIONS)}")
    if o.what == "show":
        return show(names)
    if o.what == "lost":
        return lost(names)
    for n in names:
        play(n, o.rounds, fresh=o.fresh)
    show(names)


if __name__ == "__main__":
    main()
