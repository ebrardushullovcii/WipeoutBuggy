"""Writes index.html, README.md, sounds.csv and the layer files from the tables in effects.py and music.py."""
import base64, csv, io, json, os, subprocess, sys
import library as effects
import music_table
from core import *
from check import balance

GROUPS = ["Buggy", "Drivers", "Car tricks", "Car: monster truck", "Car: motorcycle", "Car: tow truck", "Car: ice cream truck", "Car: shopping cart", "Car: lawnmower", "Car: bumper car", "Car: swan boat", "Car: dragster", "Car: stretch limo", "Car: snow cat", "Car: popcorn harvester", "Car: runaway piano", "Car: lost luggage", "Car: flying saucer", "Weapons", "Mini evolutions", "Car effects", "Super weapons", "Loot", "Surfers", "Enemies", "Tower breakers", "Boss: surf van", "Boss: board giant", "Boss: shark rider", "Boss: kite captain", "Boss: surfer king", "Boss: lord thermidor", "Boss: big brenda", "Boss: excess baggage", "Boss: cuckoo klaus", "Boss: planet gouda", "Max Volume", "Speed Trap", "Flume of Doom", "Slushie Machine", "Frankenfridge", "Snow Globe", "Car Wash", "Eel of Fortune", "Bad Hair Day", "Dunk Tank", "Wacky Walter", "Bug Zapper", "Free Samples", "Go With the Flow", "Good Coach, Bad Coach", "Auntie Ouch", "Sublet", "Tank Topps", "Norbert", "Clamantha", "Storm tide", "The Drop", "Giant dam", "The last ride", "Road items", "Things to find", "Water cannon", "Freezer", "Giant fan", "Lightning tower", "Decoy", "Ramp tower", "Whirlpool", "Lighthouse", "Lifeguard post", "Building", "Tower trouble", "Water tank", "XP and waves", "Race", "Race: rivals", "Title and garage", "Menus", "Background", "Tower Defense"]
GROUPS = ["Buggy", "Drivers", "Car tricks", "Car: monster truck", "Car: motorcycle", "Car: tow truck", "Car: ice cream truck", "Car: shopping cart", "Car: lawnmower", "Car: bumper car", "Car: swan boat", "Car: dragster", "Car: stretch limo", "Car: snow cat", "Car: popcorn harvester", "Car: runaway piano", "Car: lost luggage", "Car: flying saucer", "Weapons", "Mini evolutions", "Car effects", "Super weapons", "Loot", "Surfers", "Enemies", "Tower breakers", "Boss: surf van", "Boss: board giant", "Boss: shark rider", "Boss: kite captain", "Boss: surfer king", "Boss: lord thermidor", "Boss: big brenda", "Boss: excess baggage", "Boss: cuckoo klaus", "Boss: planet gouda", "Max Volume", "Speed Trap", "Flume of Doom", "Slushie Machine", "Frankenfridge", "Snow Globe", "Car Wash", "Eel of Fortune", "Bad Hair Day", "Dunk Tank", "Wacky Walter", "Bug Zapper", "Free Samples", "Go With the Flow", "Good Coach, Bad Coach", "Auntie Ouch", "Sublet", "Tank Topps", "Norbert", "Clamantha", "Storm tide", "The Drop", "Giant dam", "The last ride", "Road items", "Things to find", "Water cannon", "Freezer", "Giant fan", "Lightning tower", "Decoy", "Ramp tower", "Whirlpool", "Lighthouse", "Lifeguard post", "Building", "Tower trouble", "Water tank", "XP and waves", "Road Trip: weapons", "Road Trip: merges", "Race", "Race: rivals", "Title and garage", "Menus", "Background"]


def peaks(x, k=160):
    m = np.abs(x if x.ndim == 1 else x.mean(axis=1))
    e = np.array([c.max() for c in np.array_split(m, k)])
    return [int(round(99 * v / (e.max() + 1e-9))) for v in e]


def rows():
    out = []
    for e in effects.LIST:
        fs = effects.files(e)
        x = load(fs[0])
        ls = [len(load(f)) / SR for f in fs]
        out.append({**{k: e[k] for k in ("name", "group", "use", "versions", "lufs", "voices", "gap", "pitch", "loop", "prio", "note", "per", "apart")},
                    "files": fs, "sec": round(float(np.mean(ls)), 2), "wave": peaks(x)})
    return out


def tracks():
    out = []
    with open(os.path.join(ROOT, "sounds.csv"), encoding="utf-8", newline="") as f:
        known = {r["Name"]: r for r in csv.DictReader(f)}
    for t in music_table.TRACKS:
        p = f"music/{t['name']}.wav"
        if not os.path.exists(os.path.join(ROOT, p)):
            if t["name"] in known:                                  # not in Git, see .gitignore: the table keeps what was measured
                out.append({**t, "files": [], "sec": float(known[t["name"]]["Seconds"]), "lufs": float(known[t["name"]]["Lufs"])})
            continue
        x = load(p)
        out.append({**t, "files": [p], "sec": round(len(x) / SR, 2), "lufs": round(integrated(x), 1), "wave": peaks(x, 300)})
    return out


def preview(sets):
    """Layers must start at the same moment. Browsers only allow that for sound that sits inside a script file."""
    os.makedirs(os.path.join(ROOT, "layers"), exist_ok=True)
    for key, names in sets.items():
        data = []
        for n in names:
            src = os.path.join(ROOT, "music", n + ".wav")
            if not os.path.exists(src):
                break
            raw = subprocess.run(["ffmpeg", "-v", "error", "-threads", "1", "-i", src, "-b:a", "112k", "-f", "mp3", "-"], capture_output=True, check=True).stdout
            data.append(base64.b64encode(raw).decode())
        else:
            open(os.path.join(ROOT, "layers", key + ".js"), "w").write(f"LAYERS[{json.dumps(key)}]={json.dumps(data)};")


def table(rs):
    out = ["| Name | What it's for | Versions | Loop | Length | Loudness | At once | Gap | Pitch | Notes |", "|---|---|---:|---|---:|---:|---:|---:|---:|---|"]
    for r in rs:
        out.append(f"| `{r['name']}`{' **!**' if r['prio'] == 'high' else ''} | {r['use']} | {r['versions']}{', ' + r['per'] if r['per'] else ''} | {'yes' if r['loop'] else 'no'} | {r['sec']:.1f} s | "
                   f"{r['lufs']:g} | {r['voices']} | {str(r['gap']) + ' ms' if r['gap'] else '-'} | {'±' + str(r['pitch']) + '%' if r['pitch'] else '-'} | {r['note']} |")
    return "\n".join(out)


def readme(rs, ts):
    text = open(os.path.join(ROOT, "source", "readme.md")).read()
    fx = "\n\n".join(f"### {g}\n\n{table([r for r in rs if r['group'] == g])}" for g in GROUPS if any(r["group"] == g for r in rs))
    mu = ["| Name | What it's for | Loop | Length | Loudness | Tempo and key | Notes |", "|---|---|---|---:|---:|---|---|"]
    mu += [f"| `{t['name']}` | {t['use']} | {'yes' if t['loop'] else 'no'} | {t['sec']:.1f} s | {t['lufs']:.1f} | {t['tempo']} | {t['note']} |" for t in ts]
    n = sum(len(r["files"]) for r in rs)
    text = text.replace("{{effects}}", fx).replace("{{music}}", "\n".join(mu)).replace("{{count}}", f"{len(rs)} effects in {n} files and {len(ts)} music files")
    open(os.path.join(ROOT, "README.md"), "w").write(text)
    with open(os.path.join(ROOT, "sounds.csv"), "w", newline="") as f:
        w = csv.writer(f)
        w.writerow("Name,Folder,Versions,Loop,Seconds,Lufs,MaxAtOnce,MinGapMs,PitchPercent,HighPriority,Group,Use,Note,VersionPer,GroupGapMs".split(","))
        for r in rs:
            w.writerow([r["name"], "effects", r["versions"], r["loop"], r["sec"], r["lufs"], r["voices"], r["gap"], r["pitch"], r["prio"] == "high", r["group"], r["use"], r["note"], r["per"], r["apart"]])
        for t in ts:
            w.writerow([t["name"], "music", 1, t["loop"], t["sec"], t["lufs"], 1, 0, 0, True, "Music", t["use"], t["note"], "", 0])


if __name__ == "__main__":
    quiet()
    rs, ts = rows(), tracks()
    if "text" not in sys.argv:
        preview(music_table.LAYERS)
    demos = [d for d in music_table.DEMOS if os.path.exists(os.path.join(ROOT, d["file"]))]
    for d in demos:
        x = load(d["file"])
        d.update(sec=round(len(x) / SR, 1), wave=peaks(x, 400))
    sets = {k: v for k, v in music_table.LAYERS.items() if os.path.exists(os.path.join(ROOT, "layers", k + ".js"))}
    data = json.dumps(dict(effects=rs, music=[t for t in ts if t["files"]], demos=demos, groups=GROUPS, layers=sets, labels=music_table.LABELS), separators=(",", ":"))
    html = open(os.path.join(ROOT, "source", "page.html")).read()
    html = html.replace("/*DATA*/", data).replace("<!--LAYERS-->", "".join(f'<script src="layers/{k}.js"></script>' for k in sets))
    open(os.path.join(ROOT, "index.html"), "w").write(html)
    readme(rs, ts)
    print(len(rs), "effects,", len(ts), "tracks,", len(demos), "demos")
