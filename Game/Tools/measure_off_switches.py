#!/usr/bin/env python3
"""Measures every unmeasured off-by-default speed/look switch and the three shadow switches on a PC.

Runs unattended through the PC's shared heavy-job queue (D:/UnrealSetup/turn.sh with PRIO=0),
using an isolated save folder and offscreen rendering so no window gets in anybody's way.
Each switch is timed OFF and ON in mirrored ABBA blocks at the exact same scene and camera,
long enough to resolve 0.2 ms, with one before/after picture pair for every switch that changes
the picture. Also captures the runaway chest arrow verification shots (-MenuTest=runaway).

Usage (from the repo root on the PC):
  python Game/Tools/measure_off_switches.py
  python Game/Tools/measure_off_switches.py --only shadows,runaway
  python Game/Tools/measure_off_switches.py --exe Game/PackagedNew/Windows/WipeoutBuggy.exe
  python Game/Tools/measure_off_switches.py --dry-run
  python Game/Tools/measure_off_switches.py --report Game/Saved/OffSwitchAudit/<tag>
"""
import argparse
import datetime
import json
import math
import os
import re
import shutil
import statistics
import subprocess
import sys
import time
from pathlib import Path

TOOLS = Path(__file__).resolve().parent
GAME = TOOLS.parent
REPO = GAME.parent
EXE_REL = Path("Windows/WipeoutBuggy.exe")
TURN_DEFAULT = "D:/UnrealSetup/turn.sh"
SETTINGS_GROUPS = (
    "ViewDistance AntiAliasing Shadow GlobalIllumination Reflection "
    "PostProcess Texture Effects Foliage Shading Landscape"
).split()
QUALITY_LEVEL = {"Low": 0, "Medium": 1, "High": 2, "Ultra": 3}

# Two-sided 95% Student-t critical values by degrees of freedom (matches perf_compare.py).
T_CRIT_95 = {
    1: 12.706, 2: 4.303, 3: 3.182, 4: 2.776, 5: 2.571, 6: 2.447, 7: 2.365,
    8: 2.306, 9: 2.262, 10: 2.228, 12: 2.179, 15: 2.131, 20: 2.086, 30: 2.042,
}

# Shadow additions decided by "< 0.30 ms cost and looks better".
SHADOW_SWITCHES = {"BoardingPlaneShadow", "DropShadows", "LightShadowContact"}
SHADOW_BUDGET_MS = 0.30

# Switches that change the rendered picture and therefore need a base/changed PNG pair.
VISUAL_SWITCHES = {
    "OnePlants", "OneGround", "OnePeople", "OneRivals",
    "LowCascades", "SceneryCasters", "KeptDetail", "SoftSpots",
    "FlatShadowPictures", "ShadowStandIns", "AoBeside",
    "TowerFarShadows", "TowerShadowVersion", "MergedLightShadows",
    "RaceWheelShadows", "RaceBoxShadows", "RaceTwinWheels", "RaceLightPeople",
    "TsrPair", "SolidCrowd", "SolidWeapons", "SolidPuffs", "FindsCull",
    "BoardingPlaneShadow", "DropShadows", "LightShadowContact",
}


def t_crit(df):
    if df <= 0:
        return 1.96
    for k in sorted(T_CRIT_95):
        if k >= df:
            return T_CRIT_95[k]
    return 1.96


def build_plan():
    """Ordered list of measurement jobs covering every unmeasured Group 3 switch, the 3 shadows, and the runaway arrow."""
    return [
        # ---- 1. Three shadow decisions (< 0.3 ms cost + look check)
        {
            "id": "shadow_plane",
            "group": "shadows",
            "kind": "abba",
            "scene": "race_finalboardingcall",
            "switches": ["BoardingPlaneShadow"],
            "quality": "Ultra",
            "shots": True,
            "note": "Final Boarding Call full 8-car field with Flight 10 plane",
        },
        {
            "id": "shadow_boats",
            "group": "shadows",
            "kind": "abba",
            "scene": "late_redwater",
            "switches": ["DropShadows"],
            "quality": "Ultra",
            "warmup": 22,  # Regatta boats wake at 15 s and start rowing at 18 s
            "shots": True,
            "note": "Redwater late wave with regatta boats afloat",
        },
        {
            "id": "shadow_wheels",
            "group": "shadows",
            "kind": "abba",
            "scene": "endgame",
            "switches": ["LightShadowContact"],
            "quality": "Ultra",
            "shots": True,
            "note": "Kept shadows contact shadow (20 cm) under wheels in endgame",
        },
        {
            "id": "shadow_wheels_closeup",
            "group": "shadows",
            "kind": "shots_only",
            "scene": "quiet",
            "switches": ["LightShadowContact"],
            "quality": "Ultra",
            "extra": ["-SpeedOwnCamera"],
            "shots": True,
            "note": "Close-up parked car pair for judging wheel contact shadow look",
        },
        # ---- 2. Late-wave visual & shadow experiments (Dam endgame + Coast merged_crowd + Redwater merged_14)
        {
            "id": "late_visual_endgame",
            "group": "late",
            "kind": "abba",
            "scene": "endgame",
            "switches": [
                "OnePlants", "KeptDetail", "SoftSpots",
                "FlatShadowPictures", "ShadowStandIns", "AoBeside",
                "TowerFarShadows", "TowerShadowVersion", "TsrPair",
                "SolidCrowd", "SolidWeapons", "SolidPuffs",
            ],
            "quality": "Ultra",
            "shots": True,
            "note": "Dam endgame: 650 surfers, 45 towers (merged), 6 super weapons, boss, Dustin (KeptDetail choice 2 tests 3072 dots over Look 1)",
        },
        {
            "id": "scenery_casters_no_look1",
            "group": "late",
            "kind": "abba",
            "scene": "endgame",
            "switches": ["SceneryCasters"],
            "quality": "Ultra",
            "speed_on": ["LookOne=1"],  # Look 1 forces SceneryCasters on (SceneryCasters.cpp: bOn || bLookOne)
            "shots": True,
            "note": "Dam endgame without Look 1 (where SceneryCasters actually toggles)",
        },
        {
            "id": "late_coast_ground",
            "group": "late",
            "kind": "abba",
            "scene": "merged_crowd",
            "switches": ["OneGround", "OnePlants"],
            "quality": "Ultra",
            "shots": True,
            "note": "Coast merged_crowd: Coast ground/rocks/houses + plants",
        },
        {
            "id": "late_merged_towers",
            "group": "late",
            "kind": "abba",
            "scene": "merged_14",
            "switches": ["MergedLightShadows", "TowerFarShadows", "TowerShadowVersion"],
            "quality": "Ultra",
            "shots": True,
            "note": "Redwater merged_14: all 14 merged towers + 45 finished towers + 700 surfers",
        },
        {
            "id": "low_cascades_medium",
            "group": "late",
            "kind": "abba",
            "scene": "endgame",
            "switches": ["LowCascades"],
            "quality": "Medium",
            "speed_on": ["LookOne=1"],  # LowCascades only activates at Low/Medium without Look 1
            "shots": True,
            "note": "Medium quality without Look 1 (where LowCascades actually runs)",
        },
        # ---- 3. Late-wave CPU, culling & threading experiments
        {
            "id": "late_cpu",
            "group": "cpu",
            "kind": "abba",
            "scene": "endgame",
            "switches": ["PrepareCrowd", "DrawFirst", "CalmPools", "HudCache", "UnregEmptyGroups"],
            "quality": "Ultra",
            "shots": False,
            "note": "Dam endgame CPU/threading/HUD/pool experiments (note: CalmPools only acts while GameFirst raises a focused window above normal)",
        },
        {
            "id": "late_crowd700_cpu",
            "group": "cpu",
            "kind": "abba",
            "scene": "crowd_700",
            "switches": ["PrepareCrowd", "HudCache", "UnregEmptyGroups"],
            "quality": "Ultra",
            "shots": False,
            "note": "Redwater 700 surfers + 45 towers CPU check",
        },
        {
            "id": "finds_cull",
            "group": "cpu",
            "kind": "abba",
            "scene": "finds_vista",
            "switches": ["FindsCull"],
            "quality": "Ultra",
            "shots": True,
            "note": "Coast shrines vista (170-260 m) built for FindsCull + picture pair",
        },
        {
            "id": "hide_room",
            "group": "cpu",
            "kind": "abba",
            "scene": "endgame",
            "switches": ["HideRoom"],
            "quality": "Ultra",
            "speed_on": ["AskHidden=1"],  # HideRoom only applies when occlusion queries are active
            "shots": False,
            "note": "Endgame with occlusion queries on (where HideRoom acts)",
        },
        # ---- 4. Full-field race experiments (Salt Rush 8 racers)
        {
            "id": "race_saltrush",
            "group": "race",
            "kind": "abba",
            "scene": "race_saltrush",
            "switches": [
                "OnePeople", "OneRivals",
                "RaceWheelShadows", "RaceBoxShadows", "RaceTwinWheels", "RaceLightPeople",
            ],
            "quality": "Ultra",
            "shots": True,
            "note": "Salt Rush full 8-car field: spectators, rivals, wheels, item boxes",
        },
        # ---- 5. Load-time / hitch experiments (paired ABBA runs via -TuneFile)
        {
            "id": "airport_prepare_flight",
            "group": "airport",
            "kind": "tune_abba",
            "scene": "late_airport",
            "switch": "AirportPrepareFlight",
            "quality": "Ultra",
            "seconds": 18,
            "warmup": 2,
            "note": "Airport Flight 9 arrival: load time vs mid-wave hitch (worst & 1% low ms)",
        },
        {
            "id": "shader_prep_crowd",
            "group": "load",
            "kind": "tune_abba",
            "scene": "map_coast",
            "switch": "ShaderPrepCrowd",
            "quality": "Ultra",
            "seconds": 10,
            "warmup": 2,
            "extra": ["-Settle"],
            "note": "Coast start with -Settle: extra crowd shader wait vs late hitches",
        },
        # ---- 6. Runaway chest arrow picture & clear verification
        {
            "id": "runaway_arrow_check",
            "group": "runaway",
            "kind": "menu_test",
            "level": "/Game/Maps/Coast",
            "menu_test": "runaway",
            "quality": "Ultra",
            "note": "Pictures of runaway chest arrow while running, and gone when caught or dug in",
        },
    ]


# ---------------------------------------------------------------- locating executable & queue

def find_game(exe_arg=None, engine_arg=None, use_editor=False):
    """Returns (cmd_prefix, is_editor, is_shipping, saved_roots)."""
    if exe_arg:
        p = Path(exe_arg).resolve()
        if not p.is_file():
            sys.exit(f"Game executable not found: {p}")
        stamp = p.parent.parent / "version.json"
        info = json.loads(stamp.read_text(encoding="utf-8-sig")) if stamp.is_file() else {}
        is_shipping = info.get("config", "").lower() == "shipping"
        saved_roots = [p.parent / "WipeoutBuggy" / "Saved", GAME / "Saved"]
        return [str(p)], False, is_shipping, saved_roots

    if not use_editor:
        places = [GAME / "PackagedNew", GAME / "PackagedDev", GAME / "Packaged"]
        candidates = [p for p in places if (p / EXE_REL).is_file()]
        dev_only = [
            p for p in candidates
            if not (p / "version.json").is_file()
            or json.loads((p / "version.json").read_text(encoding="utf-8-sig")).get("config", "Development") == "Development"
        ]
        chosen = dev_only or candidates
        if chosen:
            folder = max(chosen, key=lambda p: (p / EXE_REL).stat().st_mtime)
            stamp = folder / "version.json"
            info = json.loads(stamp.read_text(encoding="utf-8-sig")) if stamp.is_file() else {}
            is_shipping = info.get("config", "Development").lower() == "shipping"
            exe = folder / EXE_REL
            return [str(exe)], False, is_shipping, [folder / "Windows" / "WipeoutBuggy" / "Saved", GAME / "Saved"]

    # Fallback: UnrealEditor-Cmd.exe -game
    for hint in (engine_arg, os.environ.get("UE_ROOT"), r"D:\Epic Games\UE_5.9", r"C:\Program Files\Epic Games\UE_5.9"):
        if hint:
            ed = Path(hint) / "Engine" / "Binaries" / "Win64" / "UnrealEditor-Cmd.exe"
            if ed.is_file():
                return [str(ed), str(GAME / "WipeoutBuggy.uproject")], True, False, [GAME / "Saved"]
    sys.exit("No packaged game (Game/Packaged*) and no Unreal Engine 5.9 found. Pass --exe or --engine.")


def git_bash():
    for base in (os.environ.get("ProgramFiles", r"C:\Program Files"), r"C:\Program Files"):
        p = Path(base) / "Git" / "bin" / "bash.exe"
        if p.is_file():
            return str(p)
    found = shutil.which("bash")
    return found or "bash"


def queue_command(turn_script, worker_args):
    """Builds the shared-queue command line using turn.sh unreal 4000 with PRIO=0."""
    turn_posix = Path(turn_script).as_posix()
    py_posix = Path(sys.executable).as_posix()
    script_posix = Path(__file__).resolve().as_posix()
    return [git_bash(), turn_posix, "unreal", "4000", py_posix, script_posix, "--worker", *worker_args]


def run_in_queue(turn_script, worker_args, use_queue=True, dry_run=False):
    env = dict(os.environ)
    env["PRIO"] = "0"  # Speed tests run at normal priority inside the queue (docs/rules-and-traps.md)
    if use_queue:
        cmd = queue_command(turn_script, worker_args)
    else:
        cmd = [sys.executable, str(Path(__file__).resolve()), "--worker", *worker_args]
    if dry_run:
        print("  [DRY-RUN] PRIO=0 " + " ".join(cmd))
        return 0
    return subprocess.run(cmd, cwd=str(REPO), env=env).returncode


# ---------------------------------------------------------------- launching Unreal cleanly

def write_settings_ini(path, quality):
    level = QUALITY_LEVEL[quality]
    lines = ["[ScalabilityGroups]", "sg.ResolutionQuality=100"]
    lines += [f"sg.{g}Quality={level}" for g in SETTINGS_GROUPS]
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def windows_line(command):
    """Formats a Windows command line in Unreal's way: -Key="value with spaces" (quoted value, not quoted arg)."""
    parts = []
    for arg in command:
        key, eq, value = arg.partition("=")
        if " " not in arg and '"' not in arg:
            parts.append(arg)
        elif arg.startswith("-") and eq and " " not in key:
            parts.append(f'{key}="{value}"')
        else:
            parts.append(f'"{arg}"')
    return " ".join(parts)


def launch_unreal(prefix, is_editor, is_shipping, extra_args, out_dir, name, quality, size, timeout_s, level=None):
    w, h = size.split("x")
    profile = out_dir / "profiles" / name
    profile.mkdir(parents=True, exist_ok=True)
    ini = out_dir / "ini" / f"{name}.ini"
    write_settings_ini(ini, quality)
    log = out_dir / "logs" / f"{name}.log"
    log.parent.mkdir(parents=True, exist_ok=True)

    cmd = list(prefix)
    if is_editor:
        if level:
            cmd.append(level)
        cmd += ["-game", "-SkipCompile"]
    elif level:
        cmd.append(level)

    cmd += [
        "-NotInstalled", "-RenderOffscreen", "-unattended", "-nosound",
        "-windowed", "-ForceRes", f"-ResX={w}", f"-ResY={h}",
        f"-ProfileDir={profile}", f"-abslog={log}",
        '-ExecCmds=t.MaxFPS 0, r.VSync 0, r.ScreenPercentage 100',
    ]
    if is_shipping:
        user_dir = out_dir / "user" / name
        user_dir.mkdir(parents=True, exist_ok=True)
        cmd.append(f"-UserDir={user_dir}")
    else:
        cmd.append(f"-GameUserSettingsINI={ini}")
    cmd += list(extra_args)

    t0 = time.time()
    flags = getattr(subprocess, "CREATE_NO_WINDOW", 0)
    popen_arg = windows_line(cmd) if os.name == "nt" else cmd
    proc = subprocess.Popen(popen_arg, cwd=str(GAME), stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, creationflags=flags)
    trouble = ""
    try:
        rc = proc.wait(timeout=timeout_s)
        if rc:
            trouble = f"exit {rc}"
    except subprocess.TimeoutExpired:
        trouble = f"timeout after {timeout_s}s"
    finally:
        if proc.poll() is None:
            if os.name == "nt":
                subprocess.run(["taskkill", "/PID", str(proc.pid), "/T", "/F"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            else:
                proc.kill()
            proc.wait()
    elapsed = time.time() - t0
    print(f"    {name}: {elapsed:.1f}s{(' (' + trouble + ')') if trouble else ''}", flush=True)
    return log, elapsed, trouble


def collect_file(rel_subpath, saved_roots, out_dir, name, dest_path):
    candidates = [
        out_dir / "user" / name / "Saved" / rel_subpath,
        *[r / rel_subpath for r in saved_roots],
    ]
    existing = [p for p in candidates if p.is_file()]
    if not existing:
        return None
    newest = max(existing, key=lambda p: p.stat().st_mtime)
    dest_path.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(newest, dest_path)
    return dest_path


# ---------------------------------------------------------------- worker execution

def run_worker(args):
    plan = {j["id"]: j for j in build_plan()}
    job = plan[args.job_id]
    out_dir = Path(args.out).resolve()
    prefix, is_editor, is_shipping, saved_roots = find_game(args.exe, args.engine, args.editor)
    shots_dir = out_dir / "shots" / job["id"]
    results_dir = out_dir / "results"
    results_dir.mkdir(parents=True, exist_ok=True)

    kind = job["kind"]
    if kind in ("abba", "shots_only"):
        repeats = 1 if kind == "shots_only" else args.repeats
        block_s = 2.0 if kind == "shots_only" else args.block_seconds
        switches = job["switches"]
        scene = job["scene"]
        for rep in range(1, repeats + 1):
            tag = f"{args.tag}_{job['id']}_r{rep}"
            run_name = f"{job['id']}_r{rep}"
            game_args = [
                f"-SpeedTest={scene}",
                f"-SpeedTag={tag}",
                f"-SpeedCompare={'+'.join(switches)}",
                f"-SpeedCompareSeconds={block_s:.1f}",
                "-Seed=1",
            ]
            if job.get("warmup"):
                game_args.append(f"-SpeedWarmup={job['warmup']}")
            if job.get("speed_on"):
                game_args.append("-SpeedOn=" + "+".join(job["speed_on"]))
            if job.get("extra"):
                game_args += list(job["extra"])
            # Capture picture pairs on pass 1 for every job with visual switches.
            if job.get("shots") and rep == 1:
                shots_dir.mkdir(parents=True, exist_ok=True)
                game_args.append(f"-SpeedShots={shots_dir}")
            # Generous timeout: 4 blocks * block_s * switches (up to 3 choices each) + load & warmup buffer.
            est_s = max(180, int(len(switches) * 3 * 4 * block_s + job.get("warmup", 4) + 180))
            log, elapsed, trouble = launch_unreal(
                prefix, is_editor, is_shipping, game_args, out_dir, run_name,
                job["quality"], args.size, est_s,
            )
            dest = results_dir / f"{job['id']}_r{rep}-compare.json"
            found = collect_file(Path("SpeedTests") / f"{tag}-{scene}-compare.json", saved_roots, out_dir, run_name, dest)
            if not found:
                print(f"    WARNING: missing compare JSON for {run_name} (log: {log})", flush=True)
                if trouble:
                    return 1
        return 0

    if kind == "tune_abba":
        # Mirrored ABBA across 4 launches: OFF (A1), ON (B1), ON (B2), OFF (A2).
        switch = job["switch"]
        scene = job["scene"]
        arms = [("a1", 0), ("b1", 1), ("b2", 1), ("a2", 0)]
        records = []
        for arm_name, val in arms:
            run_name = f"{job['id']}_{arm_name}"
            tune_file = out_dir / "tune" / f"{run_name}.json"
            tune_file.parent.mkdir(parents=True, exist_ok=True)
            tune_file.write_text(json.dumps({"other": {switch: {"value": val}}}), encoding="utf-8")
            tag = f"{args.tag}_{run_name}"
            game_args = [
                f"-SpeedTest={scene}",
                f"-SpeedTag={tag}",
                f"-SpeedSeconds={job['seconds']}",
                f"-SpeedWarmup={job.get('warmup', 3)}",
                f"-TuneFile={tune_file}",
                "-Seed=1",
                *job.get("extra", []),
            ]
            log, elapsed, trouble = launch_unreal(
                prefix, is_editor, is_shipping, game_args, out_dir, run_name,
                job["quality"], args.size, max(240, job["seconds"] + 180),
            )
            json_dest = results_dir / f"{run_name}-speed.json"
            collected = collect_file(Path("SpeedTests") / f"{tag}.json", saved_roots, out_dir, run_name, json_dest)
            metrics = parse_tune_run(collected, log)
            metrics.update({"arm": arm_name, "value": val, "wall_s": round(elapsed, 2), "trouble": trouble})
            records.append(metrics)
        summary_path = results_dir / f"{job['id']}-tune-abba.json"
        summary_path.write_text(json.dumps({
            "job_id": job["id"], "scene": scene, "switch": switch,
            "note": job["note"], "arms": records,
        }, indent=2), encoding="utf-8")
        return 0

    if kind == "menu_test":
        run_name = job["id"]
        tag = f"{args.tag}_runaway"
        game_args = [f"-MenuTest={job['menu_test']}", f"-MenuTag={tag}"]
        log, elapsed, trouble = launch_unreal(
            prefix, is_editor, is_shipping, game_args, out_dir, run_name,
            job["quality"], args.size, 240, level=job["level"],
        )
        # Copy captured screenshots and parse MENU: ALL GOOD / FAILED lines.
        shots_dir.mkdir(parents=True, exist_ok=True)
        copied = []
        for root in [out_dir / "user" / run_name / "Saved", *saved_roots]:
            for sub in ("MenuTests", "Screenshots/Windows", "Screenshots/WindowsEditor", "Screenshots"):
                d = root / sub
                if d.is_dir():
                    for png in d.glob(f"*{tag}*.png"):
                        target = shots_dir / png.name
                        shutil.copy2(png, target)
                        copied.append(target.name)
        log_txt = log.read_text(encoding="utf-8-sig", errors="replace") if log.is_file() else ""
        passed = "MENU: ALL GOOD," in log_txt and "MENU: FAILED," not in log_txt
        (results_dir / f"{job['id']}-menu.json").write_text(json.dumps({
            "job_id": job["id"], "passed": passed, "trouble": trouble,
            "shots": sorted(set(copied)), "log": str(log),
        }, indent=2), encoding="utf-8")
        return 0 if passed else 1

    return 0


def parse_tune_run(speed_json_path, log_path):
    """Extracts frame/worst/1%-low ms plus load-time and shader-wait telemetry from a tune_abba run."""
    out = {"avg_ms": None, "low_1_ms": None, "worst_ms": None, "shader_wait_s": None, "late_psos": 0, "load_open_ms": None}
    if speed_json_path and Path(speed_json_path).is_file():
        data = json.loads(Path(speed_json_path).read_text(encoding="utf-8-sig"))
        scenes = [s for s in data.get("scenes", []) if not s.get("skipped")]
        if scenes:
            s = scenes[0]
            out["avg_ms"] = s.get("avg_ms")
            out["low_1_ms"] = s.get("low_1_ms")
            out["worst_ms"] = s.get("worst_ms")
    if log_path and Path(log_path).is_file():
        txt = Path(log_path).read_text(encoding="utf-8-sig", errors="replace")
        m = re.search(r"Shaders: the loading screen of \w+ waited ([\d.]+) s", txt)
        if m:
            out["shader_wait_s"] = float(m.group(1))
        out["late_psos"] = len(re.findall(r"Runtime \w+ PSO creation hitch", txt))
        m2 = re.search(r"LoadBook: .*?open ([\d.]+) ms", txt, re.I)
        if m2:
            out["load_open_ms"] = float(m2.group(1))
    return out


# ---------------------------------------------------------------- statistical aggregation & report

def combine_abba_rows(rows):
    """Combines repeated ABBA compare rows for one (scene, key, choice) into gain_ms +- ci95_ms.

    Sign convention from SpeedSwitches.cpp:
      frame_ms_saved = Usual(OFF) - Changed(ON).
      Positive gain_ms => ON is faster. Negative gain_ms => ON is slower (costs -gain_ms).
    """
    n = len(rows)
    gains = [float(r.get("frame_ms_saved", 0.0)) for r in rows]
    games = [float(r.get("game_ms_saved", 0.0)) for r in rows]
    draws = [float(r.get("draw_ms_saved", 0.0)) for r in rows]
    gpus = [float(r.get("gpu_ms_saved", 0.0)) for r in rows]
    low1s = [float(r.get("low_1_ms_saved", 0.0)) for r in rows]
    dcs = [float(r.get("draw_calls_saved", 0.0)) for r in rows]
    usual_ms = statistics.mean([float(r.get("frame_ms_usual", 0.0)) for r in rows])
    frames = sum(int(r.get("frames", 0)) for r in rows)
    mean_gain = statistics.mean(gains)

    if n == 1:
        # Single ABBA pass: use the engine's own within-pass + A1/B1 vs A2/B2 95% CI.
        ci95 = float(rows[0].get("frame_ms_ci95", 0.0))
    else:
        # Each ABBA pass contains 2 mirrored half-pairs (A1-B1 and A2-B2), so n passes yield 2*n pairs (df = 2*n - 1).
        between_se = statistics.stdev(gains) / math.sqrt(n)
        within_se = math.sqrt(sum((float(r.get("frame_ms_se", 0.0)) ** 2) for r in rows)) / n
        total_se = math.sqrt(between_se ** 2 + within_se ** 2)
        ci95 = t_crit(2 * n - 1) * total_se

    return {
        "passes": n,
        "frames": frames,
        "usual_ms": round(usual_ms, 2),
        "gain_ms": round(mean_gain, 2),
        "ci95_ms": round(ci95, 2),
        "game_ms": round(statistics.mean(games), 2),
        "draw_ms": round(statistics.mean(draws), 2),
        "gpu_ms": round(statistics.mean(gpus), 2),
        "low1_ms": round(statistics.mean(low1s), 2),
        "dc_saved": round(statistics.mean(dcs), 0),
    }


def classify_row(key, stats):
    gain, ci = stats["gain_ms"], stats["ci95_ms"]
    if key in SHADOW_SWITCHES:
        cost = -gain
        if cost + ci < SHADOW_BUDGET_MS:
            return f"UNDER {SHADOW_BUDGET_MS:.1f}ms (check look -> ON)"
        if cost - ci >= SHADOW_BUDGET_MS:
            return f"OVER {SHADOW_BUDGET_MS:.1f}ms (-> OUT)"
        return f"BORDERLINE ({cost:+.2f} +- {ci:.2f} ms)"
    if gain - ci >= 0.20:
        return "FASTER (check look -> ON)"
    if gain + ci <= -0.20:
        return "SLOWER (-> OUT)"
    if abs(gain) + ci < 0.20:
        return "NO GAIN (<0.2ms -> OUT)"
    return "UNCLEAR (re-run or OUT)"


def find_shot_pair(shots_root, job_id, scene, key, value):
    d = shots_root / job_id
    if not d.is_dir():
        return None
    # SpeedSwitches.cpp writes <scene>-<key>-base.png or <scene>-<key>-<val>-base.png
    val_str = f"{value:g}" if isinstance(value, (int, float)) else str(value)
    for stem in (f"{scene}-{key}-{val_str}", f"{scene}-{key}"):
        a = d / f"{stem}-base.png"
        b = d / f"{stem}-changed.png"
        if a.is_file() and b.is_file():
            return (a, b)
    return None


def summarize_results(out_dir):
    """Reads all result JSONs in out_dir/results and writes report.md + report.json."""
    out_dir = Path(out_dir).resolve()
    results_dir = out_dir / "results"
    shots_root = out_dir / "shots"
    plan = build_plan()
    job_by_id = {j["id"]: j for j in plan}

    grouped = {}  # (job_id, scene, key, choice, value) -> [row, ...]
    for p in sorted(results_dir.glob("*-compare.json")):
        m = re.match(r"^(.+)_r(\d+)-compare\.json$", p.name)
        if not m:
            continue
        job_id = m.group(1)
        data = json.loads(p.read_text(encoding="utf-8-sig"))
        scene = data.get("scene", "")
        for r in data.get("compared", []):
            k = (job_id, scene, r.get("key", ""), r.get("choice", ""), r.get("value", 0))
            grouped.setdefault(k, []).append(r)

    summary_rows = []
    for (job_id, scene, key, choice, value), rows in sorted(grouped.items()):
        st = combine_abba_rows(rows)
        verdict = classify_row(key, st)
        pair = find_shot_pair(shots_root, job_id, scene, key, value)
        summary_rows.append({
            "job_id": job_id,
            "group": job_by_id.get(job_id, {}).get("group", ""),
            "scene": scene,
            "key": key,
            "choice": choice,
            "value": value,
            "is_shadow": key in SHADOW_SWITCHES,
            "visual": key in VISUAL_SWITCHES,
            "shots": [str(pair[0].relative_to(out_dir)), str(pair[1].relative_to(out_dir))] if pair else [],
            "verdict": verdict,
            **st,
        })

    tune_rows = []
    for p in sorted(results_dir.glob("*-tune-abba.json")):
        d = json.loads(p.read_text(encoding="utf-8-sig"))
        arms = d.get("arms", [])
        off = [a for a in arms if a.get("value") == 0]
        on = [a for a in arms if a.get("value") == 1]

        def diff_metric(field):
            va = [a[field] for a in off if a.get(field) is not None]
            vb = [a[field] for a in on if a.get(field) is not None]
            if not va or not vb:
                return None, None
            mean_d = statistics.mean(va) - statistics.mean(vb)
            pairs = [x - y for x, y in zip(va, vb)]
            ci = (t_crit(len(pairs) - 1) * statistics.stdev(pairs) / math.sqrt(len(pairs))) if len(pairs) > 1 else 0.0
            return round(mean_d, 2), round(ci, 2)

        avg_d, avg_ci = diff_metric("avg_ms")
        low1_d, low1_ci = diff_metric("low_1_ms")
        worst_d, worst_ci = diff_metric("worst_ms")
        wall_d, _ = diff_metric("wall_s")
        tune_rows.append({
            "job_id": d["job_id"], "scene": d["scene"], "switch": d["switch"], "note": d.get("note", ""),
            "avg_gain_ms": avg_d, "avg_ci95_ms": avg_ci,
            "low1_gain_ms": low1_d, "low1_ci95_ms": low1_ci,
            "worst_gain_ms": worst_d, "worst_ci95_ms": worst_ci,
            "wall_saved_s": wall_d,
            "off_late_psos": sum(a.get("late_psos", 0) for a in off),
            "on_late_psos": sum(a.get("late_psos", 0) for a in on),
        })

    menu_rows = []
    for p in sorted(results_dir.glob("*-menu.json")):
        menu_rows.append(json.loads(p.read_text(encoding="utf-8-sig")))

    # Build one clean Markdown + plain-text report.
    now = datetime.datetime.now().strftime("%Y-%m-%d %H:%M")
    md = [
        f"# Off-Switch & Shadow Measurement Report ({now})",
        "",
        "Positive **Gain (ms)** means turning the switch **ON** makes frames **faster** (`OFF - ON`).",
        "Negative **Gain (ms)** means turning the switch **ON** costs `-Gain` ms per frame.",
        f"Shadow rule: keep **ON** if it looks better and costs **< {SHADOW_BUDGET_MS:.1f} ms**; otherwise remove.",
        "",
        "## Frame-Time ABBA Results",
        "",
        "| Switch | Choice | Scene | OFF ms | Gain ms (± 95% CI) | Game | Draw | GPU | 1% Low | Draw Calls | Picture Pair | Verdict |",
        "|---|---|---|---:|---:|---:|---:|---:|---:|---:|---|---|",
    ]
    # Shadows first, then sorted by absolute gain descending.
    ordered = sorted(summary_rows, key=lambda r: (0 if r["is_shadow"] else 1, -abs(r["gain_ms"]), r["key"], r["scene"]))
    for r in ordered:
        shot_txt = "yes (`" + r["shots"][0] + "` / `" + r["shots"][1] + "`)" if r["shots"] else ("MISSING" if r["visual"] else "-")
        md.append(
            f"| `{r['key']}` | {r['choice']} | `{r['scene']}` | {r['usual_ms']:.2f} "
            f"| **{r['gain_ms']:+.2f} ± {r['ci95_ms']:.2f}** | {r['game_ms']:+.2f} | {r['draw_ms']:+.2f} | {r['gpu_ms']:+.2f} "
            f"| {r['low1_ms']:+.2f} | {r['dc_saved']:+.0f} | {shot_txt} | {r['verdict']} |"
        )

    if tune_rows:
        md += [
            "",
            "## Load-Time & Hitch ABBA Results (`AirportPrepareFlight`, `ShaderPrepCrowd`)",
            "",
            "| Switch | Scene | Avg Gain ms (± CI) | 1% Low Gain ms (± CI) | Worst Frame Gain ms (± CI) | Wall Saved s | Late PSOs (OFF -> ON) | Notes |",
            "|---|---|---:|---:|---:|---:|---:|---|",
        ]
        for r in tune_rows:
            def fmt(v, c):
                return f"{v:+.2f} ± {c:.2f}" if v is not None and c is not None else "-"
            md.append(
                f"| `{r['switch']}` | `{r['scene']}` | {fmt(r['avg_gain_ms'], r['avg_ci95_ms'])} "
                f"| {fmt(r['low1_gain_ms'], r['low1_ci95_ms'])} | {fmt(r['worst_gain_ms'], r['worst_ci95_ms'])} "
                f"| {r['wall_saved_s']:+.2f}s | {r['off_late_psos']} -> {r['on_late_psos']} | {r['note']} |"
                if r["wall_saved_s"] is not None else
                f"| `{r['switch']}` | `{r['scene']}` | {fmt(r['avg_gain_ms'], r['avg_ci95_ms'])} "
                f"| {fmt(r['low1_gain_ms'], r['low1_ci95_ms'])} | {fmt(r['worst_gain_ms'], r['worst_ci95_ms'])} "
                f"| - | {r['off_late_psos']} -> {r['on_late_psos']} | {r['note']} |"
            )

    if menu_rows:
        md += ["", "## Runaway Chest Arrow Verification (`-MenuTest=runaway`)", ""]
        for m in menu_rows:
            status = "PASS" if m.get("passed") else "FAIL"
            md.append(f"- **{status}** — screenshots: {', '.join(m.get('shots', [])) or 'none'}")

    md_text = "\n".join(md) + "\n"
    (out_dir / "report.md").write_text(md_text, encoding="utf-8")
    (out_dir / "report.json").write_text(json.dumps({
        "generated": now, "abba": ordered, "load_abba": tune_rows, "menu": menu_rows,
    }, indent=2), encoding="utf-8")

    print("\n" + md_text, flush=True)
    print(f"Saved report to {out_dir / 'report.md'} and pictures under {shots_root}", flush=True)
    return ordered


# ---------------------------------------------------------------- CLI

def select_jobs(only_arg):
    plan = build_plan()
    if not only_arg:
        return plan
    wanted = {x.strip().lower() for x in only_arg.split(",") if x.strip()}
    selected = [j for j in plan if j["id"].lower() in wanted or j["group"].lower() in wanted]
    if not selected:
        groups = sorted({j["group"] for j in plan})
        sys.exit(f"No jobs matched --only={only_arg}. Groups: {', '.join(groups)}")
    return selected


def main():
    ap = argparse.ArgumentParser(description="Measure unmeasured off-by-default speed switches and shadow candidates on PC.")
    ap.add_argument("--only", default="", help="Comma-separated job IDs or groups (shadows,late,cpu,race,airport,load,runaway)")
    ap.add_argument("--block-seconds", type=float, default=6.0, help="Seconds per A/B/B/A block (default: 6.0; >=5s resolves 0.2ms)")
    ap.add_argument("--repeats", type=int, default=2, help="Number of mirrored ABBA passes per job (default: 2 -> 4 paired diffs)")
    ap.add_argument("--size", default="1920x1080", help="Offscreen render size (default: 1920x1080)")
    ap.add_argument("--exe", default=None, help="Path to packaged WipeoutBuggy.exe (auto-detected if omitted)")
    ap.add_argument("--engine", default=None, help="UE 5.9 root if using --editor")
    ap.add_argument("--editor", action="store_true", help="Use UnrealEditor-Cmd.exe -game instead of a packaged build")
    ap.add_argument("--turn", default=TURN_DEFAULT, help=f"Shared heavy-job queue script (default: {TURN_DEFAULT})")
    ap.add_argument("--no-queue", action="store_true", help="Run directly without turn.sh (only when you already hold the PC)")
    ap.add_argument("--out", default=None, help="Output folder (default: Game/Saved/OffSwitchAudit/<timestamp>)")
    ap.add_argument("--tag", default=None, help="Run tag (default: timestamp)")
    ap.add_argument("--dry-run", action="store_true", help="Print the planned queue commands without launching Unreal")
    ap.add_argument("--report", default=None, help="Rebuild and print the table from an existing output folder without running Unreal")
    # Internal worker mode invoked inside turn.sh ticket
    ap.add_argument("--worker", action="store_true", help=argparse.SUPPRESS)
    ap.add_argument("--job-id", default=None, help=argparse.SUPPRESS)
    args = ap.parse_args()

    if args.report:
        summarize_results(args.report)
        return 0

    if args.worker:
        return run_worker(args)

    tag = args.tag or datetime.datetime.now().strftime("audit-%Y%m%d-%H%M%S")
    out_dir = Path(args.out).resolve() if args.out else (GAME / "Saved" / "OffSwitchAudit" / tag)
    jobs = select_jobs(args.only)

    print(f"Off-switch & shadow PC audit: {len(jobs)} jobs, {args.repeats}x ABBA ({args.block_seconds:.1f}s/block), {args.size}")
    print(f"Output folder: {out_dir}", flush=True)
    if not args.dry_run:
        out_dir.mkdir(parents=True, exist_ok=True)
        # Validate build exists up front before waiting in the queue.
        find_game(args.exe, args.engine, args.editor)

    failures = []
    for i, job in enumerate(jobs, 1):
        print(f"\n[{i}/{len(jobs)}] {job['id']} ({job['group']}) — {job['note']}", flush=True)
        worker_args = [
            f"--job-id={job['id']}",
            f"--out={out_dir.as_posix()}",
            f"--tag={tag}",
            f"--block-seconds={args.block_seconds}",
            f"--repeats={args.repeats}",
            f"--size={args.size}",
        ]
        if args.exe:
            worker_args.append(f"--exe={Path(args.exe).resolve().as_posix()}")
        if args.engine:
            worker_args.append(f"--engine={Path(args.engine).resolve().as_posix()}")
        if args.editor:
            worker_args.append("--editor")
        rc = run_in_queue(args.turn, worker_args, use_queue=not args.no_queue, dry_run=args.dry_run)
        if rc != 0:
            failures.append((job["id"], rc))
            print(f"  WARNING: job {job['id']} exited with code {rc} (continuing remaining jobs)", flush=True)

    if args.dry_run:
        print("\nDry run complete. No Unreal processes were started.")
        return 0

    summarize_results(out_dir)
    if failures:
        print(f"\nCompleted with {len(failures)} job failure(s): {failures}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
