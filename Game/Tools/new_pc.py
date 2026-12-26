"""What a friend's computer meets that the owner's PC no longer does. Plays the packaged game by itself, without a window.

  python Game/Tools/new_pc.py shaders     names every shader that still gets built while playing, on all maps and races
  python Game/Tools/new_pc.py memory      graphics memory for each quality at 1080p and 1440p, and whether 4, 6 and 8 GB are enough

Needs a packaged Development build and Python, nothing else. See docs/other-computers.md.
"""
import argparse, collections, csv, json, os, re, subprocess, sys, time
from pathlib import Path

GAME = Path(__file__).resolve().parents[1]
EXE = Path("Windows/WipeoutBuggy.exe")
MAPS = ["coast", "redwater", "dam", "ship", "corn", "airport", "ski", "moon"]
RACES = ["saltrush", "pipedream", "downthedrain", "abandonship", "shortcut", "finalboardingcall", "blackrun"]
# Each of these is a start of its own, because a shader that one map made ready would hide that the next one doesn't ask for it.
SHADER_STARTS = [f"map_{m}" for m in MAPS] + [f"race_{r}" for r in RACES] + ["towers", "merged_towers", "weapons", "endgame"]
GROUPS = ("towers", "merged_towers", "weapons")
MEMORY_SCENES = "endgame+map_ship+map_airport+race_finalboardingcall"
LEVELS = {"Low": 0, "Medium": 1, "High": 2, "Ultra": 3, "Fast": 2}  # Fast is High with its own switches on top, as in GameSettings.cpp
SETTINGS = "ViewDistance AntiAliasing Shadow GlobalIllumination Reflection PostProcess Texture Effects Foliage Shading Landscape".split()
SMALL_POOL = "Fast, 500 MB of textures"
CARDS = (4096, 6144, 8192)
CAPTION = re.compile(r"^\[(\d+)\.(\d+)\.(\d+)-(\d+)\.(\d+)\.(\d+):(\d+)\]\[ *\d+\](.*)$")
HITCH = re.compile(r"Runtime (\w+) PSO creation hitch \(([\d.]+) msec\).*?in Pass (.*?) \(precache status: (.*?)\)(?: - Breadcrumbs: (.*))?")


# ---------------------------------------------------------------- playing

def find_game(given):
    places = [Path(given)] if given else [GAME / "PackagedNew", GAME / "PackagedDev", GAME / "Packaged"]
    there = [p for p in places if (p / EXE).exists()]
    if not given:
        there = [p for p in there if not (p / "version.json").exists() or
                 json.loads((p / "version.json").read_text(encoding="utf-8-sig")).get("config") == "Development"]
    if not there: sys.exit(f"No packaged game in {' or '.join(map(str, places))}. Make one with Build.ps1 -Package -NoSwap.")
    folder = max(there, key=lambda p: (p / EXE).stat().st_mtime)
    stamp = folder / "version.json"
    info = json.loads(stamp.read_text(encoding="utf-8-sig")) if stamp.exists() else {}
    if info.get("config", "Development") != "Development": sys.exit(f"{folder} is a {info['config']} build, which writes no log. This needs a Development one.")
    return folder, info.get("version", "without a version")


def play(folder, name, out, seconds, args, size="1920x1080", quality="Ultra", cvars=()):
    """One start of the game with a save folder and settings of its own, so the owner's stay as they are."""
    log, w_h = out / f"{name}.log", size.split("x")
    profile, settings = out / f"{name}-profile", out / f"{name}.ini"
    profile.mkdir(parents=True, exist_ok=True)
    level = LEVELS[quality]
    settings.write_text("[ScalabilityGroups]\nsg.ResolutionQuality=100\n" + "".join(f"sg.{s}Quality={level}\n" for s in SETTINGS), encoding="utf-8")
    command = [str(folder / EXE), "-NotInstalled", "-RenderOffscreen", "-unattended", "-nosound", "-windowed", "-ForceRes", f"-ResX={w_h[0]}", f"-ResY={w_h[1]}",
               f"-ProfileDir={profile}", f"-GameUserSettingsINI={settings}", f"-abslog={log}", *args]
    if quality == "Fast": command.append("-FastMode")
    if cvars: command.append("-dpcvars=" + ",".join(cvars))
    began = time.time()
    job = subprocess.Popen(command, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    try:
        job.wait(seconds)
        trouble = f"closed with code {job.returncode}" if job.returncode else ""
    except subprocess.TimeoutExpired:
        trouble = f"wasn't done after {seconds} s"
    finally:
        if job.poll() is None:
            # The packaged exe only starts the real game, so both have to go. Always this one start, never by name.
            if os.name == "nt": subprocess.run(["taskkill", "/PID", str(job.pid), "/T", "/F"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            else: job.kill()
            job.wait()
    if not log.exists(): trouble = "left no log"
    print(f"  {name}: {time.time() - began:.0f} s{', ' + trouble if trouble else ''}", flush=True)
    return log, trouble


# ---------------------------------------------------------------- shaders

def seconds_of(match):
    _, _, day, hour, minute, second, ms = map(int, match.groups()[:7])
    return day * 86400 + hour * 3600 + minute * 60 + second + ms / 1000


def read_shaders(log):
    """Goes through one log. A shader is late when it was first needed after the loading screen, or the race's wait, was over."""
    scene, over, now, late, early, waits = "", None, 0.0, [], 0, []
    current = None

    def close():
        nonlocal current, early
        if current is None: return
        if over is None: early += 1
        else: late.append(current)
        current = None

    for line in Path(log).read_text(encoding="utf-8-sig", errors="replace").splitlines():
        found = CAPTION.match(line)
        text = found.group(8) if found else line
        if found:
            close()
            now = seconds_of(found)
        if "PSO PRECACHING MISS:" in text:
            close()
            current = {"scene": scene, "after": round(now - over, 1) if over is not None else None}
        elif current is not None and not found and ":" in text:
            key, _, value = text.strip().partition(":")
            key = {"Type": "part", "PSOPrecachingState": "state", "Material": "material", "VertexFactoryType": "model", "MeshPassName": "pass", "GlobalTypeName": "pass", "PassName": "pass"}.get(key)
            if key: current[key] = value.strip()
        if "LogLoad: LoadMap:" in text: over = None
        elif wait := re.search(r"Shaders: the loading screen of (\w+) waited ([\d.]+) s for them\. At most (\d+).*?, (\d+) still", text):
            over = now
            waits.append({"where": wait[1], "seconds": float(wait[2]), "most": int(wait[3]), "left": int(wait[4])})
        elif start := re.search(r"SpeedTest: starting (?:race scene )?(\w+) on", text): scene = start[1]
        elif over is not None and (hitch := HITCH.search(text)):
            late.append({"scene": scene, "after": round(now - over, 1), "ms": float(hitch[2]), "state": hitch[4], "pass": hitch[3], "crumbs": (hitch[5] or "").strip()})
    close()
    return {"late": late, "early": early, "waits": waits}


def is_ours(row):
    """Without a paint of a model it's one of Unreal's own steps, such as blurring or copying a picture."""
    return row.get("material", "Unknown") not in ("Unknown", "None", "")


def shader_report(results):
    """Lines to print, and how many of the game's own shaders came late."""
    lines, groups, slow = [], collections.OrderedDict(), []
    for start, result in results.items():
        for wait in result["waits"]:
            lines.append(f"{start}: waited {wait['seconds']:.1f} s for up to {wait['most']} shaders" + (f", and {wait['left']} weren't ready" if wait["left"] else ""))
        if not result["waits"]: lines.append(f"{start}: NEVER WAITED, so nothing below says anything about it" + (f" ({result['trouble']})" if result.get("trouble") else ""))
        for row in result["late"]:
            where = row["scene"] or start
            if "ms" in row:
                slow.append((row["ms"], where, row))
                continue
            key = (is_ours(row), row.get("material", "Unknown"), row.get("model", ""), row.get("pass", ""))
            group = groups.setdefault(key, {"states": set(), "scenes": {}, "parts": set()})
            group["states"].add(row.get("state", "?")); group["parts"].add(row.get("part", "?"))
            group["scenes"].setdefault(where, row["after"])
    for ours, title in ((True, "The game's own things"), (False, "Unreal's own steps")):
        mine = sorted(((k, g) for k, g in groups.items() if k[0] == ours), key=lambda kg: (-len(kg[1]["scenes"]), kg[0][1:]))
        lines += ["", f"{title}: {len(mine)} late" + ("" if mine else ", all were ready")]
        for (_, material, model, step), group in mine:
            scenes = [f"{s} at {t:.0f} s" for s, t in list(group["scenes"].items())[:4]]
            if len(group["scenes"]) > 4: scenes.append(f"{len(group['scenes']) - 4} more")
            lines.append(f"  {material if ours else step}" + (f" on {model}, {step}" if ours else (f" on {model}" if model not in ("", "None") else "")) + f" [{'/'.join(sorted(group['states']))}]: {', '.join(scenes)}")
    slow.sort(key=lambda s: -s[0])
    lines += ["", f"Built while playing: {len(slow)}, together {sum(s[0] for s in slow):.0f} ms" + (". The slowest:" if slow else "")]
    lines += [f"  {ms:.1f} ms in {where} at {row['after']:.0f} s, {row['pass']} [{row['state']}] {row['crumbs']}".rstrip() for ms, where, row in slow[:15]]
    return lines, sum(1 for k in groups if k[0])


def shaders(given, out):
    folder, version = find_game(given.folder)
    print(f"{version}: every start plays {given.seconds} s and more. All {len(given.scenes)} take about {len(given.scenes) * 1.3:.0f} minutes.")
    extra = ["-Settle", "-SpeedWarmup=5", "-LogCmds=LogPSOHitching Verbose"]
    if given.clear_driver_cache:
        print("Emptying the graphics driver's shader cache of EVERY game on this computer before each start.")
        extra.append("-clearPSODriverCache")
    results = {}
    for scene in given.scenes:
        # A group goes through many small scenes, so each of them is short.
        seconds = 4 if scene in GROUPS else given.seconds
        args = [f"-SpeedTest={scene}", f"-SpeedTag=newpc-{scene}", f"-SpeedSeconds={seconds}", *extra]
        if scene in GROUPS: args[args.index("-SpeedWarmup=5")] = "-SpeedWarmup=1"
        log, trouble = play(folder, scene, out, 900 if scene in GROUPS else 300, args, quality=given.quality,
                            cvars=("r.PSOPrecache.Validation=2", "r.PSO.RuntimeCreationHitchThreshold=0", "r.ShowMaterialDrawEvents=1"))
        results[scene] = read_shaders(log) if log.exists() else {"late": [], "early": 0, "waits": []}
        results[scene]["trouble"] = trouble
    lines, late = shader_report(results)
    bad = bool(late) or any(r["trouble"] or not r["waits"] for r in results.values())
    return results, lines, bad


# ---------------------------------------------------------------- memory

def read_memory(file):
    """The most graphics memory of one scene in MB, what Windows allowed, and how much spilled into the computer's own memory."""
    with open(file, encoding="utf-8-sig", errors="replace", newline="") as f: rows = [r for r in csv.reader(f) if r]
    if not rows: return None
    # A capture writes its columns again at the end, because some only turn up on the way.
    header = rows[-2] if len(rows) > 2 and rows[-1][0] == "[HasHeaderRowAtEnd]" else rows[0]
    found = {}
    for name in ("LocalUsedMB", "LocalBudgetMB", "SystemUsedMB"):
        if f"GPUMem/{name}" not in header: continue
        at = header.index(f"GPUMem/{name}")
        values = []
        for row in rows[1:]:
            try: values.append(float(row[at]))
            except (ValueError, IndexError): pass
        values = [v for v in values if v > 0]
        if values: found[name] = min(values) if name == "LocalBudgetMB" else max(values)
    return found or None


def verdict(need, card, held):
    """held: what Windows and other programs keep for themselves on the PC that measured."""
    room = card - held
    if need <= room * 0.9: return "fits"
    return "just fits" if need <= room else f"{(need - room) / 1024:.1f} GB short"


def memory_report(runs, card_mb):
    budgets = [s["LocalBudgetMB"] for r in runs for s in r["scenes"].values() if "LocalBudgetMB" in s]
    held = max(card_mb - min(budgets), 0) if budgets and card_mb else 800
    lines = [f"Windows and other programs keep {held / 1024:.1f} GB of the card" + ("" if budgets and card_mb else " (a guess, the game didn't say)") + ". Below is the most the game used while playing.", "",
             f"{'':34}{'needs':>8}" + "".join(f"{f'{c // 1024} GB card':>14}" for c in CARDS) + "   most in"]
    failed = False
    for run in runs:
        name = f"{run['size'].split('x')[1]}p {run['quality']}"
        scenes = {s: v for s, v in run["scenes"].items() if "LocalUsedMB" in v}
        if not scenes:
            failed = True
            lines.append(f"{name:34}nothing measured" + (f" ({run['trouble']})" if run["trouble"] else ""))
            continue
        worst = max(scenes, key=lambda s: scenes[s]["LocalUsedMB"])
        need = scenes[worst]["LocalUsedMB"]
        run["need"], run["worst"] = round(need), worst
        spilled = scenes[worst].get("LocalBudgetMB", 1e9) < need
        lines.append(f"{name:34}{need / 1024:5.1f} GB" + "".join(f"{verdict(need, c, held):>14}" for c in CARDS) + f"   {worst}" + (", more than Windows allowed here, so the real need may be higher" if spilled else "")
                     + (f", {run['trouble']}" if run["trouble"] else "") + (f", but drawn at {run['drawn']}" if run["drawn"] and run["drawn"] != run["size"] else ""))
        failed |= bool(run["trouble"]) or bool(run["drawn"] and run["drawn"] != run["size"]) or len(scenes) < run["wanted"]
    lines += ["", "Short means that Windows moves pictures and models into the computer's own memory, and the game stutters whenever it needs one of them.", "How badly, only a card of that size can tell."]
    return lines, failed


def memory(given, out):
    folder, version = find_game(given.folder)
    count = len(given.scenes.split("+"))
    todo = [(size, quality) for size in given.sizes for quality in given.qualities] + ([(given.sizes[0], SMALL_POOL)] if "Fast" in given.qualities else [])
    print(f"{version}: {len(todo)} starts with {count} scenes each, about {len(todo) * (0.4 + count * 0.6):.0f} minutes.")
    runs, card = [], 0
    kept = folder / "Windows/WipeoutBuggy/Saved/Profiling/CSV"
    for size, quality in todo:
        small = quality == SMALL_POOL
        name = f"{size.split('x')[1]}p-{'Fast-small' if small else quality}"
        tag = f"newpc-{name}"
        if kept.exists():
            for old in kept.glob(f"{tag}-*.csv*"): old.unlink()
        log, trouble = play(folder, name, out, 120 + count * 90, [f"-SpeedTest={given.scenes}", f"-SpeedTag={tag}", "-SpeedSeconds=15", "-SpeedWarmup=10", "-SpeedCsv"], size,
                            "Fast" if small else quality, ("r.Streaming.PoolSize=500",) if small else ())
        text = log.read_text(encoding="utf-8-sig", errors="replace") if log.exists() else ""
        # Unreal lists every card it finds, and Windows' own software card comes with none.
        card = max([card] + [int(n) for n in re.findall(r"Adapter has (\d+)MB of dedicated video memory", text)])
        drawn = re.search(r"SpeedTestMeta: .*?viewport=(\d+x\d+)", text)
        scenes = {f.name[len(tag) + 1:].split(".")[0]: found for f in sorted(kept.glob(f"{tag}-*.csv")) if (found := read_memory(f))} if kept.exists() else {}
        runs.append({"size": size, "quality": quality, "scenes": scenes, "wanted": count, "trouble": trouble, "drawn": drawn[1] if drawn else ""})
    lines, bad = memory_report(runs, card)
    return {"card_mb": card, "runs": runs}, lines, bad


# ---------------------------------------------------------------- start

def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parts = parser.add_subparsers(dest="what", required=True)
    one = parts.add_parser("shaders"); two = parts.add_parser("memory")
    for part in (one, two): part.add_argument("--folder", help="the packaged game (default: the latest local Development package)")
    one.add_argument("--scenes", type=lambda s: s.split(","), default=SHADER_STARTS, help="only these, separated by commas: " + ", ".join(SHADER_STARTS))
    one.add_argument("--seconds", type=int, default=30, help="how long each map and race is played")
    one.add_argument("--quality", choices=LEVELS, default="Ultra")
    one.add_argument("--clear-driver-cache", action="store_true", help="also shows how long the first wait takes on a new PC. Empties the graphics driver's shader cache of EVERY game on this computer, so ask the owner first")
    two.add_argument("--scenes", default=MEMORY_SCENES, help="scenes of -SpeedTest with a + between them")
    two.add_argument("--qualities", type=lambda s: s.split(","), default=list(LEVELS))
    two.add_argument("--sizes", type=lambda s: s.split(","), default=["1920x1080", "2560x1440"])
    given = parser.parse_args()
    if given.what == "memory" and (wrong := [q for q in given.qualities if q not in LEVELS]): parser.error(f"no such quality: {', '.join(wrong)}")
    out = GAME / "Saved" / "NewPc" / f"{given.what}-{time.strftime('%Y-%m-%d_%H%M%S')}"
    out.mkdir(parents=True)
    result, lines, bad = (shaders if given.what == "shaders" else memory)(given, out)
    (out / "result.json").write_text(json.dumps(result, indent=1), encoding="utf-8")
    (out / "result.txt").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("\n" + "\n".join(lines) + f"\n\nSaved in {out}")
    return int(bad)


if __name__ == "__main__":
    sys.exit(main())
