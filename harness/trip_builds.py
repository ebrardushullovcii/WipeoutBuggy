#!/usr/bin/env python3
"""Plays Road Trip with every plan and says what works: python3 harness/trip_builds.py [plans or all] [seeds] [seconds] [Name=value ...]

A table with one line per plan, then what every card is worth: how often it is taken when it's offered, and how far the runs with it got.
TRIP_CAR and TRIP_DRIVER pick who drives, and TRIP_SHOP=1 has bought everything. --save keeps the lines, --read reads them again."""
import collections, json, pathlib, statistics as st, subprocess, sys

repo = pathlib.Path(__file__).resolve().parent.parent

def read(lines):
    return [json.loads(x) for x in lines if x.startswith("{")]

def report(runs):
    by = collections.defaultdict(list)
    for r in runs: by[r["plan"]].append(r)
    print(f"{'plan':10}{'runs':>5}{'won':>6}{'minutes':>9}{'level':>7}{'kills':>7}{'bosses':>8}{'first':>7}  what did the damage")
    for plan, rs in by.items():
        hurt = collections.Counter()
        for r in rs:
            whole = sum(r["hurt"].values()) or 1
            for k, v in r["hurt"].items(): hurt[k] += v / whole / len(rs)
        m = lambda k: st.mean(r[k] for r in rs)
        print(f"{plan:10}{len(rs):5}{100*sum(r['won'] for r in rs)//len(rs):5}%{st.median(r['seconds'] for r in rs)/60:9.1f}{m('level'):7.0f}{m('kills'):7.0f}{m('bosses'):8.1f}{st.median(r['first'] for r in rs):7.0f}  " + ", ".join(f"{k} {100*v:.0f}%" for k, v in hurt.most_common(6)))
    cards = {t.split()[1] for t in "".join(open(repo / f"data/{f}.csv", encoding="utf-8").read().replace("\n", "\n0 ").replace(",", " ") for f in ("trip_cards", "weapons", "effects")).splitlines() if len(t.split()) > 1}
    hits = collections.Counter()
    for r in runs:
        for k, v in r["by"].items(): hits[k] += v
    print("\nwhat hurt the car: " + ", ".join(f"{k} {100*v/sum(hits.values()):.0f}%" for k, v in hits.most_common(8)))
    seen, took, far = collections.Counter(), collections.Counter(), collections.defaultdict(list)
    mean = {p: st.mean(r["seconds"] for r in rs) for p, rs in by.items()}
    for r in runs:
        for k, v in r["offered"].items(): seen[k] += v
        # Only the first five minutes: whoever drives longer picks up more cards, and that says nothing about the card.
        early = {t.split()[1] for t in r["taken"] if int(t.split()[0]) < 300} if r["seconds"] > 300 else set()
        for t in r["taken"]: took[t.split()[1]] += 1
        for k in early: far[k].append(r["seconds"] / mean[r["plan"]])
    print("\nminutes with it by minute 5, against the plan's own average (runs that got past minute 5)")
    past = st.mean(r["seconds"] / mean[r["plan"]] for r in runs if r["seconds"] > 300) if any(r["seconds"] > 300 for r in runs) else 1
    rows = sorted(((st.mean(v) / past, len(v), k) for k, v in far.items() if len(v) >= 3), reverse=True)
    print("  ".join(f"{k} {a:.2f} ({n})" for a, n, k in rows))
    print("never taken:", ", ".join(k for k in seen if not took[k] and k in cards) or "none")

if __name__ == "__main__":
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    if "--read" in sys.argv: report(read(open(args[0], encoding="utf-8"))); sys.exit()
    plans, seeds, seconds = (args + ["all", "4", "720"][len(args):])[:3]
    out = subprocess.run([str(repo / "harness/build/play"), "builds", str(repo), plans, seeds, seconds, *args[3:]], capture_output=True, text=True)
    if noise := [x for x in out.stderr.splitlines() if 'no row named Blank' not in x]: print(*noise, sep='\n', file=sys.stderr)
    if "--save" in sys.argv: open("/tmp/trip_builds.jsonl", "w", encoding="utf-8").write(out.stdout)
    report(read(out.stdout.splitlines()))
