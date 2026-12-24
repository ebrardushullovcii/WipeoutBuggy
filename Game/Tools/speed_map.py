#!/usr/bin/env python3
"""
speed_map.py: Generates docs/speed-map.md from the newest perf-all switch comparisons,
ABBA cost maps, fullscreen vs. offscreen checks, scene baselines, and X-ray breakdowns.

Usage:
  python Game/Tools/speed_map.py --results <results-dir> --traces <traces-dir> --out docs/speed-map.md
"""
import argparse
import datetime
import glob
import json
import os
import subprocess


def git_info(repo_dir):
    def run(cmd):
        try:
            return subprocess.check_output(cmd, cwd=repo_dir, text=True, stderr=subprocess.DEVNULL).strip()
        except Exception:
            return "unknown"
    return {
        "commit": run(["git", "rev-parse", "--short", "HEAD"]),
        "branch": run(["git", "rev-parse", "--abbrev-ref", "HEAD"]),
        "subject": run(["git", "log", "-1", "--no-merges", "--format=%s"]),
    }


def load_json(path):
    if not path or not os.path.isfile(path):
        return None
    try:
        return json.load(open(path, encoding="utf-8-sig"))
    except Exception:
        return None


def fmt_ms(v):
    return f"{v:.2f}" if isinstance(v, (int, float)) else "-"


def fmt_saved(v, ci=None):
    if not isinstance(v, (int, float)):
        return "-"
    if isinstance(ci, (int, float)) and ci > 0:
        return f"{v:+.2f} ± {ci:.2f}"
    return f"{v:+.2f}"


def certainty_label(saved, ci):
    if not isinstance(saved, (int, float)) or not isinstance(ci, (int, float)):
        return "rough"
    if abs(saved) > ci and abs(saved) >= 0.15:
        return "certain"
    if ci <= 0.15 and abs(saved) < 0.15:
        return "near zero"
    return "noisy"


def generate_markdown(args, repo_dir):
    info = git_info(repo_dir)
    now = datetime.datetime.now().strftime("%Y-%m-%d %H:%M")

    # Separate optimization-switch compares, resolution matrix compares, cost-map compares, and isolated test branches
    opt_compare_by_scene = {}   # sc -> (latest_path, latest_data, dict[(key, choice)->row])
    res_compare_by_scene = {}
    costmap_by_scene = {}
    test_branch_compare = {}    # (branch, sc) -> (latest_path, latest_data, list[row])
    if args.results and os.path.isdir(args.results):
        for p in sorted(glob.glob(os.path.join(args.results, "*-compare.json")), key=os.path.getmtime):
            bn = os.path.basename(p)
            if bn.startswith("latest-"):
                continue
            d = load_json(p)
            if not d or "compared" not in d:
                continue
            sp = d.get("screen_percentage") or d.get("resolution_quality") or 0
            rows = d["compared"]
            sc = d.get("scene", bn)
            branch = d.get("branch") or ("perf-one-paint" if bn.startswith("one-paint-") else ("perf-tower-skins" if "tower-skin" in bn else "perf-all"))
            if branch != "perf-all":
                test_branch_compare[(branch, sc)] = (p, d, rows)
                continue
            opts = [r for r in rows if r.get("optimization")]
            res_rows = [r for r in rows if r.get("category") == "Resolutions"]
            non_opts = [r for r in rows if not r.get("optimization") and r.get("category") != "Resolutions"]
            def merge_bucket(bucket, new_rows):
                if not new_rows:
                    return
                prev = bucket.get(sc)
                prev_sp = (prev[1].get("screen_percentage") or prev[1].get("resolution_quality") or 0) if prev else 0
                if not prev or (sp >= 99 and prev_sp < 99):
                    merged = {(r.get("key"), r.get("choice", "")): r for r in new_rows}
                    bucket[sc] = (p, d, merged)
                elif sp >= 99 or prev_sp < 99:
                    merged = dict(prev[2])
                    for r in new_rows:
                        merged[(r.get("key"), r.get("choice", ""))] = r
                    bucket[sc] = (p, d, merged)
            merge_bucket(opt_compare_by_scene, opts)
            merge_bucket(res_compare_by_scene, res_rows)
            merge_bucket(costmap_by_scene, non_opts)

    # Collect newest scene baseline results (preferring 100%-resolution perf-all runs)
    scene_latest = {}
    if args.results and os.path.isdir(args.results):
        all_jsons = sorted(glob.glob(os.path.join(args.results, "*.json")), key=os.path.getmtime)
        ordered = [p for p in all_jsons if not os.path.basename(p).startswith("perf-all-")] + \
                  [p for p in all_jsons if os.path.basename(p).startswith("perf-all-")]
        for p in ordered:
            bn = os.path.basename(p)
            if bn.startswith(("fscmp-", "latest-", "fullscreen-", "clipvault-")) or bn.endswith(("-compare.json", "-summary.json", "-noise.json", ".xray.json")):
                continue
            d = load_json(p)
            if not d or "scenes" not in d:
                continue
            sp = d.get("screen_percentage") or d.get("resolution_quality") or 0
            tag = d.get("tag", bn)
            for s in d["scenes"]:
                if s.get("skipped"):
                    continue
                k = s["name"].lower()
                prev = scene_latest.get(k)
                prev_sp = (prev[2].get("screen_percentage") or prev[2].get("resolution_quality") or 0) if prev else 0
                if not prev or sp >= 99 or prev_sp < 99:
                    scene_latest[k] = (p, tag, d, s)

    # Fullscreen vs offscreen check & ClipVault certainty summary
    fs_check = load_json(args.fullscreen_json) if args.fullscreen_json else load_json(os.path.join(args.results, "fullscreen-vs-offscreen.json"))
    clipvault_cmp = load_json(os.path.join(args.results, "clipvault-abba-summary.json")) if args.results else None

    # Collect newest X-ray JSONs from both traces and results
    xray_candidates = []
    for folder in (args.traces, args.results):
        if folder and os.path.isdir(folder):
            xray_candidates.extend(glob.glob(os.path.join(folder, "*.xray.json")))
    xray_candidates.sort(key=os.path.getmtime, reverse=True)
    xray_files = []
    seen_traces = set()
    for p in xray_candidates:
        d = load_json(p)
        if not d:
            continue
        key = os.path.basename(d.get("trace", p))
        if key in seen_traces:
            continue
        seen_traces.add(key)
        xray_files.append((p, d))
        if len(xray_files) >= 5:
            break

    lines = []
    lines.append("# Wipeout Buggy — Live Speed Map")
    lines.append("")
    lines.append(f"*Generated automatically by `Game/Tools/speed_map.py` on **{now}** from commit `{info['commit']}` (`{info['branch']}`: {info['subject']}).*")
    lines.append("")
    lines.append("> **Goal:** slowest 1% never below **144 fps (6.94 ms)** at **100% internal resolution (`r.ScreenPercentage 100`, 1920×1080)**, then push toward 500 fps without hurting visuals or gameplay.")
    lines.append("> **Measurement rule:** Always verify internal render scale (`r.ScreenPercentage 100` -> `TSR.History.Guide` **33.75 MB**, vs. UE default auto ~75% -> 19.25 MB). Do **not** mix pre-16:25 75%-auto averages or quiet-PC averages with runs taken while browser video is playing; within-run ABBA switch deltas stay valid.")
    lines.append("")
    lines.append("Re-generate anytime:")
    lines.append("```sh")
    lines.append("python Game/Tools/speed_map.py --results <results-dir> --traces <traces-dir> --out docs/speed-map.md")
    lines.append("```")
    lines.append("")

    # Section 0: Executive summary of where time actually goes right now (synthesized from 100%-res X-rays & ABBA)
    lines.append("## 0. Where to Cut First — Biggest Verified Costs (100% 1080p)")
    lines.append("")
    lines.append("Synthesized from 100%-resolution `perf-all` CSV X-rays (`perf-all-162814-1`, before `VsmTune`/`OccBuf2`/`LightShapes`/`PoolSleep`/`BuggyClean`), headless Unreal Insights `.utrace`, and lab-audited 100%-resolution A/B sweeps:")
    lines.append("")
    lines.append("| Pipeline Stage | Hotspot | Measured Cost (100% 1080p) | Source & Verified Laws |")
    lines.append("|---|---|---:|---|")
    lines.append("| **GPU** | `BasePass` + `PrePass` + `NaniteBasePass` + `NaniteVisBuffer` | **2.52–3.56 ms** (`perf-all`) | `towers_35` 3.56 ms, `merged_crowd` 3.28 ms, `crowd_700` 2.52 ms (before `LightShapes` 12× puff tri cut!) |")
    lines.append("| **GPU** | `ShadowDepths` + `ShadowProjection` | **1.75–2.48 ms** (`perf-all`) | Already down from **12.45 ms** (`next` `merged_crowd`) via soft weapon shadows; `VsmTune` + `ShadowTurns` (`L2`) attack the rest; only **9–38 of 700** surfers cast shadows |")
    lines.append("| **GPU** | `TemporalSuperResolution` + `RenderVelocities` + `PostProcess` | **1.95–2.23 ms** (`perf-all`) | TSR 100% history = 1.53–1.63 ms (`perf-all`), TSR 200% adds +0.88–1.04 ms; **keep Software VRS + CAS ON** (turning off *hurts* GPU by +0.17 to +1.54 ms across 3 tests!) |")
    lines.append("| **GPU** | `SSAO` + `ReflectionEnvironment` + `Lights` | **0.99–1.12 ms** (`perf-all`) | `SSAO` 0.50–0.51 ms, `ReflectionEnvironment` 0.17–0.19 ms, `Lights` 0.14–0.16 ms |")
    lines.append("| **GPU** | `SingleLayerWater` + `SingleLayerWaterDepthPrepass` | **0.53–0.65 ms** (Coast) | Active whenever ocean is visible (`merged_crowd` 0.53 ms, `towers_35` 0.65 ms) |")
    lines.append("| **GPU + RenderThread** | `BeginOcclusionTests` (hardware occlusion queries) | **823 DC (`towers_35`), 453 DC (`crowd_700`)** + **0.52–0.61 ms GPU** | **38% of all 2,189 draw calls** in `towers_35`; `O1_never_ask` cuts **-779 DC / -6.40 ms Frame** (`towers_35` 50 → 76 fps); `OccBuf2` cuts **-3.25 ms Draw** (`crowd_700`) |")
    lines.append("| **RenderThread** | `EventWait/Visibility` + `InitViews_Scene` | **3.50–3.96 ms** (max **39.5 ms**) | **#1 RenderThread bottleneck** on 100% `perf-all` (`merged_crowd` 3.76 ms, `towers_35` 3.36 ms, `crowd_700` 3.25 ms) |")
    lines.append("| **RenderThread** | `RenderOther` + `RDG_CollectResources` + `RDG` + `RDG_Execute` | **4.83–5.62 ms** (`perf-all`) | Scales directly with draw calls (`2,189` `towers_35`, `1,831` `crowd_700`, `519` `merged_crowd`) — `TowerSkins` + `OneCar`/`OneTank` attack this |")
    lines.append("| **RenderThread** | `RenderShadows` + `ShadowInitDynamic` (RT + Workers) | **0.84–1.01 ms RT** + **0.45–0.55 ms workers** | Cuts cleanly with `ShadowTurns` / `TowerSkins` |")
    lines.append("| **GameThread** | `EndOfFrameUpdates` (`DeferredRenderUpdates` / transforms) | **0.90–1.54 ms** (max **18.9 ms**) | Largest non-gameplay chunk inside `unreal_and_unnamed` (`crowd_700` 1.54 ms, `towers_35` 1.23 ms); `PoolSleep` + `AsyncEof` attack this |")
    lines.append("| **GameThread** | `UI` / Slate (`WB_SRoundScreens_OnPaint` + layout) | **0.69–0.72 ms** (max **15.5 ms**) | Steady ~0.70 ms plus 1% low spikes; `HudCache` (`SInvalidationPanel`) attacks this |")
    lines.append("| **GameThread** | `surfers_walk` + `surfers_draw` (`WB_ACrowd_Advance/Draw`) | **0.74–1.23 ms** (`perf-all`) | Surfers are CPU-bound: +1,100 surfers (400→1,500) add only **+0.31 ms GPU** |")
    lines.append("| **GameThread** | `weapons_draw` + `weapons` (`WB_AArsenal_Draw/Advance`) | **0.95–1.43 ms** (`perf-all`) | `merged_crowd` 1.43 ms, `crowd_700` 0.95 ms |")
    lines.append("| **GameThread** | `towers_aim` + `towers_move_parts` | **0.59–0.64 ms** (`perf-all`) | 35–45 towers (`towers_35` 0.59 ms, `crowd_700` 0.64 ms) |")
    lines.append("| **GameThread + Workers** | `Physics` + `SyncBodies` + `EventWait/EndPhysics` | **0.51–0.70 ms GT** + **0.68–1.21 ms workers** | **Severe 1% low killer:** `EventWait/EndPhysics` spikes to **43.6 ms (`crowd_700`) / 91.6 ms (`merged_crowd`)**; `BuggyClean` disables buggy overlaps |")
    lines.append("| **Renderer Choice** | **Desktop Lean SM6 (`ren-ed-lean`) vs. Mobile Forward (`ren-mobfwd`)** | **97 / 109 fps** vs. **84 / 103 fps** | **Desktop Lean SM6 beats Mobile Forward in real FPS** (`4.1–6.7 ms` GPU, `2.8–3.4 ms` RHI, `2.4–2.9M` tris vs Mobile's `5.5–12.9 ms` RHI & `5.8–7.3M` tris without Nanite); **keep Nanite ON** (`r.Nanite 0` saves only 0.39 ms GPU & adds +129 DC) |")
    lines.append("")

    if not opt_compare_by_scene:
        lines.append("## 1. Optimizations: Everything On vs. Off & Each Switch by Itself (ABBA)")
        lines.append("")
        lines.append("*Queued now at `r.ScreenPercentage 100` (`perf-lab-switches2` on `crowd_700+towers_35+merged_crowd` covering `AllOpts`, `AllCodeOpts`, `EngineFree`, and all 24 individual optimization switches). Will be filled automatically on completion.*")
        lines.append("")
    if not res_compare_by_scene:
        lines.append("## 2. Render Resolution × TSR History Matrix (ABBA vs. 100% / TSR 100%)")
        lines.append("")
        lines.append("*Queued now (`perf-lab-res` on `towers_35+crowd_700+merged_crowd`: 100% vs. 77%, 75%, 67% × TSR history 100%/200%, with standing-still and driving-fast 1920×1080 PNG picture pairs). Will be filled automatically on completion.*")
        lines.append("")
    if not costmap_by_scene:
        lines.append("## 3. Cost Map — What Still Costs Speed (ABBA)")
        lines.append("")
        lines.append("*Queued now at `r.ScreenPercentage 100` (`perf-lab-costmap2` on `endgame`: 650 surfers, 45 towers w/ merges, 6 super weapons, final boss, Dustin — every subsystem, HUD sign, world layer, render pass, physics, offscreen culling, and 8 big groups). Will be filled automatically on completion.*")
        lines.append("")

    def fmt_res(d):
        sp = d.get("screen_percentage") or d.get("resolution_quality") or 0
        rx, ry = d.get("res_x", 1920), d.get("res_y", 1080)
        ix, iy = d.get("internal_res_x", 0), d.get("internal_res_y", 0)
        tsr = d.get("tsr_history_guide", "")
        base = f"{sp:.0f}% ({ix}×{iy} → {rx}×{ry})" if sp and ix else f"auto (~75%? → {rx}×{ry})"
        return f"{base}, `{tsr}`" if tsr else base

    # Section 1: Optimization Switches (Everything ON vs OFF + Each Switch by Itself)
    if opt_compare_by_scene:
        lines.append("## 1. Optimizations: Everything On vs. Off & Each Switch by Itself (ABBA)")
        lines.append("")
        lines.append("Each optimization is ON by default and toggled OFF in an A1 → B1 → B2 → A2 block within the same run. Positive `Gain ms` means the optimization makes the game **faster**.")
        lines.append("")
        for sc_name, (cpath, cdata, opts_map) in sorted(opt_compare_by_scene.items()):
            opts = list(opts_map.values())
            mtime = datetime.datetime.fromtimestamp(os.path.getmtime(cpath)).strftime("%Y-%m-%d %H:%M")
            lines.append(f"### Scene: `{sc_name}` ({len(opts)} switches, {cdata.get('block_seconds')}s/block, render {fmt_res(cdata)}, measured {mtime})")
            lines.append("")
            lines.append("| Switch | OFF → ON FPS | 1% Low OFF → ON | Gain ms (± 95% CI) | Game gain | Draw gain | GPU gain | 1% Low gain | Draw calls | Certainty |")
            lines.append("|---|---:|---:|---:|---:|---:|---:|---:|---:|---|")
            # Put AllOpts / AllCodeOpts / EngineFree first, then sort rest by largest impact
            priority = {"AllOpts": 0, "AllCodeOpts": 1, "EngineFree": 2}
            opts_sorted = sorted(
                opts,
                key=lambda r: (
                    priority.get(r.get("key", ""), 10),
                    -max(abs(r.get("frame_ms_saved", 0)), abs(r.get("game_ms_saved", 0)), abs(r.get("draw_ms_saved", 0)), abs(r.get("gpu_ms_saved", 0))),
                ),
            )
            for r in opts_sorted:
                gain_f = -r.get("frame_ms_saved", 0.0)
                gain_g = -r.get("game_ms_saved", 0.0)
                gain_d = -r.get("draw_ms_saved", 0.0)
                gain_gpu = -r.get("gpu_ms_saved", 0.0)
                gain_l1 = -r.get("low_1_ms_saved", 0.0)
                gain_dc = -r.get("draw_calls_saved", 0.0)
                ci = r.get("frame_ms_ci95", 0.0)
                f_on = r.get("avg_fps_usual") or (1000.0 / r["frame_ms_usual"] if r.get("frame_ms_usual", 0) > 0.01 else 0.0)
                ms_off = r.get("frame_ms_usual", 0.0) - r.get("frame_ms_saved", 0.0)
                f_off = r.get("avg_fps_changed") or (1000.0 / ms_off if ms_off > 0.01 else 0.0)
                l1_on = r.get("low_1_fps_usual") or (1000.0 / r["low_1_ms_usual"] if r.get("low_1_ms_usual", 0) > 0.01 else 0.0)
                l1_ms_off = r.get("low_1_ms_usual", 0.0) - r.get("low_1_ms_saved", 0.0)
                l1_off = r.get("low_1_fps_changed") or (1000.0 / l1_ms_off if l1_ms_off > 0.01 else 0.0)
                cert = certainty_label(gain_f, ci)
                label = f"**`{r.get('key')}`**" if r.get("key") in priority else f"`{r.get('key')}`"
                lines.append(
                    f"| {label} | {f_off:.0f} → {f_on:.0f} | {l1_off:.0f} → {l1_on:.0f} | "
                    f"{fmt_saved(gain_f, ci)} | {fmt_saved(gain_g)} | {fmt_saved(gain_d)} | "
                    f"{fmt_saved(gain_gpu)} | {fmt_saved(gain_l1)} | {gain_dc:+.0f} | {cert} |"
                )
            lines.append("")

    # Section 1b: Isolated Test Branch Evaluations (NOT merged into perf-all)
    if test_branch_compare:
        lines.append("## 1b. Test Branch Evaluations (Not Merged Into `perf-all`)")
        lines.append("")
        lines.append("Measured on isolated test branches before merge decisions. Positive `Saved ms` means enabling the switch makes the frame faster.")
        lines.append("")
        for (branch_name, sc_name), (cpath, cdata, rows) in sorted(test_branch_compare.items()):
            mtime = datetime.datetime.fromtimestamp(os.path.getmtime(cpath)).strftime("%Y-%m-%d %H:%M")
            lines.append(f"### Branch `{branch_name}` — Scene `{sc_name}` ({cdata.get('block_seconds')}s/block, render {fmt_res(cdata)}, measured {mtime})")
            lines.append("")
            lines.append("| Switch | Base → New FPS | 1% Low Base → New | Frame saved (ms ± 95% CI) | Game saved | Draw saved | GPU saved | Draw calls | Certainty |")
            lines.append("|---|---:|---:|---:|---:|---:|---:|---:|---|")
            for r in rows:
                cert = certainty_label(r.get("frame_ms_saved"), r.get("frame_ms_ci95"))
                ch = f" ({r.get('choice')})" if r.get("choice") else ""
                lines.append(
                    f"| `{r.get('key')}`{ch} — {r.get('what','')} | {r.get('avg_fps_usual',0):.1f} → {r.get('avg_fps_changed',0):.1f} | "
                    f"{r.get('low_1_fps_usual',0):.1f} → {r.get('low_1_fps_changed',0):.1f} | "
                    f"{fmt_saved(r.get('frame_ms_saved'), r.get('frame_ms_ci95'))} | {fmt_saved(r.get('game_ms_saved'))} | "
                    f"{fmt_saved(r.get('draw_ms_saved'))} | {fmt_saved(r.get('gpu_ms_saved'))} | {r.get('draw_calls_saved', 0):+.0f} | {cert} |"
                )
            lines.append("")

    # Section 2: Resolution x TSR History Matrix (100% vs 77/75/67% x TSR 100/200%)
    if res_compare_by_scene:
        lines.append("## 2. Render Resolution × TSR History Matrix (ABBA vs. 100% / TSR 100%)")
        lines.append("")
        lines.append("Compares native 100% (1920×1080) with TSR history 100% against 100%/77%/75%/67% internal render scale at TSR history 100% and 200% inside the same run.")
        lines.append("")
        for sc_name, (cpath, cdata, rrows_map) in sorted(res_compare_by_scene.items()):
            rrows = list(rrows_map.values())
            mtime = datetime.datetime.fromtimestamp(os.path.getmtime(cpath)).strftime("%Y-%m-%d %H:%M")
            lines.append(f"### Scene: `{sc_name}` ({cdata.get('block_seconds')}s/block, baseline {fmt_res(cdata)}, measured {mtime})")
            lines.append("")
            lines.append("| Setting | Base → New FPS | 1% Low Base → New | Frame saved (ms ± 95% CI) | Game saved | Draw saved | GPU saved | 1% Low saved | Certainty |")
            lines.append("|---|---:|---:|---:|---:|---:|---:|---:|---|")
            order = ["Res100Tsr200", "Res77Tsr100", "Res77Tsr200", "Res75Tsr100", "Res75Tsr200", "Res67Tsr100", "Res67Tsr200"]
            for r in sorted(rrows, key=lambda x: order.index(x.get("key")) if x.get("key") in order else 99):
                cert = certainty_label(r.get("frame_ms_saved"), r.get("frame_ms_ci95"))
                lines.append(
                    f"| `{r.get('key')}` ({r.get('choice')}) | {r.get('avg_fps_usual',0):.1f} → {r.get('avg_fps_changed',0):.1f} | "
                    f"{r.get('low_1_fps_usual',0):.1f} → {r.get('low_1_fps_changed',0):.1f} | "
                    f"{fmt_saved(r.get('frame_ms_saved'), r.get('frame_ms_ci95'))} | {fmt_saved(r.get('game_ms_saved'))} | "
                    f"{fmt_saved(r.get('draw_ms_saved'))} | {fmt_saved(r.get('gpu_ms_saved'))} | {fmt_saved(r.get('low_1_ms_saved'))} | {cert} |"
                )
            lines.append("")

    # Section 3: Cost Map (ABBA) — take one thing away at a time + groups
    if costmap_by_scene:
        lines.append("## 3. Cost Map — What Still Costs Speed (ABBA)")
        lines.append("")
        lines.append("Positive `saved` means removing that subsystem/pass makes the frame faster. Measured A1 → B1 → B2 → A2 in one run with 95% confidence intervals.")
        lines.append("")
        for sc_name, (cpath, cdata, rows_map) in sorted(costmap_by_scene.items()):
            rows = sorted(
                rows_map.values(),
                key=lambda x: -max(abs(x.get("frame_ms_saved", 0)), abs(x.get("game_ms_saved", 0)), abs(x.get("draw_ms_saved", 0)), abs(x.get("gpu_ms_saved", 0))),
            )
            mtime = datetime.datetime.fromtimestamp(os.path.getmtime(cpath)).strftime("%Y-%m-%d %H:%M")
            lines.append(f"### Scene: `{sc_name}` ({len(rows)} switches, {cdata.get('block_seconds')}s/block, render {fmt_res(cdata)}, measured {mtime})")
            lines.append("")

            groups = [r for r in rows if r.get("category") == "Groups"]
            singles = [r for r in rows if r.get("category") != "Groups"]

            if groups:
                lines.append("#### Big Groups Together (non-additive reality check)")
                lines.append("")
                lines.append("| Group | Frame saved (ms ± 95% CI) | Game saved | Draw saved | GPU saved | Unnamed saved | Draw calls saved | Certainty |")
                lines.append("|---|---:|---:|---:|---:|---:|---:|---|")
                for r in sorted(groups, key=lambda x: -max(x.get("frame_ms_saved", 0), x.get("game_ms_saved", 0), x.get("draw_ms_saved", 0), x.get("gpu_ms_saved", 0))):
                    cert = certainty_label(r.get("frame_ms_saved"), r.get("frame_ms_ci95"))
                    lines.append(
                        f"| **{r.get('what')}** (`{r.get('key')}`) | {fmt_saved(r.get('frame_ms_saved'), r.get('frame_ms_ci95'))} | "
                        f"{fmt_saved(r.get('game_ms_saved'))} | {fmt_saved(r.get('draw_ms_saved'))} | "
                        f"{fmt_saved(r.get('gpu_ms_saved'))} | {fmt_saved(r.get('unnamed_ms_saved'))} | "
                        f"{r.get('draw_calls_saved', 0):+.0f} | {cert} |"
                    )
                lines.append("")

            lines.append("#### Individual Switches (sorted by biggest pipeline impact)")
            lines.append("")
            lines.append("| Category | Switch | Frame saved (ms ± 95% CI) | Game saved | Draw saved | GPU saved | Unnamed saved | Draw calls | Certainty |")
            lines.append("|---|---|---:|---:|---:|---:|---:|---:|---|")
            for r in singles:
                cert = certainty_label(r.get("frame_ms_saved"), r.get("frame_ms_ci95"))
                ch = f" [{r.get('choice')}]" if r.get("choice") and r.get("choice") not in ("Off", "On", "Left out") else ""
                lines.append(
                    f"| {r.get('category','')} | {r.get('what')} (`{r.get('key')}`{ch}) | "
                    f"{fmt_saved(r.get('frame_ms_saved'), r.get('frame_ms_ci95'))} | "
                    f"{fmt_saved(r.get('game_ms_saved'))} | {fmt_saved(r.get('draw_ms_saved'))} | "
                    f"{fmt_saved(r.get('gpu_ms_saved'))} | {fmt_saved(r.get('unnamed_ms_saved'))} | "
                    f"{r.get('draw_calls_saved', 0):+.0f} | {cert} |"
                )
            lines.append("")

    # Section 4: Visible Fullscreen vs Offscreen reality check & ClipVault certainty
    if fs_check:
        lines.append("## 4. Fullscreen (1920×1080, 144 Hz, sound) vs. Offscreen (`-RenderOffscreen -nosound`)")
        lines.append("")
        lines.append(fs_check.get("note", "Direct ABBA comparison on the same packaged build (`yardstick-big`)."))
        lines.append("")
        lines.append("| Scene | Mode | Avg FPS | 1% Low FPS | Avg ms | 1% Low ms | Worst ms | Game ms | Draw ms | GPU ms |")
        lines.append("|---|---|---:|---:|---:|---:|---:|---:|---:|---:|")
        for row in fs_check.get("rows", []):
            lines.append(
                f"| `{row['scene']}` | {row['mode']} | {row['avg_fps']:.1f} | {row['low_1_fps']:.1f} | "
                f"{row['avg_ms']:.2f} | {row['low_1_ms']:.2f} | {row['worst_ms']:.2f} | "
                f"{row['game_avg_ms']:.2f} | {row['draw_avg_ms']:.2f} | {row['gpu_avg_ms']:.2f} |"
            )
        lines.append("")

    if clipvault_cmp and clipvault_cmp.get("scenes"):
        lines.append(f"## 5. Background Clip Recorder Certainty (ABBA, {clipvault_cmp.get('pairs', 0)} alternating pairs at 100%)")
        lines.append("")
        lines.append("| Scene | Recorder ON (ms / fps) | Recorder OFF (ms / fps) | Cost (ms ± 95% CI) | % Cost | 1% Low diff | GPU diff | Verdict |")
        lines.append("|---|---:|---:|---:|---:|---:|---:|---|")
        for sc_name, info_c in sorted(clipvault_cmp["scenes"].items()):
            fr = info_c["frame"]
            l1 = info_c["low_1"]
            gp = info_c["gpu"]
            fps_on = 1000.0 / fr["a_mean"] if fr["a_mean"] > 0.01 else 0.0
            fps_off = 1000.0 / fr["b_mean"] if fr["b_mean"] > 0.01 else 0.0
            lines.append(
                f"| `{sc_name}` | {fr['a_mean']:.2f} ({fps_on:.1f}) | {fr['b_mean']:.2f} ({fps_off:.1f}) | "
                f"{fr['saved_ms']:+.2f} ± {fr['ci95_ms']:.2f} | {fr['saved_pct']:+.1f}% | "
                f"{l1['saved_ms']:+.2f} ms | {gp['saved_ms']:+.2f} ms | {info_c['verdict']} |"
            )
        lines.append("")

    # Section 6: Newest Scene Baselines
    if scene_latest:
        lines.append("## 6. Newest Scene Baselines")
        lines.append("")
        lines.append("| Scene | Map | Res | Surfers | Towers | Avg FPS | 1% Low FPS | Game ms | Draw ms | GPU ms | RHI ms | Worst ms | Draw calls | Tris | Unnamed Game ms | Tag |")
        lines.append("|---|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|")
        for sc_key in sorted(scene_latest):
            _, tag, d, s = scene_latest[sc_key]
            sp = d.get("screen_percentage") or d.get("resolution_quality") or 0
            res_s = f"{sp:.0f}%" if sp else "auto"
            parts = s.get("game_parts_ms") or {}
            unnamed = parts.get("unreal_and_unnamed", 0.0)
            tris_k = f"{s.get('tris_avg', 0)/1000:.0f}k" if s.get("tris_avg") else "-"
            dc = f"{s.get('draw_calls_avg', 0):.0f}" if s.get("draw_calls_avg") else "-"
            rhi = fmt_ms(s.get("rhi_avg_ms")) if "rhi_avg_ms" in s else "-"
            tow = f"{s.get('towers', 0)} ({s.get('merged_towers')}m)" if s.get("merged_towers") else str(s.get("towers", 0))
            lines.append(
                f"| `{s['name']}` | {s.get('map','')} | {res_s} | {s.get('alive',0)} | {tow} | "
                f"{s.get('avg_fps',0):.1f} | {s.get('low_1_fps',0):.1f} | "
                f"{s.get('game_avg_ms',0):.2f} | {s.get('draw_avg_ms',0):.2f} | {s.get('gpu_avg_ms',0):.2f} | "
                f"{rhi} | {s.get('worst_ms',0):.1f} | {dc} | {tris_k} | {unnamed:.2f} | `{tag}` |"
            )
        lines.append("")

    # Section 7: Unreal Insights & CSV Profiler X-Ray Breakdown
    if xray_files:
        lines.append("## 7. X-Ray Breakdown (Unreal Insights & CSV Profiler)")
        lines.append("")
        for xp, xd in xray_files:
            fs = xd.get("frame_summary") or {}
            lines.append(f"### Trace: `{os.path.basename(xd.get('trace', xp))}`")
            if fs:
                lines.append(f"Avg **{fs.get('avg_fps')} fps** ({fs.get('avg_ms')} ms), 1% low **{fs.get('low_1_fps')} fps** ({fs.get('low_1_ms')} ms), worst **{fs.get('worst_ms')} ms**.")
            lines.append("")
            for th in ("GameThread", "RenderThread", "GPU"):
                top = (xd.get("threads", {}).get(th, {}).get("top_exclusive") or [])[:8]
                if not top:
                    continue
                lines.append(f"**{th} top exclusive timers (ms/frame):** " + ", ".join(f"`{t['name']}` {t['excl_per_frame_ms']:.2f}" for t in top))
                lines.append("")
            for th in ("RenderThread", "GPU"):
                buckets = xd.get("threads", {}).get(th, {}).get("buckets") or []
                if buckets:
                    lines.append(f"**{th} by category (exclusive ms/frame):** " + ", ".join(f"{b['kind']} {b['excl_ms_per_frame']:.2f}" for b in buckets if b["excl_ms_per_frame"] >= 0.05))
                    lines.append("")
            dcp = xd.get("draw_calls_by_pass") or []
            if dcp:
                lines.append("**Draw calls by pass (avg/max):** " + ", ".join(
                    f"`{p.get('pass') or p.get('name', '?')}` {p.get('avg', p.get('excl_per_frame_ms', 0)):.0f} (max {p.get('max', p.get('max_ms', 0)):.0f})"
                    for p in dcp[:8]
                ))
                lines.append("")

    # Section 8: Researcher Script Results (Lab-Audited + Verified Scripts)
    if args.research and os.path.isdir(args.research):
        res_blocks = []
        patterns = [
            ("Lab-Audited Research CSVs", os.path.join(args.results, "research-audited.md") if args.results else ""),
            ("Big Cuts (whole-block removals)", os.path.join(args.research, "big-cuts.md")),
            ("Painted / Quality A/B Tests (verified)", os.path.join(args.research, "painted", "results", "*.txt")),
        ]
        for label, pat in patterns:
            if not pat:
                continue
            files = sorted(glob.glob(pat), key=os.path.getmtime)
            if not files:
                continue
            for fp in files:
                try:
                    raw = open(fp, encoding="utf-8-sig", errors="replace").read().strip()
                except Exception:
                    continue
                if not raw:
                    continue
                # Strip any accidental local Windows paths before publishing to public repo
                clean_lines = []
                for ln in raw.splitlines()[:180]:
                    if any(tok in ln for tok in ("C:/Users", "C:\\Users", "D:/Projects", "D:\\Projects", "D:/UnrealSetup", "D:\\UnrealSetup")):
                        continue
                    clean_lines.append(ln)
                if clean_lines:
                    res_blocks.append((f"{label}: `{os.path.basename(fp)}`", "\n".join(clean_lines)))
        if res_blocks:
            lines.append("## 8. Researcher Script Results (Opus & Big-Cuts)")
            lines.append("")
            for title, body in res_blocks:
                lines.append(f"### {title}")
                lines.append("")
                if body.lstrip().startswith(("#", "|", "-")):
                    lines.append(body)
                else:
                    lines.append("```text")
                    lines.append(body)
                    lines.append("```")
                lines.append("")

    return "\n".join(lines) + "\n"


def main():
    ap = argparse.ArgumentParser(description="Generate docs/speed-map.md from newest perf results")
    ap.add_argument("--results", default="D:/UnrealSetup/perf/results")
    ap.add_argument("--traces", default="D:/UnrealSetup/perf/traces")
    ap.add_argument("--research", default="D:/UnrealSetup/perf/research")
    ap.add_argument("--fullscreen-json", default=None)
    ap.add_argument("--out", default="docs/speed-map.md")
    args = ap.parse_args()

    repo_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
    md = generate_markdown(args, repo_dir)
    out_path = args.out if os.path.isabs(args.out) else os.path.join(repo_dir, args.out)
    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    with open(out_path, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(md)
    print(f"Wrote {out_path} ({len(md)} bytes)")


if __name__ == "__main__":
    main()
