#!/usr/bin/env python3
"""Online races without a network: every player is a copy of the game of its own on this computer, and the test decides how bad the connection is.

  python3 harness/online_races.py SaltRush players=2 delay=50 uneven=10 lost=0.02 seed=1,2,3
  python3 harness/online_races.py SaltRush --table        what docs/online-races.md shows

delay and uneven are milliseconds one way, lost is a share of the packets. rivals, who, car, fps, leave, crash and cut are in RaceNetPlay.cpp. With commas, fps=60,30 gives every player their own.
It compares every game's picture with the truth, which is what the car's own game says at that very moment."""
import json, pathlib, subprocess, sys, shutil, itertools
from concurrent.futures import ThreadPoolExecutor
import numpy as np
import harness

COLS = 18
T, ID, X, Y, Z, QX, QY, QZ, QW, SPEED, AWAY, S, U, FLAGS, HITS, TAKEN, CLOCK, ITEM = range(COLS)


def load(folder):
    """One table for each game and racer, by time."""
    games = []
    for f in sorted(folder.glob("*/cars.bin"), key=lambda p: int(p.parent.name)):
        a = np.fromfile(f, dtype=np.float32).reshape(-1, COLS).astype(np.float64)
        games.append({int(i): a[a[:, ID] == i] for i in np.unique(a[:, ID])})
    return games


def at(rows, times, cols):
    return np.stack([np.interp(times, rows[:, T], rows[:, c]) for c in cols], axis=1)


def measure(folder):
    """How far every car is from where it really is, in every game that only follows it."""
    games = load(folder)
    off, near, turn, step, freed = [], [], [], [], 0
    for g, mine in enumerate(games):
        own = [r for r in mine.values() if not r[-1, AWAY]]
        for i, seen in mine.items():
            seen = seen[(seen[:, AWAY] == 1) & (seen[:, CLOCK] > 1)]
            if not len(seen): continue
            truth = next((o[i] for k, o in enumerate(games) if k != g and i in o and not o[i][len(o[i]) // 2, AWAY]), None)
            if truth is None: continue
            truth = truth[truth[:, AWAY] == 0]
            ok = (seen[:, T] > truth[0, T]) & (seen[:, T] < truth[-1, T]) & ((seen[:, FLAGS].astype(int) & 15) == 0)
            seen = seen[ok]
            if not len(seen): continue
            real = at(truth, seen[:, T], [X, Y, Z])
            d = np.linalg.norm(seen[:, [X, Y, Z]] - real, axis=1)
            nearest = np.searchsorted(truth[:, T], seen[:, T]).clip(0, len(truth) - 1)
            # Being put back is a jump for everybody, and no mistake. The others hear of it a moment later.
            jump = truth[1:, T][np.linalg.norm(np.diff(truth[:, [X, Y, Z]], axis=0), axis=1) > 300]
            clear = (truth[nearest, FLAGS].astype(int) & 15) == 0
            for t in jump: clear &= (seen[:, T] < t - 0.05) | (seen[:, T] > t + 0.6)
            d, seen = d[clear], seen[clear]; nearest = nearest[clear]
            off.append(d)
            dot = np.abs((seen[:, QX:QW + 1] * truth[nearest][:, QX:QW + 1]).sum(axis=1)).clip(0, 1)
            turn.append(np.degrees(2 * np.arccos(dot)))
            for me in own:
                close = np.linalg.norm(at(me, seen[:, T], [X, Y, Z]) - seen[:, [X, Y, Z]], axis=1) < 1200
                near.append(d[close])
            # How much it jerks: its own way from picture to picture against its speed, in cm.
            dt = np.diff(seen[:, T]); way = np.linalg.norm(np.diff(seen[:, [X, Y, Z]], axis=0), axis=1)
            keep = dt < 0.05
            step.append(np.abs(way - seen[1:, SPEED] * dt)[keep])
    cat = lambda l: np.concatenate(l) if l else np.zeros(1)
    off, near, turn, step = map(cat, (off, near, turn, step))
    if not len(near): near = np.zeros(1)
    p = lambda a, q: float(np.percentile(a, q))
    return {"middle": p(off, 50), "p95": p(off, 95), "most": float(off.max()), "near": p(near, 50), "near95": p(near, 95), "turn95": p(turn, 95), "jerk95": p(step, 95), "jerk999": p(step, 99.9)}


def run(track, wishes, out):
    shutil.rmtree(out, ignore_errors=True); out.mkdir(parents=True)
    p = subprocess.run([str(harness.BUILD / "play"), "net", str(harness.REPO), str(harness.maps()), track, f"out={out}", *[f"{k}={v}" for k, v in wishes.items()]], capture_output=True, text=True, timeout=600)
    results = [json.loads(f.read_text()) for f in sorted(out.glob("*/result.json"), key=lambda q: int(q.parent.name))]
    return {"said": p.stdout.strip(), "games": results, **(measure(out) if results else {})}


def agree(games):
    """Whether all games tell the same story at the end: the order of those who finished, and their times."""
    stayed = [g for g in games if g["clock"] >= max(g["clock"] for g in games) - 10]
    # What the Tank Chasers do after the last person has finished is nobody's business any more.
    last = min(max([r["time"] for r in g["order"] if r["finished"] and not r["gone"] and r["slot"] >= 0] or [0]) for g in stayed)
    # Whoever was last in Last One Swims has no time, only a place.
    lists = [[(r["id"], r["gone"] or round(r["time"], 2)) for r in g["order"] if r["gone"] or (r["finished"] and r["time"] <= last)] for g in stayed]
    return all(l == lists[0] for l in lists)


def line(name, rows):
    mean = lambda k: sum(r[k] for r in rows) / len(rows)
    games = [g for r in rows for g in r["games"]]
    rams = sum(g["rams"] for g in games); heard = sum(g["rams_counted"] for g in games)
    return (f"{name:34} ping {sum(g['ping'] for g in games) / len(games):4.0f} ms | off {mean('middle'):5.1f} cm, 95% {mean('p95'):6.1f}, most {max(r['most'] for r in rows):6.0f} | close by {mean('near'):5.1f}, 95% {mean('near95'):6.1f} | turned 95% {mean('turn95'):4.1f} deg"
            f" | jerk 95% {mean('jerk95'):4.1f} cm, 99.9% {mean('jerk999'):5.1f} | rams {rams} sent, {heard} counted | up {max(g['kbit_out'] for g in games):4.0f} kbit/s | same result {sum(agree(r['games']) for r in rows)} of {len(rows)}")


TABLE = [("Same room", dict(delay=2, uneven=1)), ("Same city", dict(delay=10, uneven=3, lost=0.002)), ("Same country", dict(delay=25, uneven=5, lost=0.005)),
         ("Across Europe", dict(delay=50, uneven=10, lost=0.01)), ("Across the Atlantic", dict(delay=75, uneven=12, lost=0.01)), ("Bad Wi-Fi", dict(delay=50, uneven=40, lost=0.05)), ("Terrible", dict(delay=125, uneven=50, lost=0.10))]


def main():
    track = sys.argv[1]
    wishes = dict(a.split("=", 1) for a in sys.argv[2:] if "=" in a)
    seeds = wishes.pop("seed", "1,2,3").split(",")
    out = pathlib.Path(wishes.pop("out", "/tmp/online-races"))
    rows = TABLE if "--table" in sys.argv else [(" ".join(f"{k}={v}" for k, v in wishes.items()) or "as it comes", {})]
    players = int(wishes.get("players", 2))
    with ThreadPoolExecutor(max(1, 4 // players)) as pool:
        jobs = [(name, [pool.submit(run, track, {**wishes, **more, "seed": s}, out / name.replace(" ", "_").replace("=", "-")[:60] / s) for s in seeds]) for name, more in rows]
        for name, l in jobs:
            got = [j.result() for j in l]
            for r in got:
                if r["said"]: print(r["said"])
            got = [r for r in got if r["games"]]
            if got: print(line(name, got), flush=True)


if __name__ == "__main__": main()
