"""What thousands of rounds from mixes.py say, in tables and as numbers.json.

Every choice is measured the same way: how much more often did the rounds with it win than all rounds of the same kind on the same map and difficulty? The mixes are thrown together by chance, so everything else evens out.
"""
import hashlib, itertools, json, math
from collections import defaultdict

from mixes import HOLDS, LEVELS, MAPS, PLAN, mix_key

GROUPS = ("random", "average", "good", "turned", "anywhere", "lean", "clam", "planner", "sense", "pair", "alone", "nonsense")


def mean(l):
    l = list(l)
    return sum(l) / len(l) if l else 0


def by(done, f):
    out = defaultdict(list)
    for r in done:
        out[f(r)].append(r)
    return out


def won(l):
    """Won out of 100, and how far off that may be (two times out of three it's less)."""
    p = mean(r["won"] for r in l)
    return {"won": round(100 * p, 1), "give": round(100 * math.sqrt(max(p * (1 - p), 0.25 / (len(l) + 1)) / max(1, len(l))), 1), "rounds": len(l)}


def edges(done):
    """How much better than usual for its kind of player, map and difficulty every round went, in points out of 100."""
    usual = {k: mean(r["won"] for r in l) for k, l in by(done, lambda r: (r["group"], r["map"], r["difficulty"])).items()}
    return {id(r): 100 * (r["won"] - usual[r["group"], r["map"], r["difficulty"]]) for r in done}


def edge(l, e):
    """The rounds of one mix belong together, so the mixes are what's counted for the doubt."""
    if not l:
        return None
    m, each = mean(e[id(r)] for r in l), by(l, mix_key)
    off = math.sqrt(sum(sum(e[id(r)] - m for r in x) ** 2 for x in each.values())) / len(l)
    return {"points": round(m, 1), "give": round(off, 1), "rounds": len(l), "mixes": len(each)}


def choice(done, e, f):
    return {str(k): edge(l, e) for k, l in by(done, f).items() if k is not None and len(l) >= 20}


def numbers(done, exact):
    done = [r for r in done if not r.get("broken")]
    free = [r for r in done if r["group"] == "sense"]
    e = edges(done)
    out = {"rounds": len(done), "mixes": len(by(done, mix_key))}
    out["players"] = {g: {l: {**won(x), "maps": {m: won([r for r in x if r["map"] == m])["won"] for m in MAPS if any(r["map"] == m for r in x)}, "wave": round(mean(r["wave"] for r in x), 1), "stood": [round(mean(r["stood"][i] for r in x), 1) for i in range(6)], "car": round(100 * mean(r["car_share"] for r in x)),
                              "ram": round(100 * mean(r["damage_by"].get("Ram", 0) / (sum(r["damage_by"].values()) + sum(r["tower_damage_by"].values()) or 1) for r in x), 1)}
                          for l in LEVELS if (x := [r for r in done if r["group"] == g and r["difficulty"] == l])} for g in GROUPS}
    held = [sum(r["held"][i] for r in done if r["difficulty"] == "Medium" and r["group"] in ("sense", "average", "planner")) for i in range(4)]
    out["sides"] = {"sides": held[0], "car alone": round(100 * held[1] / max(1, held[0]), 1), "one tower": round(100 * held[2] / max(1, held[0]), 1), "two towers": round(100 * held[3] / max(1, held[0]), 1)}
    lost = defaultdict(int)
    for r in done:
        if not r["won"] and r["difficulty"] == "Medium" and r["group"] in ("average", "sense"):
            lost[r["result"]] += 1
    out["lost to"] = dict(lost)
    # Towers: in mixes, alone, each path, and what one of them does compared with the others of the same round
    towers, open_ = {}, [r for r in done if r["group"] in ("sense", "average", "random", "planner", "nonsense", *PLAN)]
    for k in sorted({k for r in done for k in r["mix"]["kinds"]}):
        with_ = [r for r in open_ if k in r["mix"]["kinds"]]
        rate = []
        for r in with_:
            n, s = r["earned"].get(k, [0, 0])
            all_n, all_s = sum(x[0] for x in r["earned"].values()), sum(x[1] for x in r["earned"].values())
            if n and all_s and all_n >= 8:
                rate.append(s / n / (all_s / all_n))
        solo = [r for r in done if r["group"] == "alone" and r["mix"]["kinds"] == [k]]
        towers[k] = {"in mixes": edge(with_, e), "alone": {l: won(x) for l in ("Medium", "Hard") if (x := [r for r in solo if r["difficulty"] == l])}, "a": edge([r for r in with_ if r["mix"]["paths"][k] == "a"], e), "b": edge([r for r in with_ if r["mix"]["paths"][k] == "b"], e), "work": round(mean(rate), 2)}
    out["towers"] = towers
    out["for their price"] = phases(open_)
    pairs = {}
    for a, b in itertools.combinations(sorted(towers), 2):
        l = [r for r in open_ if a in r["mix"]["kinds"] and b in r["mix"]["kinds"]]
        own = [r for r in done if r["group"] == "pair" and set(r["mix"]["kinds"]) == {a, b}]
        if len(l) >= 12 or len(own) >= 12:
            x = edge(l + own, e)
            single = sum((towers[k]["in mixes"] or {"points": 0})["points"] for k in (a, b))
            pairs[f"{a}+{b}"] = {**x, "more than each": round(x["points"] - single, 1), "only these two": won([r for r in own if r["difficulty"] == "Medium"])}
    out["pairs"] = pairs
    m = lambda name: lambda r: r["mix"][name]
    holding = [r for r in free if any(k in HOLDS for k in r["mix"]["kinds"]) and any(k not in HOLDS for k in r["mix"]["kinds"])]
    out["choices"] = {"how many towers": choice(free, e, m("towers")), "new towers a wave": choice(free, e, m("per_wave")), "car or towers": choice(free, e, m("split")), "upgrades": choice(free, e, m("order")), "where": choice(free, e, m("place")), "which next": choice(free, e, m("next")), "cards": choice(free, e, m("cards")),
                      "holding towers stand at": choice(holding, e, lambda r: r["mix"]["hold_at"] or "anywhere"), "holding towers near others": choice(holding, e, lambda r: r["mix"]["hold_near"] or "no matter"), "holding kinds": choice(free, e, lambda r: sum(k in HOLDS for k in r["mix"]["kinds"]))}
    wants = [r for r in open_ if r["mix"]["wants"]]
    out["cards wanted"] = {w: edge(l, e) for w in sorted({w for r in wants for w in r["mix"]["wants"]}) if len(l := [r for r in wants if w in r["mix"]["wants"]]) >= 20}
    # What somebody carries at the end also depends on how long they lasted. So this only compares rounds that came at least to wave 12.
    late = [r for r in open_ if r["wave"] >= 12]
    f = edges(late)
    out["carried late"] = {w: edge(l, f) for w in sorted({w for r in late for w in r["carries"]}) if len(l := [r for r in late if w in r["carries"]]) >= 20}
    weapon = defaultdict(list)
    for r in late:
        whole = sum(r["damage_by"].values()) or 1
        for w, v in r["damage_by"].items():
            weapon[w].append(v / whole)
    out["weapon damage"] = {w: {"share": round(100 * mean(v), 1), "rounds": len(v)} for w, v in sorted(weapon.items()) if len(v) >= 20}
    groups = [(k, l) for k, l in by([r for r in done if r["difficulty"] == "Medium" and r["group"] != "nonsense"], mix_key).items() if len(l) >= 3]
    out["always won"] = round(100 * mean(all(r["won"] for r in l) for _, l in groups), 1)
    out["never won"] = round(100 * mean(not any(r["won"] for r in l) for _, l in groups), 1)
    if exact:
        out["agreement"] = agreement(done, [r for r in exact if not r.get("broken")])
    return out


PHASES = ("early", "middle", "late")  # a third of all waves each


def phases(done):
    """How much damage every kind did for what it cost, compared with all towers of the same round in the same waves. 1 is average, 2 is twice as much for the money."""
    out = {}
    for i, name in enumerate(PHASES):
        got, fair, seen = defaultdict(float), defaultdict(float), defaultdict(int)
        for r in done:
            third = r.get("waves", 15) // 3
            waves = (r.get("work") or [])[i * third:(i + 1) * third]
            total = defaultdict(lambda: [0, 0])
            for w in waves:
                for k, (_, worth, damage) in w.items():
                    total[k][0] += worth
                    total[k][1] += damage
            all_worth, all_damage = sum(x[0] for x in total.values()), sum(x[1] for x in total.values())
            if len(total) < 2 or not all_worth or not all_damage:
                continue
            for k, (worth, damage) in total.items():
                # Every round counts the same, however big its crowds were.
                got[k] += damage / all_damage
                fair[k] += worth / all_worth
                seen[k] += 1
        for k in got:
            if fair[k] and seen[k] >= 5:
                out.setdefault(k, {})[name] = {"for its price": round(got[k] / fair[k], 2), "rounds": seen[k]}
    return out


def every(exact):
    """What every tower did in the exact stage, only that one and beside three others."""
    out = {}
    for k, l in by([r for r in exact if r["group"] in ("only", "beside")], lambda r: r["n"]).items():
        only, beside, work = [r for r in l if r["group"] == "only"], [r for r in l if r["group"] == "beside"], []
        for r in beside:
            n, s = r["earned"].get(k, [0, 0])
            others = [v for q, v in r["earned"].items() if q != k]
            if n and (all_s := sum(v[1] for v in others)):
                work.append(s / n / (all_s / sum(v[0] for v in others)))
        out[k] = {"only": {**won(only), "wave": round(mean(r["wave"] for r in only), 1), "stood": round(mean(r["stood"][0] for r in only), 1)}, "beside": {**won(beside), "wave": round(mean(r["wave"] for r in beside), 1)}, "work": round(mean(work), 2),
                  "a": round(mean(r["wave"] + r["won"] for r in l if r["mix"]["paths"][k] == "a"), 1), "b": round(mean(r["wave"] + r["won"] for r in l if r["mix"]["paths"][k] == "b"), 1)}
    return out


def rank(v):
    order, out = sorted(range(len(v)), key=lambda i: v[i]), [0] * len(v)
    for i, j in enumerate(order):
        out[j] = i
    return out


def alike(a, b):
    """1 means the same order, 0 means they have nothing to do with each other."""
    if len(a) < 3:
        return None
    a, b = rank(a), rank(b)
    x, y = mean(a), mean(b)
    whole = math.sqrt(sum((i - x) ** 2 for i in a) * sum((j - y) ** 2 for j in b)) or 1
    return round(sum((i - x) * (j - y) for i, j in zip(a, b)) / whole, 2)


def agreement(done, exact):
    of = {(r["group"], str(r["n"]), r["map"], r["difficulty"], r["seed"]): r for r in done}
    both = [(of[k], r) for r in exact if (k := (r["group"], str(r["n"]), r["map"], r["difficulty"], r["seed"])) in of]
    out = {"rounds": len(both), "same end": round(100 * mean(a["won"] == b["won"] for a, b in both), 1), "waves alike": alike([a["wave"] + a["won"] for a, _ in both], [b["wave"] + b["won"] for _, b in both]), "won": {}}
    for g, l in {**by(both, lambda x: x[1]["difficulty"] + ", " + x[1]["group"]), **by(both, lambda x: x[1]["difficulty"] + ", " + x[1]["map"]), **by(both, lambda x: x[1]["difficulty"])}.items():
        out["won"][g] = {"rough": won([a for a, _ in l])["won"], "exact": won([b for _, b in l])["won"], "wave rough": round(mean(a["wave"] for a, _ in l), 1), "wave exact": round(mean(b["wave"] for _, b in l), 1), "car rough": round(100 * mean(a["car_share"] for a, _ in l)), "car exact": round(100 * mean(b["car_share"] for _, b in l)), "rounds": len(l)}
    # How much one tower of a kind does, compared with the others of the same round
    work = {}
    for i, name in enumerate(("rough", "exact")):
        kinds = defaultdict(list)
        for x in both:
            r = x[i]
            n, s = sum(v[0] for v in r["earned"].values()), sum(v[1] for v in r["earned"].values())
            for k, v in r["earned"].items():
                if n >= 6 and s and v[0]:
                    kinds[k].append(v[1] / v[0] / (s / n))
        work[name] = {k: round(mean(v), 2) for k, v in kinds.items() if len(v) >= 4}
    same = sorted(set(work["rough"]) & set(work["exact"]))
    out["towers alike"] = alike([work["rough"][k] for k in same], [work["exact"][k] for k in same])
    out["one tower does"] = {k: [work["rough"][k], work["exact"][k]] for k in same}
    return out


def sample(done, n):
    """Some rounds of every kind, the same ones every time, for the comparison with the exact stage."""
    done = sorted((r for r in done if r["group"] != "nonsense" and not r.get("broken")), key=lambda r: hashlib.md5(f"{r['seed']} {r['n']}".encode()).hexdigest())
    share = {"average": 0.25, "random": 0.15, "planner": 0.15, "good": 0.1, "sense": 0.25, "alone": 0.1}
    level = {"Easy": 0.1, "Medium": 0.55, "Hard": 0.35}
    out = []
    for g, s in share.items():
        for l, q in level.items():
            out += [r for r in done if r["group"] == g and r["difficulty"] == l][:max(1, round(n * s * q))]
    return out


def extremes(done, n):
    """The best and the worst mixes on Medium, with new dice on every map."""
    e, out = edges(done), []
    # A few lucky rounds don't make a good mix, so few rounds count less.
    score = {k: sum(e[id(r)] for r in l) / (len(l) + 3) for k, l in by([r for r in done if r["group"] in ("sense", "average", "planner", "pair") and not r.get("broken")], mix_key).items()}
    some = {mix_key(r): r for r in done}
    order = sorted(score, key=score.get)
    for k in order[:n] + order[-n:]:
        r = some[k]
        for m in MAPS:
            for turn in range(2):
                out.append({**{x: r[x] for x in ("group", "n", "mix")}, "map": m, "difficulty": "Medium", "seed": int(hashlib.md5(f"again {k} {m} {turn}".encode()).hexdigest()[:7], 16) + 1})
    return out


def table(title, head, lines):
    lines = [[str(x) for x in l] for l in lines]
    if not lines:
        return
    wide = [max(len(l[i]) for l in [head, *lines]) for i in range(len(head))]
    print(f"\n{title}")
    for l in [head, *lines]:
        print("  " + "  ".join(x.ljust(w) if i == 0 else x.rjust(w) for i, (x, w) in enumerate(zip(l, wide))))


def points(x):
    return ["-", "-", "0"] if not x else [f"{x['points']:+.0f}", f"±{x['give']:.0f}", x["rounds"]]


def exact_table(exact):
    l = [r for r in exact if not r.get("broken")]
    table("Won in the game's own code", ["", "difficulty", "won", *MAPS, "wave", "towers", "rounds"],
          [[g, d, f"{sum(r['won'] for r in x)} of {len(x)}", *(f"{sum(r['won'] for r in y)} of {len(y)}" if (y := [r for r in x if r["map"] == m]) else "-" for m in MAPS), round(mean(r["wave"] for r in x), 1), round(mean(r["stood"][0] for r in x), 1), len(x)]
           for g in GROUPS for d in LEVELS if (x := [r for r in l if r["group"] == g and r["difficulty"] == d])])


def price_table(title, x):
    if x:
        table(title, ["", *PHASES, "rounds"], [[k, *(v[p]["for its price"] if p in v else "-" for p in PHASES), max(q["rounds"] for q in v.values())] for k, v in sorted(x.items(), key=lambda i: -max(q["for its price"] for q in i[1].values()))])


def show(folder, done, exact):
    if x := every([r for r in exact if not r.get("broken")]):
        (folder / "every.json").write_text(json.dumps(x, indent=1), encoding="utf-8")
        table("Every tower in the game's own code, Medium. Work: what one does beside three others, 1 is as much as they do", ["", "only this: won", "wave", "stood", "beside three: won", "wave", "work", "path a", "path b", "rounds"],
              [[k, f"{v['only']['won']:.0f}", v["only"]["wave"], v["only"]["stood"], f"{v['beside']['won']:.0f}", v["beside"]["wave"], v["work"], v["a"], v["b"], v["only"]["rounds"] + v["beside"]["rounds"]] for k, v in sorted(x.items(), key=lambda i: -i[1]["only"]["wave"] - i[1]["beside"]["wave"])])
    price_table("Damage for its price in the game's own code, compared with the other towers in the same waves (first, second and last third of the round). 1 is average", phases([r for r in exact if not r.get("broken")]))
    exact_table(exact)
    if not done:
        print("Nothing has been played yet")
        return
    n = numbers(done, exact)
    (folder / "numbers.json").write_text(json.dumps(n, indent=1), encoding="utf-8")
    print(f"\n{n['rounds']} rounds of {n['mixes']} mixes. ± is how far a number may be off")
    table("Won out of 100", ["", "difficulty", "won", "±", *MAPS, "wave", "towers", "full", "half", "evolved", "merged", "car %", "rams %", "rounds"],
          [[g, l, f"{x['won']:.0f}", f"{x['give']:.0f}", *(f"{x['maps'][m]:.0f}" if m in x["maps"] else "-" for m in MAPS), x["wave"], x["stood"][0], x["stood"][1], x["stood"][2], x["stood"][4], x["stood"][5], x["car"], x["ram"], x["rounds"]] for g, d in n["players"].items() for l, x in d.items()])
    s = n["sides"]
    print(f"\nOf {s['sides']} sides from wave 8 on (Medium), the car alone held {s['car alone']}%, one tower {s['one tower']}%, two towers {s['two towers']}%. Lost to: {n['lost to']}")
    print(f"Of the mixes with three rounds or more on Medium, {n['always won']}% won all of them and {n['never won']}% none")
    size = lambda x: -(x["in mixes"] or {"points": 0})["points"]
    table("Towers: points out of 100 more or less than usual, with it in the mix. Work: what one of them does, 1 is average", ["", "points", "±", "rounds", "path a", "path b", "work", "alone Medium", "alone Hard"],
          [[k, *points(x["in mixes"]), points(x["a"])[0], points(x["b"])[0], x["work"], *(f"{x['alone'][l]['won']:.0f} of {x['alone'][l]['rounds']}" if l in x["alone"] else "-" for l in ("Medium", "Hard"))] for k, x in sorted(n["towers"].items(), key=lambda i: size(i[1]))])
    price_table("Damage for its price, compared with the other towers in the same waves (first, second and last third of the round). 1 is average", n["for their price"])
    for name, some in n["choices"].items():
        table(name, ["", "points", "±", "rounds"], [[k, *points(x)] for k, x in some.items()])
    pairs = sorted(n["pairs"].items(), key=lambda x: -x[1]["points"])
    row = lambda k, x: [k, *points(x), f"{x['more than each']:+.0f}", f"{x['only these two']['won']:.0f} of {x['only these two']['rounds']}"]
    table("Best and worst pairs", ["", "points", "±", "rounds", "beyond both", "only these two"], [row(*x) for x in (pairs if len(pairs) < 24 else pairs[:12] + pairs[-12:])])
    table("Cards somebody was after", ["", "points", "±", "rounds"], [[k, *points(x)] for k, x in sorted(n["cards wanted"].items(), key=lambda i: -i[1]["points"])])
    table("Carried at the end, only rounds that came to wave 12", ["", "points", "±", "rounds", "% of the car's damage"], [[k, *points(x), n["weapon damage"].get(k, {}).get("share", "-")] for k, x in sorted(n["carried late"].items(), key=lambda i: -i[1]["points"])])
    if a := n.get("agreement"):
        print(f"\n{a['rounds']} rounds were played by both stages. {a['same end']}% ended the same way. Same order: waves {a['waves alike']}, strength of the towers {a['towers alike']}")
        table("Both stages", ["", "won rough", "won exact", "wave rough", "wave exact", "car % rough", "car % exact", "rounds"], [[k, *x.values()] for k, x in sorted(a["won"].items())])
        table("What one tower does, 1 is average", ["", "rough", "exact"], [[k, *x] for k, x in sorted(a["one tower does"].items(), key=lambda i: -i[1][1])])
    print(f"\nEverything as numbers: {folder / 'numbers.json'}")
