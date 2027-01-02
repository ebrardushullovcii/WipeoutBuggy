#!/usr/bin/env python3
"""Runs souvenir benchmark batches via `play tripmore .. souvenirs`, appends results to JSONL, and summarizes them.

Usage:
    python3 harness/souvenir_count.py run --out docs/findings/trip-4-3-raw.jsonl --list None:0,HotSauce:1,HotSauce:3 --seeds 40 --from 1 --at 4
    python3 harness/souvenir_count.py summary --in docs/findings/trip-4-3-raw.jsonl
"""
import argparse, csv, json, os, pathlib, subprocess, sys, time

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

PRIORITY_ORDER = [
    # 1. Curios2 with a price (10)
    "PaperCrown", "WaspNest", "GlassDuck", "SundaeDash", "PawnShark",
    "FireworkCrate", "GooseInTheBack", "DiscountGas", "Megaphone", "BlackCat",
    # 2. Curios2 only good (10)
    "LawnSprinkler", "Tuba", "Dominoes", "YoYo", "WateringCan",
    "FortuneCookie", "JackInTheBox", "TrafficCone", "TinCans", "HulaHoop",
    # 3. Curios1 (20)
    "DiscoKeychain", "RubberChicken", "PicnicBox", "SpareBattery", "NitroSticker",
    "BeachTowel", "Kazoo", "SqueakyHorn", "Pinata", "CampfireMarshmallow",
    "LostSock", "DashCam", "CrystalBall", "BeachUmbrella", "ThermosFlask",
    "BowlingBall", "PlasticFlamingo", "RustyAnchor", "PaperAirplane", "MagnetBell",
    # 4. Original actives & rare outliers (12)
    "GardenGnome", "CrackedWindshield", "SecondSpare", "Trophy", "SpeedTicket",
    "HotSauce", "WhoopeeCushion", "SnowGlobe", "VacuumCleaner", "DuctTape",
    "SpareKey", "GoldenTicket",
    # 5. Dual-stat rares (5)
    "BuoyBell", "CanyonCompass", "ButterCharm", "MoonCheese", "SecretMap",
    # 6. Original passives (13)
    "Bobblehead", "CupHolder", "SpareTire", "BumperSticker", "FuzzyDice",
    "RoofRack", "AirFreshener", "RacingStripes", "JerryCan", "FishingMagnet",
    "CoolBox", "Sunroof", "LuckyPenny",
]

def run_batch(args):
    out_path = pathlib.Path(args.out)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    done, _ = load_existing(out_path)

    items = []
    if args.list:
        for spec in args.list.split(","):
            spec = spec.strip()
            if not spec:
                continue
            name, _, c = spec.partition(":")
            items.append((name, int(c) if c else 1))
    elif args.ordered:
        all_names = [s["Name"] for s in all_souvenirs()]
        order = list(PRIORITY_ORDER) + [n for n in all_names if n not in PRIORITY_ORDER]
        copies_list = [int(x) for x in args.copies.split(",") if x.strip()]
        for n in order:
            for c in copies_list:
                items.append((n, c))
    elif args.slice:
        a, _, b = args.slice.partition(":")
        souvs = all_souvenirs()
        lo = int(a) if a else 0
        hi = int(b) if b else len(souvs)
        copies_list = [int(x) for x in args.copies.split(",") if x.strip()]
        for s in souvs[lo:hi]:
            for c in copies_list:
                items.append((s["Name"], c))
    else:
        sys.exit("Pass --list, --ordered, or --slice")

    t_batch = time.monotonic()
    chunk = max(1, args.chunk)
    with out_path.open("a", encoding="utf-8") as f:
        for name, copies in items:
            missing = [s for s in range(args.start, args.start + args.seeds) if (name, copies, s) not in done]
            if not missing:
                print(f"skip {name} x{copies} (already {args.seeds} seeds)", flush=True)
                continue
            # Split missing seeds into contiguous runs, then into chunks of size `chunk`.
            runs = []
            cur = [missing[0], missing[0]]
            for s in missing[1:]:
                if s == cur[1] + 1:
                    cur[1] = s
                else:
                    runs.append(tuple(cur))
                    cur = [s, s]
            runs.append(tuple(cur))

            stopped = False
            for lo, hi in runs:
                s = lo
                while s <= hi:
                    if args.max_minutes > 0 and (time.monotonic() - t_batch) >= args.max_minutes * 60.0:
                        print(f"budget reached ({args.max_minutes:.1f}m), stopping before {name} x{copies} seed {s}", flush=True)
                        stopped = True
                        break
                    cnt = min(chunk, hi - s + 1)
                    t0 = time.monotonic()
                    env = {
                        **os.environ,
                        "SOUV_NAME": name,
                        "SOUV_COPIES": str(copies),
                        "SOUV_SEEDS": str(cnt),
                        "SOUV_FROM": str(s),
                        "SOUV_AT": str(args.at),
                        "SOUV_SECONDS": str(args.seconds),
                        "SOUV_REPO": str(REPO),
                    }
                    proc = subprocess.Popen(
                        [str(PLAY), "tripmore", str(REPO), "souvenirs"],
                        env=env, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, text=True, bufsize=1
                    )
                    added = 0
                    wins = 0
                    assert proc.stdout is not None
                    for line in proc.stdout:
                        line = line.rstrip("\r\n")
                        if line.startswith("{"):
                            r = json.loads(line)
                            k = (r["souvenir"], int(r["copies"]), int(r["seed"]))
                            if k not in done:
                                done.add(k)
                                f.write(line + "\n")
                                f.flush()
                                added += 1
                                wins += int(bool(r.get("won")))
                    rc = proc.wait()
                    dt = time.monotonic() - t0
                    print(f"done {name} x{copies} seeds {s}..{s+cnt-1}: +{added} rows ({wins}/{added} wins) in {dt:.1f}s (exit {rc})", flush=True)
                    s += cnt
                if stopped:
                    break
            if stopped:
                break

def summarize(args):
    _, rows = load_existing(pathlib.Path(args.inp))
    by = {}
    for r in rows:
        by.setdefault((r["souvenir"], int(r["copies"])), []).append(r)

    base = by.get(("None", 0), [])
    base_by_seed = {int(r["seed"]): r for r in base}
    base_win = 100.0 * sum(1 for r in base if r["won"]) / max(len(base), 1)
    base_burn = sum(r.get("burnDealt", 0.0) for r in base) / max(len(base), 1)
    base_ranks = sum(r["ranksDealt"] for r in base) / max(len(base), 1)
    base_heal = sum(r["healedTotal"] for r in base) / max(len(base), 1)
    base_dealt = sum(r["totalDealt"] for r in base) / max(len(base), 1)

    print(f"Baseline (None x0, n={len(base)}): win={base_win:.1f}%, mean_dealt={base_dealt:.0f}, mean_heal={base_heal:.0f}, burnDealt={base_burn:.0f}, ranksDealt={base_ranks:.0f}")
    print(f"{'Souvenir':22s} {'x':>2s} {'n':>3s} {'Win%':>6s} {'dWin':>6s} {'+W/-L':>7s} {'Dmg%':>6s} {'Trig/m':>7s} {'HealHP':>7s} {'dHeal':>7s} {'SelfH':>6s} {'Bad/m':>6s}")
    print("-" * 99)
    for (name, copies), grp in sorted(by.items(), key=lambda kv: (kv[0][0] != "None", kv[0][0], kv[0][1])):
        n = len(grp)
        win = 100.0 * sum(1 for r in grp if r["won"]) / n
        matched = [(r, base_by_seed[int(r["seed"])]) for r in grp if int(r["seed"]) in base_by_seed]
        m_win = 100.0 * sum(1 for _, b in matched if b["won"]) / len(matched) if matched else base_win
        m_heal = sum(b["healedTotal"] for _, b in matched) / len(matched) if matched else base_heal
        plus_w = sum(1 for r, b in matched if r["won"] and not b["won"])
        minus_l = sum(1 for r, b in matched if not r["won"] and b["won"])
        dwin = win - m_win
        dmg_shares = []
        for r in grp:
            tot = max(r["totalDealt"], 1.0)
            direct = r["directDealt"]
            if name in ("HotSauce", "NitroSticker"):
                direct += max(0.0, r.get("burnDealt", 0.0) - base_burn)
            elif name == "ThermosFlask":
                direct += max(0.0, r["ranksDealt"] - base_ranks) + max(0.0, r.get("burnDealt", 0.0) - base_burn)
            dmg_shares.append(100.0 * direct / tot)
        dmg_pct = sum(dmg_shares) / n
        trig_m = sum(r["triggers"] / max(r["seconds"] / 60.0, 0.1) for r in grp) / n
        sheal = sum(r["souvHealed"] for r in grp) / n
        dheal = sum(r["healedTotal"] for r in grp) / n - m_heal
        selfh = sum(r.get("selfHurt", 0.0) for r in grp) / n
        bad_m = sum(r.get("curioBad", 0) / max(r["seconds"] / 60.0, 0.1) for r in grp) / n
        flips = f"+{plus_w}/-{minus_l}"
        print(f"{name:22s} {copies:2d} {n:3d} {win:5.1f}% {dwin:+5.1f}% {flips:>7s} {dmg_pct:5.2f}% {trig_m:7.2f} {sheal:7.0f} {dheal:+7.0f} {selfh:6.0f} {bad_m:6.2f}")

def print_markdown(args):
    _, rows = load_existing(pathlib.Path(args.inp))
    by = {}
    for r in rows:
        by.setdefault((r["souvenir"], int(r["copies"])), []).append(r)

    base = by.get(("None", 0), [])
    if not base:
        sys.exit("No baseline (None x0) rows yet.")
    base_by_seed = {int(r["seed"]): r for r in base}
    base_win = 100.0 * sum(1 for r in base if r["won"]) / len(base)
    base_burn = sum(r.get("burnDealt", 0.0) for r in base) / len(base)
    base_ranks = sum(r["ranksDealt"] for r in base) / len(base)
    base_heal = sum(r["healedTotal"] for r in base) / len(base)
    base_dealt = sum(r["totalDealt"] for r in base) / len(base)

    sets_map = {}
    for row in csv.DictReader((REPO / "data" / "trip_sets.csv").open(encoding="utf-8-sig")):
        for m in row["Members"].split():
            sets_map.setdefault(m, []).append(row["Name"])

    lines = []
    all_names = [s["Name"] for s in all_souvenirs()]
    c4 = sum(1 for n in all_names for c in (1, 3) if len(by.get((n, c), [])) >= 4)
    c40 = sum(1 for n in all_names for c in (1, 3) if len(by.get((n, c), [])) >= 40)
    lines.append(f"Baseline (`None x0`, n={len(base)}): **{base_win:.1f}% wins** ({sum(1 for r in base if r['won'])}/{len(base)}), mean damage {base_dealt:.0f}, mean total healed {base_heal:.0f} HP. Coverage: **{c4}/140** souvenir configs with >=4 seeds, **{c40}/140** with 40 seeds.\n")
    lines.append("| Souvenir | R | Sets | n(1/3) | 1x Win% (Δ) | 1x Dmg% | 1x Trig/m | 1x Heal | 1x Self | 3x Win% (Δ) | 3x Dmg% | 3x Trig/m | 3x Heal | 3x Self |")
    lines.append("|---|---:|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|")

    def stats(name, copies):
        grp = by.get((name, copies), [])
        if not grp:
            return None
        n = len(grp)
        win = 100.0 * sum(1 for r in grp if r["won"]) / n
        matched_base = [base_by_seed[int(r["seed"])] for r in grp if int(r["seed"]) in base_by_seed]
        m_win = 100.0 * sum(1 for r in matched_base if r["won"]) / len(matched_base) if matched_base else base_win
        dwin = win - m_win
        dmg_shares = []
        for r in grp:
            tot = max(r["totalDealt"], 1.0)
            direct = r["directDealt"]
            if name in ("HotSauce", "NitroSticker"):
                direct += max(0.0, r.get("burnDealt", 0.0) - base_burn)
            elif name == "ThermosFlask":
                direct += max(0.0, r["ranksDealt"] - base_ranks) + max(0.0, r.get("burnDealt", 0.0) - base_burn)
            dmg_shares.append(100.0 * direct / tot)
        dmg_pct = sum(dmg_shares) / n
        trig_m = sum(r["triggers"] / max(r["seconds"] / 60.0, 0.1) for r in grp) / n
        sheal = sum(r["souvHealed"] for r in grp) / n
        selfh = sum(r.get("selfHurt", 0.0) for r in grp) / n
        return (n, win, dwin, dmg_pct, trig_m, sheal, selfh)

    for s in all_souvenirs():
        name = s["Name"]
        s1 = stats(name, 1)
        s3 = stats(name, 3)
        if not s1 and not s3:
            continue
        r = s["Rarity"]
        st = ",".join(sets_map.get(name, [])) or "-"
        nstr = f"{s1[0] if s1 else 0}/{s3[0] if s3 else 0}"
        f1 = f"{s1[1]:.1f}% ({s1[2]:+.1f})" if s1 else "-"
        d1 = f"{s1[3]:.2f}%" if s1 else "-"
        t1 = f"{s1[4]:.2f}" if s1 else "-"
        h1 = f"{s1[5]:.0f}" if s1 else "-"
        sh1 = f"{s1[6]:.0f}" if s1 else "-"
        f3 = f"{s3[1]:.1f}% ({s3[2]:+.1f})" if s3 else "-"
        d3 = f"{s3[3]:.2f}%" if s3 else "-"
        t3 = f"{s3[4]:.2f}" if s3 else "-"
        h3 = f"{s3[5]:.0f}" if s3 else "-"
        sh3 = f"{s3[6]:.0f}" if s3 else "-"
        lines.append(f"| `{name}` | {r} | {st} | {nstr} | {f1} | {d1} | {t1} | {h1} | {sh1} | {f3} | {d3} | {t3} | {h3} | {sh3} |")

    text = "\n".join(lines) + "\n"
    if args.write:
        doc = pathlib.Path(args.write)
        cur = doc.read_text(encoding="utf-8")
        marker = "## Measured Results"
        idx = cur.find(marker)
        if idx >= 0:
            nl = cur.find("\n", idx)
            head = cur[:nl + 1] if nl >= 0 else cur + "\n"
            doc.write_text(head + "\n" + text, encoding="utf-8")
        else:
            doc.write_text(cur + "\n" + marker + "\n\n" + text, encoding="utf-8")
        print(f"Updated {doc} ({len(lines) - 3} souvenir rows, baseline n={len(base)})")
    else:
        print(text, end="")

def analyze(args):
    _, rows = load_existing(pathlib.Path(args.inp))
    by = {}
    for r in rows:
        by.setdefault((r["souvenir"], int(r["copies"])), []).append(r)
    base = by.get(("None", 0), [])
    if not base:
        sys.exit("No baseline yet.")
    base_by_seed = {int(r["seed"]): r for r in base}
    base_burn = sum(r.get("burnDealt", 0.0) for r in base) / len(base)
    base_ranks = sum(r["ranksDealt"] for r in base) / len(base)

    recs = []
    for (name, copies), grp in by.items():
        if name == "None":
            continue
        n = len(grp)
        win = 100.0 * sum(1 for r in grp if r["won"]) / n
        mb = [base_by_seed[int(r["seed"])] for r in grp if int(r["seed"]) in base_by_seed]
        mwin = 100.0 * sum(1 for r in mb if r["won"]) / len(mb) if mb else 0.0
        dwin = win - mwin
        dmg_shares = []
        for r in grp:
            tot = max(r["totalDealt"], 1.0)
            direct = r["directDealt"]
            if name in ("HotSauce", "NitroSticker"):
                direct += max(0.0, r.get("burnDealt", 0.0) - base_burn)
            elif name == "ThermosFlask":
                direct += max(0.0, r["ranksDealt"] - base_ranks) + max(0.0, r.get("burnDealt", 0.0) - base_burn)
            dmg_shares.append(100.0 * direct / tot)
        recs.append({
            "name": name, "copies": copies, "n": n,
            "win": win, "dwin": dwin,
            "dmg": sum(dmg_shares) / n,
            "trig": sum(r["triggers"] / max(r["seconds"] / 60.0, 0.1) for r in grp) / n,
            "heal": sum(r["souvHealed"] for r in grp) / n,
            "self": sum(r.get("selfHurt", 0.0) for r in grp) / n,
            "bad": sum(r.get("curioBad", 0) / max(r["seconds"] / 60.0, 0.1) for r in grp) / n,
        })
    print("=== Top 12 by dWin ===")
    for x in sorted(recs, key=lambda r: (-r["dwin"], -r["dmg"]))[:12]:
        print(f"  {x['name']:20s} x{x['copies']} (n={x['n']:2d}): win={x['win']:5.1f}% ({x['dwin']:+5.1f}%) dmg={x['dmg']:5.2f}% trig={x['trig']:5.2f}/m heal={x['heal']:5.0f} self={x['self']:4.0f}")
    print("=== Bottom 12 by dWin ===")
    for x in sorted(recs, key=lambda r: (r["dwin"], -x["self"]))[:12]:
        print(f"  {x['name']:20s} x{x['copies']} (n={x['n']:2d}): win={x['win']:5.1f}% ({x['dwin']:+5.1f}%) dmg={x['dmg']:5.2f}% trig={x['trig']:5.2f}/m heal={x['heal']:5.0f} self={x['self']:4.0f}")
    print("=== Top 12 by Damage Share ===")
    for x in sorted(recs, key=lambda r: -r["dmg"])[:12]:
        if x["dmg"] > 0:
            print(f"  {x['name']:20s} x{x['copies']} (n={x['n']:2d}): dmg={x['dmg']:5.2f}% win={x['win']:5.1f}% ({x['dwin']:+5.1f}%) trig={x['trig']:5.2f}/m")
    print("=== Top 12 by Souvenir Heal HP ===")
    for x in sorted(recs, key=lambda r: -r["heal"])[:12]:
        if x["heal"] > 0:
            print(f"  {x['name']:20s} x{x['copies']} (n={x['n']:2d}): heal={x['heal']:5.0f} win={x['win']:5.1f}% ({x['dwin']:+5.1f}%) trig={x['trig']:5.2f}/m")

def main():
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    r = sub.add_parser("run")
    r.add_argument("--out", default="docs/findings/trip-4-3-raw.jsonl")
    r.add_argument("--list", default="")
    r.add_argument("--ordered", action="store_true")
    r.add_argument("--slice", default="")
    r.add_argument("--copies", default="1,3")
    r.add_argument("--seeds", type=int, default=40)
    r.add_argument("--from", dest="start", type=int, default=1)
    r.add_argument("--at", type=int, default=4)
    r.add_argument("--chunk", type=int, default=8)
    r.add_argument("--seconds", type=float, default=1340.0)
    r.add_argument("--max-minutes", type=float, default=0.0)
    s = sub.add_parser("summary")
    s.add_argument("--in", dest="inp", default="docs/findings/trip-4-3-raw.jsonl")
    m = sub.add_parser("markdown")
    m.add_argument("--in", dest="inp", default="docs/findings/trip-4-3-raw.jsonl")
    m.add_argument("--write", default="")
    a = sub.add_parser("analyze")
    a.add_argument("--in", dest="inp", default="docs/findings/trip-4-3-raw.jsonl")
    args = ap.parse_args()
    if args.cmd == "run":
        run_batch(args)
    elif args.cmd == "markdown":
        print_markdown(args)
    elif args.cmd == "analyze":
        analyze(args)
    else:
        summarize(args)

if __name__ == "__main__":
    main()
