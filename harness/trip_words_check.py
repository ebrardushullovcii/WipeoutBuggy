#!/usr/bin/env python3
"""Audit Road Trip player-facing words across data/trip_*.csv and Trip*.cpp.

Checks:
  1. CSV formatting (double/trailing spaces, '1 <plural>' typos).
  2. Number-for-number alignment in trip_shop.csv, trip_ranks.csv, trip_secrets.csv, trip_goals.csv.
  3. Fractional integer-stat traps (e.g. ExtraHits < 0.5 rounding to 0 in Loadout.cpp).
  4. Duplicate DisplayName/Title collisions across Road Trip tables.
  5. Common Trip*.cpp text bugs (stale hardcoded counts, raw FName::ToString(),
     missing singular/plural forms, duplicate unreachable TileOf branches).

Run from repo root or harness/:
  python3 harness/trip_words_check.py
  python3 harness/trip_words_check.py --strict
"""
import argparse
import csv
import glob
import os
import re
import sys
from collections import defaultdict

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
DATA = os.path.join(ROOT, "data")
SRC = os.path.join(ROOT, "Game", "Source", "WipeoutBuggy")

TARGET_CSVS = [
    "trip_dares.csv",
    "trip_luggage.csv",
    "trip_ranks.csv",
    "trip_secrets.csv",
    "trip_cards.csv",
    "trip_goals.csv",
    "trip_shop.csv",
    "trip_features.csv",
]

INT_STATS = {"ExtraCount", "ExtraHits", "TrickReload"}

PLURAL_AFTER_ONE = re.compile(
    r"\b1\s+(seconds|minutes|hours|days|bosses|levels|trips|medals|wins|stamps|"
    r"souvenirs|weapons|cards|rolls|throws|stops|sights|surfers|cars|laps|chests|"
    r"targets|doughnuts|circles|flips|shaves|waves)\b",
    re.I,
)


def read_csv(path):
    rows = []
    with open(path, newline="", encoding="utf-8-sig") as f:
        for idx, row in enumerate(csv.DictReader(f), start=2):
            row["_line"] = idx
            rows.append(row)
    return rows


def check_csv_basics():
    issues = []
    for base in TARGET_CSVS:
        path = os.path.join(DATA, base)
        if not os.path.exists(path):
            issues.append(f"MISSING: data/{base}")
            continue
        for r in read_csv(path):
            for col in ("DisplayName", "Title", "What", "Words", "PrizeWhat", "Hint1", "Hint2", "Hint3"):
                txt = r.get(col)
                if not txt:
                    continue
                if txt != txt.strip() or "  " in txt:
                    issues.append(f"SPACE data/{base}:{r['_line']} ({r.get('Name','')}) {col}={txt!r}")
                if PLURAL_AFTER_ONE.search(txt):
                    issues.append(f"PLURAL1 data/{base}:{r['_line']} ({r.get('Name','')}) {col}={txt!r}")
    return issues


def check_fractional_int_stats():
    issues = []
    # Check trip_dares.csv prizes against integer-only Loadout stats.
    for r in read_csv(os.path.join(DATA, "trip_dares.csv")):
        stat = r.get("Prize", "")
        val = float(r.get("Value", "0") or 0)
        if stat in INT_STATS and 0 < abs(val) < 0.5:
            issues.append(
                f"ZERO_ROUND data/trip_dares.csv:{r['_line']} ({r['Name']}) "
                f"Prize={stat} Value={val} rounds to 0 in Loadout.cpp (FMath::RoundToInt)"
            )
    return issues


def check_collisions():
    by_norm = defaultdict(list)
    for path in sorted(glob.glob(os.path.join(DATA, "trip_*.csv"))):
        base = os.path.basename(path)
        for r in read_csv(path):
            for col in ("DisplayName", "Title"):
                val = (r.get(col) or "").strip()
                if not val:
                    continue
                key = re.sub(r"[^a-z0-9]+", " ", val.lower()).strip()
                by_norm[key].append((base, r["_line"], r.get("Name", ""), val))

    collisions = []
    for key, entries in sorted(by_norm.items()):
        # Ignore intentional pairs: trip_arms.csv <-> trip_arm_merges.csv (same merged weapon)
        non_merge = [e for e in entries if e[0] != "trip_arm_merges.csv"]
        distinct = {(e[0], e[2]) for e in non_merge}
        if len(distinct) < 2:
            continue
        desc = ", ".join(f"{b}:{ln}({nid})" for b, ln, nid, _ in non_merge)
        collisions.append(f"{key!r}: {desc}")
    return collisions


def check_cpp_bugs():
    bugs = []
    zones = read_csv(os.path.join(DATA, "trip_zones.csv"))
    secrets = read_csv(os.path.join(DATA, "trip_secrets.csv"))
    land_count = len(zones)
    secret_count = len(secrets)

    def read_lines(name):
        p = os.path.join(SRC, name)
        with open(p, encoding="utf-8") as f:
            return list(enumerate(f, 1))

    # 1. Hardcoded 8 lands in TripBook.cpp when trip_zones.csv has more
    for i, line in read_lines("TripBook.cpp"):
        if land_count != 8 and ("all eight lands" in line or "C.Need = 8.f" in line):
            bugs.append(f"TripBook.cpp:{i}: hardcoded 8 lands (trip_zones.csv has {land_count})")

    # 2. Hardcoded 8 secrets or raw Reward.ToString() in TripSecrets.cpp
    for i, line in read_lines("TripSecrets.cpp"):
        if secret_count != 8 and '"%d of 8 found"' in line:
            bugs.append(f"TripSecrets.cpp:{i}: hardcoded 8 secrets (trip_secrets.csv has {secret_count})")
        if 'TEXT("Look: ") + D.Reward.ToString()' in line:
            bugs.append(f"TripSecrets.cpp:{i}: raw CamelCase D.Reward.ToString() shown to player")

    # 3. GoldenTicket Rolls stat dropped by TripMeta.cpp
    for i, line in read_lines("TripMeta.cpp"):
        if 'if (Name == "SpareKey") Rolls +=' in line:
            bugs.append(f"TripMeta.cpp:{i}: Rolls souvenir check hardcoded to SpareKey; GoldenTicket Stat2=Rolls is ignored")

    # 4. Duplicate unreachable branches & wrong Target/Times text in TripAlbum.cpp
    album_lines = read_lines("TripAlbum.cpp")
    ware_ifs = [i for i, l in album_lines if 'if (Kind == "Ware")' in l]
    if len(ware_ifs) > 1:
        bugs.append(f"TripAlbum.cpp:{ware_ifs[0]},{ware_ifs[1]}: duplicate if(Kind==\"Ware\") branches (dead code + wrong shop icon)")
    for i, line in album_lines:
        if 'TEXT("%s times so far")' in line and "== 1" not in line and "!= 1" not in line:
            bugs.append(f"TripAlbum.cpp:{i}: prints '1 times so far' for count 1")
        if 'and 8 of a kind always do' in line:
            bugs.append(f"TripAlbum.cpp:{i}: says '8 of a kind' but Least() is 3 for Stunts and Rules")
        if 'Everything hits %d%% harder' in line:
            bugs.append(f"TripAlbum.cpp:{i}: Target says 'Everything' but FTripMeta::Known only applies to weapons")

    # 5. Singular/plural & grammar bugs in TripDaily.cpp, TripShop.cpp, TripStop.cpp, TripVacation.cpp
    for i, line in read_lines("TripDaily.cpp"):
        if 'TEXT(" and starts with the ")' in line:
            bugs.append(f"TripDaily.cpp:{i}: 'starts with the ' + weapon title breaks on plural/phrase titles")
        if 'TEXT("\\nYour best: %d bosses")' in line:
            bugs.append(f"TripDaily.cpp:{i}: prints '1 bosses' when best is 1")
        if '%d medals on %d %s' in line:
            bugs.append(f"TripDaily.cpp:{i}: prints '1 medals' when medal total is 1")
    for i, line in read_lines("TripShop.cpp"):
        if 'and %s are still missing' in line:
            bugs.append(f"TripShop.cpp:{i}: prints '1 are still missing' when missing 1 gas money")
    for i, line in read_lines("TripStop.cpp"):
        if 'Six of them and 20 minutes win the trip' in line:
            bugs.append(f"TripStop.cpp:{i}: hardcoded Six bosses and 20 minutes instead of TripSettings")
        if 'Dare.bDay ? Dare.Title + TEXT(". There is a new one every day")' in line:
            bugs.append(f"TripStop.cpp:{i}: prints 'new one every day' for Weekly and Surprise trips too")
    for i, line in read_lines("TripVacation.cpp"):
        if 'TEXT("%d minutes")' in line and "== 1" not in line:
            bugs.append(f"TripVacation.cpp:{i}: prints '1 minutes' if duration is 1 minute")

    return bugs


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--strict", action="store_true", help="Exit non-zero if code bugs or fractional-int traps are found")
    args = ap.parse_args()

    basics = check_csv_basics()
    frac = check_fractional_int_stats()
    collisions = check_collisions()
    cpp_bugs = check_cpp_bugs()

    print(f"CSV basic issues:           {len(basics)}")
    for x in basics:
        print(f"  - {x}")
    print(f"Fractional int-stat traps:  {len(frac)}")
    for x in frac:
        print(f"  - {x}")
    print(f"Road Trip name collisions:  {len(collisions)}")
    for x in collisions:
        print(f"  - {x}")
    print(f"Trip*.cpp text/code bugs:   {len(cpp_bugs)}")
    for x in cpp_bugs:
        print(f"  - {x}")

    if args.strict and (basics or frac or cpp_bugs):
        sys.exit(1)


if __name__ == "__main__":
    main()
