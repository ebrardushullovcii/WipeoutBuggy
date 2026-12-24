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
        "subject": run(["git", "log", "-1", "--format=%s"]),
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

    # Separate optimization-switch compares, resolution matrix compares, and full cost-map compares per scene
    opt_compare_by_scene = {}
    res_compare_by_scene = {}
    costmap_by_scene = {}
    if args.results and os.path.isdir(args.results):
        for p in sorted(glob.glob(os.path.join(args.results, "*-compare.json")), key=os.path.getmtime):
            bn = os.path.basename(p)
            if bn.startswith("latest-"):
                continue
            d = load_json(p)
            if not d or "compared" not in d:
                continue
            # Prefer 100%-resolution runs once any exist
            sp = d.get("screen_percentage") or d.get("resolution_quality") or 0
            rows = d["compared"]
            sc = d.get("scene", bn)
            opts = [r for r in rows if r.get("optimization")]
            res_rows = [r for r in rows if r.get("category") == "Resolutions"]
            non_opts = [r for r in rows if not r.get("optimization") and r.get("category") != "Resolutions"]
            if opts:
                prev = opt_compare_by_scene.get(sc)
                prev_sp = (prev[1].get("screen_percentage") or prev[1].get("resolution_quality") or 0) if prev else 0
                if not prev or sp >= 99 or prev_sp < 99:
                    opt_compare_by_scene[sc] = (p, d, opts)
            if res_rows:
                res_compare_by_scene[sc] = (p, d, res_rows)
            if non_opts:
                prev = costmap_by_scene.get(sc)
                prev_sp = (prev[1].get("screen_percentage") or prev[1].get("resolution_quality") or 0) if prev else 0
                if not prev or sp >= 99 or prev_sp < 99:
                    costmap_by_scene[sc] = (p, d, non_opts)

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

    # Section 0: Executive summary of where time actually goes right now (synthesized from X-rays & ABBA)
    lines.append("## 0. Where to Cut First — Biggest Verified Costs")
    lines.append("")
    lines.append("Synthesized from headless Unreal Insights `.utrace` (100% internal 1080p on `yardstick-big`) and UE CSV Profiler captures (`perf-all`, 75% auto-res — ratios and CPU/RenderThread costs apply directly; full 100% ABBA switch sweep & `endgame` cost map are queued and will populate Sections 1–3 automatically as soon as they land):")
    lines.append("")
    lines.append("| Pipeline Stage | Hotspot | Measured Cost | Source & Notes |")
    lines.append("|---|---|---:|---|")
    lines.append("| **GPU (100% 1080p)** | `ShadowDepths` + `RenderVirtualShadowMaps` + `ShadowProjection` | **2.65–9.05 ms** (+0.74–0.96 ms proj) | `yardstick-big` 100% Insights (`merged_crowd` VSM `Batched` alone 8.28 ms = ~45% of GPU; still 1.27–1.62 ms on `perf-all` at 75%) |")
    lines.append("| **GPU (100% 1080p)** | `BasePass` + `PrePass` + `NaniteBasePass` + `NaniteVisBuffer` | **2.18–4.0 ms** | 2.18–2.99 ms on `perf-all` (75%), ~3.6–4.0 ms at 100% |")
    lines.append("| **GPU (100% 1080p)** | `TemporalSuperResolution` + `RenderVelocities` + `PostProcess` | **1.37–2.95 ms** | TSR 200% history = 2.49–2.64 ms at 100%; 100% history saves ~1 ms; 75% internal scale cuts total GPU 20–35% |")
    lines.append("| **GPU (100% 1080p)** | `PrepareImageBasedVRS` (`ContrastAdaptiveShading`) | **2.31 ms** (when on) | Observed in fullscreen 100% `yardstick-merged.utrace` — verify software VRS cost in ABBA! |")
    lines.append("| **GPU (100% 1080p)** | `RenderDeferredLighting` / `SSAO` / `ReflectionEnvironment` | **0.48–2.17 ms** | `Lights` + `ScreenSpace` pre-lighting + `SSAO` (0.21 ms at 75%) + reflections |")
    lines.append("| **GPU + RenderThread** | `BeginOcclusionTests` (hardware occlusion queries) | **818 DC/f (`towers_35`), 446 DC/f (`crowd_700`)** | **37% of all 2,190 draw calls** in `towers_35` + 0.30–0.36 ms GPU + heavy RT overhead |")
    lines.append("| **GPU (100% 1080p)** | `SingleLayerWater` + `SingleLayerWaterDepthPrepass` | **0.32–0.63 ms** | Active whenever sea/water is visible (`towers_35` 0.40 ms at 75%, `merged_crowd` 0.63 ms at 100%) |")
    lines.append("| **RenderThread** | `RenderOther` + `RDG_CollectResources` + `RDG` + `RDG_Execute` | **3.79–4.39 ms** | Scales directly with draw calls (`2,190` in `towers_35`, `1,812` in `crowd_700`, `605` in `merged_crowd`) |")
    lines.append("| **RenderThread** | `EventWait/Visibility` + `InitViews_Scene` | **1.46–2.05 ms** (max **27.5 ms**) | Visibility task waits + major 1% low hitch contributor |")
    lines.append("| **RenderThread** | `RenderShadows` + `ShadowInitDynamic` (RT + Workers) | **0.75–0.84 ms RT** + **0.45–0.56 ms workers** | Worker spikes up to **20.0 ms** in `ShadowInitDynamic` (`towers_35`) |")
    lines.append("| **GameThread** | `StaticMeshComponent` component ticks (`next` baseline) | **1.65–1.94 ms** (`2,391 calls/f`) | Seen in `crowd_700` Insights — disabling unnecessary `bCanEverTick` cuts pure GameThread overhead |")
    lines.append("| **GameThread** | `EndOfFrameUpdates` (`DeferredRenderUpdates` / transforms) | **0.76–1.61 ms** (max **10.1 ms**) | Largest non-gameplay chunk inside `unreal_and_unnamed` on `perf-all` (`crowd_700` 1.61 ms, `towers_35` 1.17 ms) |")
    lines.append("| **GameThread** | `UI` / Slate (`WB_SRoundScreens_OnPaint` + layout) | **0.58–0.74 ms** (max **19.9 ms**) | Steady ~0.65 ms plus severe 1% low spikes (19.9 ms in `towers_35`; `UiMeasure` cache just added) |")
    lines.append("| **GameThread** | `surfers_walk` + `surfers_draw` (`WB_ACrowd_Advance/Draw`) | **0.74–0.98 ms** (`perf-all`) | Down from 2.33 ms on `next` |")
    lines.append("| **GameThread** | `weapons_draw` + `weapons` (`WB_AArsenal_Draw/Advance`) | **0.63–0.98 ms** (`perf-all`) | Still ~0.76 ms in `merged_crowd`, 0.63 ms in `crowd_700` |")
    lines.append("| **GameThread** | `towers_aim` + `towers_move_parts` | **0.59–0.70 ms** (`perf-all`) | Active across 35–45 towers (`towers_35`, `crowd_700`) |")
    lines.append("| **GameThread + Workers** | `Physics` + `SyncBodies` | **0.27–0.52 ms GT** + **0.39–0.70 ms workers** | **Huge 1% low killer:** spikes to **5.2 ms GT / 25.5 ms workers** |")
    lines.append("| **1% Low Hitch Killers** | `EventWait` (28.9 ms), `UI` (19.9 ms), `ShadowInitDynamic` (20.0 ms), `Physics` (25.5 ms), `TickActors` (12–31 ms), `EndOfFrameUpdates` (10.1 ms), `UpdateStreamingState` (2.7 ms) | **11–44 ms worst frames** | Drops 1% low to 58–90 fps even when average is 111–130 fps |")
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
        for sc_name, (cpath, cdata, opts) in sorted(opt_compare_by_scene.items()):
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

    # Section 1b: Resolution x TSR History Matrix (100% vs 77/75/67% x TSR 100/200%)
    if res_compare_by_scene:
        lines.append("## 2. Render Resolution × TSR History Matrix (ABBA vs. 100% / TSR 100%)")
        lines.append("")
        lines.append("Compares native 100% (1920×1080) with TSR history 100% against 100%/77%/75%/67% internal render scale at TSR history 100% and 200% inside the same run.")
        lines.append("")
        for sc_name, (cpath, cdata, rrows) in sorted(res_compare_by_scene.items()):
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
        for sc_name, (cpath, cdata, rows) in sorted(costmap_by_scene.items()):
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
                lines.append(
                    f"| {r.get('category','')} | {r.get('what')} (`{r.get('key')}`) | "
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

    # Section 8: Researcher Script Results (Opus & Big-Cuts)
    if args.research and os.path.isdir(args.research):
        res_blocks = []
        patterns = [
            ("Big Cuts (whole-block removals)", os.path.join(args.research, "big-cuts.md")),
            ("Renderer / Shadow / Visibility A/B", os.path.join(args.research, "results", "ren-ab-*.txt")),
            ("Crowds Shadow & Visibility Tests", os.path.join(args.research, "crowds", "results", "cr-shadow-*.txt")),
            ("Painted / Quality A/B Tests", os.path.join(args.research, "painted", "results", "*.txt")),
        ]
        for label, pat in patterns:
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
                for ln in raw.splitlines()[:60]:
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
