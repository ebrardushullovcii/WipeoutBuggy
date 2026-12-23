"""Turns a pile of rounds into answers: how often it's won, what did the damage, where they got through, and how sure that is."""
import math
from collections import Counter, defaultdict

import scenario

Z = 1.96  # 95 percent


def mean(v):
    v = list(v)
    return sum(v) / len(v) if v else 0.0


def spread(v):
    """How far the average may be off, 95 percent of the time."""
    v = list(v)
    if len(v) < 2:
        return math.inf
    m = mean(v)
    return Z * math.sqrt(sum((x - m) ** 2 for x in v) / (len(v) - 1) / len(v))


def share(k, n):
    """A win rate with its range (Wilson)."""
    if not n:
        return 0, 0, 1
    p, z = k / n, Z * Z
    mid, half = (p + z / 2 / n) / (1 + z / n), Z / (1 + z / n) * math.sqrt(p * (1 - p) / n + z / 4 / n / n)
    return p, max(mid - half, 0), min(mid + half, 1)


def between(k1, n1, k2, n2):
    """How much two win rates differ, with the range (Newcombe)."""
    p1, l1, u1 = share(k1, n1)
    p2, l2, u2 = share(k2, n2)
    d = p2 - p1
    return d, d - math.sqrt((p2 - l2) ** 2 + (u1 - p1) ** 2), d + math.sqrt((u2 - p2) ** 2 + (p1 - l1) ** 2)


def enough(half):
    """Rounds for each side until a difference of this much stands out."""
    return math.ceil(2 * 0.25 * (Z + 0.84) ** 2 / half ** 2)


def won(r):
    return r.get("result") == "won"


ENDS = {"won": "won", "tank burst": "lost the tank", "car wrecked": "lost the car", "took too long": "stuck", "the world stands still for good": "stuck", "time is up": "time up"}


def tower_costs(tables):
    """What a tower with these tiers is worth in XP, whether its upgrades were paid or free."""
    t = tables.get("towers")
    at = {h: i for i, h in enumerate(t[0])}
    cost = {r[0]: (float(r[at["BuildXp"]]), r[at["PathA"]], r[at["PathB"]]) for r in t[1:]}
    u = tables.get("tower_upgrades")
    ut = {h: i for i, h in enumerate(u[0])}
    ups = {(r[ut["Tower"]], r[ut["Path"]], int(r[ut["Tier"]])): float(r[ut["XpCost"]]) for r in u[1:]}

    def worth(text):
        kind, _, tiers = text.partition(" ")
        if kind not in cost:
            return kind, 0.0
        a, b = (int(x) for x in tiers.split("/"))
        base, pa, pb = cost[kind]
        return kind, base + sum(ups.get((kind, pa, i), 0) for i in range(1, a + 1)) + sum(ups.get((kind, pb, i), 0) for i in range(1, b + 1))
    return worth


# What the owner wants at the end of a map (23 December): about 30 towers, half of them fully upgraded and the rest about half,
# and on the car about 4 weapons with their mini evolution, or 1 or 2 merged ones.
WANTED = {"towers": 30, "full": 15, "half": 15, "evolved": 4, "merged": 1}


def wanted_cost(tables):
    """What those towers cost at these prices, if nothing came for free: an average tower, half of them at 6/2 and half at 3/1."""
    worth, kinds = tower_costs(tables), ("WaterCannon", "Freezer", "GiantFan", "LightningTower")
    return sum(WANTED["full"] * worth(k + " 6/2")[1] + WANTED["half"] * worth(k + " 3/1")[1] for k in kinds) / len(kinds)


def look(job, rows):
    """The numbers of one variant."""
    fine = [r for r in rows if r.get("result") not in ("crashed", "couldn't start", "took too long to work out")]
    n, k = len(fine), sum(won(r) for r in fine)
    out = {"name": job["name"], "rounds": n, "broken": len(rows) - n, "won": k, "win_rate": share(k, n), "ends": Counter(ENDS.get(r["result"], r["result"]) for r in fine), "notes": Counter(x.split(": ", 1)[-1] for r in rows for x in r.get("notes", []))}
    if not n:
        return out
    out["same"] = [(r["seed"], r.get("seconds"), r.get("tank_lost"), r.get("car_lost"), r.get("car_damage"), r.get("tower_damage")) for r in fine]
    out["timed"] = bool(job.get("seconds"))
    out["lost_in"] = Counter(r["wave"] for r in fine if not won(r))
    for key in ("tank", "car", "least_car", "seconds", "kills", "peak", "car_damage", "tower_damage", "item_damage", "tank_lost", "car_lost", "xp_earned", "xp_left", "chests", "repairs", "knocked_out", "resets", "speed", "air_percent"):
        out[key] = (mean(r.get(key, 0) or 0 for r in fine), spread(r.get(key, 0) or 0 for r in fine))
    stand = [[sum(map(int, t.split()[1].split("/"))) for t in r.get("towers", [])] for r in fine]
    out["built"], out["tiers"] = (mean(map(len, stand)), spread(map(len, stand))), (sum(map(sum, stand)) / max(sum(map(len, stand)), 1), 0)
    # ---- who did the damage. The car's by weapon, the towers' by kind
    by, carried, cost, builds = defaultdict(float), Counter(), defaultdict(float), Counter()
    worth = tower_costs(tables_of(job))
    for r in fine:
        for a, v in (r.get("damage_by") or {}).items():
            by[a] += v / n
        for a, v in (r.get("tower_damage_by") or {}).items():
            by["tower " + a] += v / n
        for c in r.get("carries", []):
            carried[c.split()[0]] += 1
        for t in r.get("towers", []):
            kind, xp = worth(t)
            cost[kind] += xp / n
            builds[kind] += 1
    ends = [r["stood"][-1][1:] for r in fine if r.get("stood")]
    out["stood"] = [mean(e[i] for e in ends) for i in range(6)] if ends else None
    out["car_there"] = sum(e[4] >= WANTED["evolved"] or e[5] >= WANTED["merged"] for e in ends)
    by_wave = defaultdict(list)
    for r in fine:
        for s in r.get("stood", []):
            by_wave[s[0]].append(s[1:])
    out["stood_by"] = {w: [mean(s[i] for s in v) for i in (0, 1, 2, 4, 5)] for w, v in sorted(by_wave.items())}
    out["wanted_cost"] = wanted_cost(tables_of(job))
    out["damage_by"] = dict(sorted(by.items(), key=lambda x: -x[1]))
    out["carried"], out["tower_xp"], out["towers"] = carried, dict(cost), {a: b / n for a, b in builds.items()}
    # ---- what went well with what
    out["with"] = {}
    for c in carried:
        has = [won(r) for r in fine if any(x.split()[0] == c for x in r.get("carries", []))]
        hasnt = [won(r) for r in fine if not any(x.split()[0] == c for x in r.get("carries", []))]
        if len(has) >= 5 and len(hasnt) >= 5:
            out["with"][c] = between(sum(hasnt), len(hasnt), sum(has), len(has))
    for key in ("tank_lost_by", "car_lost_by"):
        t = defaultdict(float)
        for r in fine:
            for a, v in (r.get(key) or {}).items():
                t[a] += v / n
        out[key] = dict(sorted(t.items(), key=lambda x: -x[1]))
    # ---- wave by wave
    waves = defaultdict(list)
    for r in fine:
        for w in r.get("waves", []):
            waves[w["wave"]].append(w)
    out["waves"] = []
    for w, rs in sorted(waves.items()):
        m = len(rs)
        reached, dealt, tank, car = Counter(), Counter(), Counter(), Counter()
        for x in rs:
            reached.update(x.get("reached_tank") or {})
            dealt.update(x.get("done_by") or {})
            tank.update(x.get("tank_lost_by") or {})
            car.update(x.get("car_lost_by") or {})
        fell = [sum(x["fell_at"][i] for x in rs if x.get("fell_at")) / m for i in range(10)]
        out["waves"].append({"wave": w, "rounds": m, "fell_at": fell, **{key: mean(x.get(key, 0) or 0 for x in rs) for key in ("seconds", "tank_from", "tank_to", "tank_lost", "car_to", "car_lost", "kills", "peak", "xp_earned", "xp_to", "repairs", "towers_out", "chests")},
                             "reached": {a: v / m for a, v in reached.most_common()}, "done_by": {a: v / m for a, v in dealt.most_common()}, "tank_by": {a: v / m for a, v in tank.most_common()}, "car_by": {a: v / m for a, v in car.most_common()}})
    return out


def tables_of(job):
    import csv, io
    t = scenario.Tables()
    for f, text in job.get("files", {}).items():
        t.rows[f[:-4]] = [r for r in csv.reader(io.StringIO(text)) if r]
    return t


def pct(p):
    return f"{p * 100:.0f}%"


def top(d, n=5, whole=None):
    whole = whole or sum(d.values()) or 1
    return ", ".join(f"{a} {v / whole * 100:.0f}%" for a, v in list(d.items())[:n] if v / whole >= 0.005)


def show(s, got, waves=False):
    print(f"\n{s['title']}")
    print("=" * len(s["title"]))
    all_ = [look(job, rows) for job, rows in got]
    for x in all_:
        print()
        one(x, waves or len(all_) == 1)
    if len(all_) > 1:
        print("\nSide by side")
        table(all_)
        print()
        for x in all_[1:]:
            compare(all_[0], x)
    return all_


def one(x, waves):
    n = x["rounds"]
    p, lo, hi = x["win_rate"]
    if x.get("timed"):
        up = x["ends"].get("time up", 0)
        print(f"{x['name']}: {n} rounds, stopped after a while. The tank and the car still stood in {up + x['won']} of them")
    else:
        print(f"{x['name']}: won {x['won']} of {n} rounds, {pct(p)}. The true rate is between {pct(lo)} and {pct(hi)}")
    if x["broken"]:
        print(f"  {x['broken']} rounds broke off and don't count")
    for note, k in x["notes"].most_common(4):
        print(f"  Note, {k} times: {note}")
    if not n:
        return
    lost = {k: v for k, v in x["ends"].items() if k != "won" and not (x["timed"] and k == "time up")}
    if lost:
        print("  Otherwise: " + ", ".join(f"{v} {k}" for k, v in lost.items()) + ". In wave " + ", ".join(f"{w} ({k})" for w, k in sorted(x["lost_in"].items())))
    print(f"  At the end: tank {x['tank'][0]:.0f}%, car {x['car'][0]:.0f} health, at its lowest {x['least_car'][0]:.0f}%. {x['seconds'][0] / 60:.1f} minutes, {x['kills'][0]:.0f} beaten, at most {x['peak'][0]:.0f} at once")
    whole = x["car_damage"][0] + x["tower_damage"][0] + x["item_damage"][0]
    if whole:
        print(f"  Damage: car {pct(x['car_damage'][0] / whole)}, towers {pct(x['tower_damage'][0] / whole)}, items {pct(x['item_damage'][0] / whole)} of {whole:,.0f}")
        print(f"  Most of it: {top(x['damage_by'], 8)}")
    if x["tower_xp"]:
        print("  Damage for each XP a tower is worth: " + ", ".join(f"{a} {x['damage_by'].get('tower ' + a, 0) / c:.1f}" for a, c in sorted(x["tower_xp"].items(), key=lambda k: -x["damage_by"].get("tower " + k[0], 0) / max(k[1], 1)) if c))
    if x["built"][0]:
        print(f"  Towers: {x['built'][0]:.0f} at the end with {x['tiers'][0]:.1f} upgrades each, {x['xp_left'][0]:,.0f} of {x['xp_earned'][0]:,.0f} XP unspent")
    if x["stood"] and not x["timed"]:
        n, full, half, low, evolved, merged = x["stood"]
        print(f"  Against the target: {n:.0f} of {WANTED['towers']} towers, {full:.1f} of {WANTED['full']} full, {half:.1f} half, {low:.1f} low. On the car {evolved:.1f} of {WANTED['evolved']} evolved weapons, {merged:.1f} merged, enough in {x['car_there']} of {x['rounds']} rounds")
        print(f"  Those towers are worth {sum(x['tower_xp'].values()):,.0f} XP with their free upgrades, the target's {x['wanted_cost']:,.0f}")
    if x["tank_lost_by"]:
        print(f"  The tank lost {x['tank_lost'][0]:.0f} to {top(x['tank_lost_by'])}")
    if x["car_lost_by"]:
        print(f"  The car lost {x['car_lost'][0]:.0f} to {top(x['car_lost_by'])}")
    fell = [sum(w["fell_at"][i] * w["rounds"] for w in x["waves"]) for i in range(10)]
    if sum(fell):
        print("  They fell, in tenths of the road from the sea to the tank: " + " ".join(pct(v / sum(fell)) for v in fell))
    if waves and x["waves"]:
        if x["stood"] and not x["timed"]:
            print("  Towers (full, half) and evolved + merged weapons after each wave: " + ", ".join(f"{w} {a:.0f} ({b:.0f}, {c:.0f}) {d:.0f}+{e:.0f}" for w, (a, b, c, d, e) in x["stood_by"].items()))
        print("  Wave  rounds  seconds  beaten  at once  tank after  car after  XP earned  XP left  last fifth  who got to the tank")
        for w in x["waves"]:
            print(f"  {w['wave']:4}  {w['rounds']:6}  {w['seconds']:7.0f}  {w['kills']:6.0f}  {w['peak']:7.0f}  {w['tank_to']:9.0f}%  {w['car_to']:9.0f}  {w['xp_earned']:9.0f}  {w['xp_to']:7.0f}  {pct(sum(w['fell_at'][8:]) / (sum(w['fell_at']) or 1)):>10}  " + ", ".join(f"{v:.1f} {a}" for a, v in list(w["reached"].items())[:3] if v >= 0.05))
            if w["tank_lost"] >= 1:
                print(f"{'':56}the tank lost {w['tank_lost']:.0f} to {top(w['tank_by'], 4)}")


def table(all_):
    width = max(len(x["name"]) for x in all_) + 2
    print(f"{'':{width}}  won    range      tank left  car lowest  tank lost  car lost  minutes  car's share of damage")
    for x in all_:
        if not x["rounds"]:
            print(f"{x['name']:{width}}  no rounds")
            continue
        p, lo, hi = x["win_rate"]
        whole = (x["car_damage"][0] + x["tower_damage"][0] + x["item_damage"][0]) or 1
        print(f"{x['name']:{width}} {pct(p):>4}  {pct(lo):>4}-{pct(hi):<4}  {x['tank'][0]:8.0f}%  {x['least_car'][0]:9.0f}%  {x['tank_lost'][0]:9.0f}  {x['car_lost'][0]:8.0f}  {x['seconds'][0] / 60:7.1f}  {pct(x['car_damage'][0] / whole):>6}")


def compare(a, b):
    """In words, and only what the rounds really show."""
    if not a["rounds"] or not b["rounds"]:
        return
    if a["same"] == b["same"]:
        print(f"{b['name']} against {a['name']}: every round is exactly the same, so this change does nothing at all here. Maybe another table counts, for example garage_stats instead of cars.")
        return
    few = min(a["rounds"], b["rounds"]) < 8
    d, lo, hi = between(a["won"], a["rounds"], b["won"], b["rounds"])
    text = f"{b['name']} against {a['name']}: "
    if a["timed"]:
        text = text.rstrip()
    elif lo > 0 or hi < 0:
        text += f"won {abs(d) * 100:.0f} points {'more' if d > 0 else 'less'} often, between {abs(lo if d > 0 else hi) * 100:.0f} and {abs(hi if d > 0 else lo) * 100:.0f}." + (" With so few rounds that's only a hint." if few else " That's not chance.")
    else:
        text += f"{'won just as often' if not d else 'the difference in wins could be chance'} ({d * 100:+.0f} points, anything from {lo * 100:+.0f} to {hi * 100:+.0f}). To see a difference of 10 points it takes about {enough(0.1)} rounds each."
    print(text)
    sure = []
    for key, name in (("built", "towers"), ("tank", "tank left"), ("least_car", "car at its lowest"), ("tank_lost", "tank lost"), ("car_lost", "car lost"), ("seconds", "seconds"), ("car_damage", "car's damage"), ("tower_damage", "towers' damage"), ("xp_earned", "XP earned"), ("kills", "beaten")):
        (m1, s1), (m2, s2) = a[key], b[key]
        if abs(m2 - m1) > math.hypot(s1, s2) and abs(m2 - m1) > 0.02 * max(abs(m1), 1):
            sure.append(f"{name} {m1:,.0f} to {m2:,.0f}")
    if sure:
        print(("  A hint at most, with so few rounds: " if few else "  Not chance: ") + ", ".join(sure))
    elif a["timed"]:
        print("  Everything else could be chance. More rounds would show smaller differences.")
