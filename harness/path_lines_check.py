#!/usr/bin/env python3
"""Checks data/path_lines.csv, the one line beside each upgrade path's name: every Ready tower has a line for both
of its paths, and a line that names an amount ("a third more", "double") or a tier ("from tier 4") has the stat
behind it in its row, which must still fit data/tower_stats.csv. So nobody can change a number in the table and
leave a line that is no longer true.   python3 harness/path_lines_check.py"""
import csv
import pathlib
import re
import sys

REPO = pathlib.Path(__file__).resolve().parent.parent
LONGEST = 110  # letters. The longest today has 93 and takes two rows beside the path's name. The screen shrinks one that needs more
AMOUNT = re.compile(r"\b(third|half|double|twice|triple|quarter|times)\b|%|\d", re.I)
NOT_SAID = ("crowd", "strong ones", "small ones", "big ones", "enemies", "enemy")


def table(name):
    with open(REPO / "data" / f"{name}.csv", encoding="utf-8-sig") as f:
        return list(csv.DictReader(f))


def main():
    wrong = []
    towers = {r["Name"]: r for r in table("towers") if r["Ready"].strip().lower() in ("true", "1", "yes")}
    stats = {}
    for r in table("tower_stats"):
        stats.setdefault((r["Tower"], r["Path"], r["Stat"]), []).append((int(r["Tier"]), r["Op"], float(r["Value"])))
    signs = {"Crowds", "Strong", "Slow", "Flyers", "Far"}
    for enemy in table("enemies"):
        if enemy.get("BuildSign") not in signs:
            wrong.append(f"{enemy['Name']}: missing or unknown wave symbol")
    lines = table("path_lines")
    have = {(r["Tower"], r["Path"]) for r in lines}
    for name, t in towers.items():
        for path in (t["PathA"], t["PathB"]):
            if (name, path) not in have:
                wrong.append(f"{name}'s path {path} has no line in data/path_lines.csv")
    for r in lines:
        at, line = r["Name"], r["Line"].strip()
        if r.get("Sign") not in signs or (r.get("Also") and (r["Also"] not in signs or r["Also"] == r["Sign"])):
            wrong.append(f"{at}: missing, repeated or unknown path symbol")
        if r["Tower"] not in towers or r["Path"] not in (towers[r["Tower"]]["PathA"], towers[r["Tower"]]["PathB"]):
            wrong.append(f"{at}: {r['Tower']} is no Ready tower with a path {r['Path']}")
            continue
        if at != f"{r['Tower']}_{r['Path']}":
            wrong.append(f"{at}: the name must be {r['Tower']}_{r['Path']}, the game looks it up by that")
        if not line or len(line) > LONGEST:
            wrong.append(f"{at}: the line has {len(line)} letters, and it needs 1 to {LONGEST} to fit beside the path's name")
        for word in NOT_SAID:
            if re.search(rf"\b{word}\b", line, re.I):
                wrong.append(f"{at}: says \"{word}\". They are surfers, strong surfers and big surfers everywhere else")
        said_tier = re.search(r"\btier (\d)\b", line, re.I)
        said_amount = AMOUNT.search(re.sub(r"\btier \d\b", "", line, flags=re.I))
        if not r["Stat"]:
            if said_tier or said_amount:
                wrong.append(f"{at}: names a tier or an amount, so its row needs the Stat that makes it true")
            continue
        rows = sorted(stats.get((r["Tower"], r["Path"], r["Stat"]), []))
        if not rows:
            wrong.append(f"{at}: tower_stats.csv has no {r['Stat']} on {r['Tower']}'s path {r['Path']} any more")
            continue
        tier, op, value = rows[0]
        if not r["FromTier"] or tier != int(r["FromTier"]):
            wrong.append(f"{at}: {r['Stat']} now comes with tier {tier}, and the row says {r['FromTier'] or 'nothing'}")
        if said_tier and r["FromTier"] and int(said_tier.group(1)) != int(r["FromTier"]):
            wrong.append(f"{at}: the line says tier {said_tier.group(1)} and its row says {r['FromTier']}")
        if not said_tier and tier > 1:
            wrong.append(f"{at}: {r['Stat']} only comes with tier {tier}, so the line has to say \"from tier {tier}\"")
        if said_amount and not (r["Least"] or r["Most"]):
            wrong.append(f"{at}: names an amount, so its row needs Least or Most")
        if r["Least"] or r["Most"]:
            if op != "Set":
                wrong.append(f"{at}: {r['Stat']} is no plain value at tier {tier} ({op}), so nothing can be compared")
            elif (r["Least"] and value < float(r["Least"])) or (r["Most"] and value > float(r["Most"])):
                wrong.append(f"{at}: {r['Stat']} is {value:g} at tier {tier}, and \"{line}\" is only true from {r['Least'] or 'anything'} to {r['Most'] or 'anything'}")
    for w in wrong:
        print("  WRONG  " + w)
    if wrong:
        print(f"\n{len(wrong)} of the path lines don't fit. Change the line or its row in data/path_lines.csv.")
        return 1
    checked = sum(1 for r in lines if r["Stat"])
    print(f"Path lines: {len(lines)} lines for {len(towers)} towers, {checked} of them with a value behind them. All fit data/tower_stats.csv.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
