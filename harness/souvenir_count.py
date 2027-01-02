#!/usr/bin/env python3
"""Runs souvenir benchmark batches via `play tripmore .. souvenirs`, appends results to JSONL, and summarizes them.

Usage:
    python3 harness/souvenir_count.py run --out docs/findings/trip-4-3-raw.jsonl --list None:0,HotSauce:1,HotSauce:3 --seeds 40 --from 1 --at 4
    python3 harness/souvenir_count.py summary --in docs/findings/trip-4-3-raw.jsonl
"""
import argparse, csv, json, os, pathlib, subprocess, sys

REPO = pathlib.Path(__file__).resolve().parent.parent
PLAY = REPO / "harness" / "build" / "play"

def all_souvenirs():
    rows = list(csv.DictReader((REPO / "data" / "trip_cards.csv").open(encoding="utf-8-sig")))
    return [r for r in rows if r.get("Kind") == "Souvenir"]

def load_existing(path):
    done = set()
    rows = []
    if path.exists():
        for line in path.read_text(encoding="utf-8").splitlines():
            if line.startswith("{"):
                r = json.loads(line)
                key = (r["souvenir"], int(r["copies"]), int(r["seed"]))
                if key not in done:
                    done.add(key)
                    rows.append(r)
    return done, rows

def run_batch(args):
    out_path = pathlib.Path(args.out)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    done, _ = load_existing(out_path)

    items = []
    for spec in args.list.split(","):
        spec = spec.strip()
        if not spec:
            continue
        name, _, c = spec.partition(":")
        items.append((name, int(c) if c else 1))

    with out_path.open("a", encoding="utf-8") as f:
        for name, copies in items:
            missing = [s for s in range(args.start, args.start + args.seeds) if (name, copies, s) not in done]
            if not missing:
                print(f"skip {name} x{copies} (already {args.seeds} seeds)", flush=True)
                continue
            # Group contiguous missing ranges (usually 1..40)
            env = {
                **os.environ,
                "SOUV_NAME": name,
                "SOUV_COPIES": str(copies),
                "SOUV_SEEDS": str(missing[-1] - missing[0] + 1),
                "SOUV_FROM": str(missing[0]),
                "SOUV_AT": str(args.at),
                "SOUV_SECONDS": str(args.seconds),
                "SOUV_REPO": str(REPO),
            }
            proc = subprocess.run(
                [str(PLAY), "tripmore", str(REPO), "souvenirs"],
                env=env, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, text=True
            )
            added = 0
            for line in proc.stdout.splitlines():
                if line.startswith("{"):
                    r = json.loads(line)
                    k = (r["souvenir"], int(r["copies"]), int(r["seed"]))
                    if k not in done:
                        done.add(k)
                        f.write(line + "\n")
                        added += 1
            f.flush()
            print(f"done {name} x{copies}: +{added} rows (exit {proc.returncode})", flush=True)

def summarize(args):
    _, rows = load_existing(pathlib.Path(args.inp))
    by = {}
    for r in rows:
        by.setdefault((r["souvenir"], int(r["copies"])), []).append(r)

    base = by.get(("None", 0), [])
    base_win = 100.0 * sum(1 for r in base if r["won"]) / max(len(base), 1)
    base_none = sum(r["noneDealt"] for r in base) / max(len(base), 1)
    base_ranks = sum(r["ranksDealt"] for r in base) / max(len(base), 1)
    base_heal = sum(r["healedTotal"] for r in base) / max(len(base), 1)
    base_dealt = sum(r["totalDealt"] for r in base) / max(len(base), 1)

    print(f"Baseline (None x0, n={len(base)}): win={base_win:.1f}%, mean_dealt={base_dealt:.0f}, mean_heal={base_heal:.0f}, noneDealt={base_none:.0f}, ranksDealt={base_ranks:.0f}")
    print(f"{'Souvenir':22s} {'x':>2s} {'n':>3s} {'Win%':>6s} {'dWin':>6s} {'Dmg%':>6s} {'Trig/m':>7s} {'HealHP':>7s} {'dHeal':>7s}")
    print("-" * 76)
    for (name, copies), grp in sorted(by.items(), key=lambda kv: (kv[0][0] != "None", kv[0][0], kv[0][1])):
        n = len(grp)
        win = 100.0 * sum(1 for r in grp if r["won"]) / n
        dwin = win - base_win
        # Direct + attributable damage share
        dmg_shares = []
        for r in grp:
            tot = max(r["totalDealt"], 1.0)
            direct = r["directDealt"]
            if name in ("HotSauce", "NitroSticker"):
                direct += max(0.0, r["noneDealt"] - base_none)
            elif name == "ThermosFlask":
                direct += max(0.0, r["ranksDealt"] - base_ranks) + max(0.0, r["noneDealt"] - base_none)
            dmg_shares.append(100.0 * direct / tot)
        dmg_pct = sum(dmg_shares) / n
        trig_m = sum(r["triggers"] / max(r["seconds"] / 60.0, 0.1) for r in grp) / n
        sheal = sum(r["souvHealed"] for r in grp) / n
        dheal = sum(r["healedTotal"] for r in grp) / n - base_heal
        print(f"{name:22s} {copies:2d} {n:3d} {win:5.1f}% {dwin:+5.1f}% {dmg_pct:5.2f}% {trig_m:7.2f} {sheal:7.0f} {dheal:+7.0f}")

def main():
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    r = sub.add_parser("run")
    r.add_argument("--out", default="docs/findings/trip-4-3-raw.jsonl")
    r.add_argument("--list", required=True)
    r.add_argument("--seeds", type=int, default=40)
    r.add_argument("--from", dest="start", type=int, default=1)
    r.add_argument("--at", type=int, default=4)
    r.add_argument("--seconds", type=float, default=1340.0)
    s = sub.add_parser("summary")
    s.add_argument("--in", dest="inp", default="docs/findings/trip-4-3-raw.jsonl")
    args = ap.parse_args()
    if args.cmd == "run":
        run_batch(args)
    else:
        summarize(args)

if __name__ == "__main__":
    main()
