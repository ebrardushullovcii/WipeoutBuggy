#!/usr/bin/env python3
"""
xray.py: Headless Unreal Insights trace analyzer ("X-ray as text").

Runs UnrealInsights.exe with -AutoQuit -NoUI -ExecOnAnalysisCompleteCmd to export
thread/timer statistics and the 10 slowest frames, then prints concise, agent-readable
tables (and optionally writes JSON for docs/speed-map.md).

Usage:
  python Game/Tools/xray.py path/to/trace.utrace [--start 5] [--end 25] [--top 20] [--json out.json]
"""
import argparse
import csv
import json
import os
import shutil
import subprocess
import sys
import tempfile
from collections import defaultdict

DEFAULT_INSIGHTS = r"D:\Epic Games\UE_5.9\Engine\Binaries\Win64\UnrealInsights.exe"


def find_insights(explicit=None):
    if explicit and os.path.isfile(explicit):
        return explicit
    ue_root = os.environ.get("UE_ROOT", r"D:\Epic Games\UE_5.9")
    cand = os.path.join(ue_root, "Engine", "Binaries", "Win64", "UnrealInsights.exe")
    if os.path.isfile(cand):
        return cand
    if os.path.isfile(DEFAULT_INSIGHTS):
        return DEFAULT_INSIGHTS
    raise FileNotFoundError("UnrealInsights.exe not found (set --insights or UE_ROOT)")


def norm_path(p):
    return os.path.abspath(p).replace("\\", "/")


def run_insights(insights_exe, trace_path, commands, log_path):
    rsp_path = log_path + ".rsp"
    with open(rsp_path, "w", encoding="utf-8", newline="\n") as fh:
        for cmd in commands:
            fh.write(cmd + "\n")
    args = [
        insights_exe,
        f"-OpenTraceFile={norm_path(trace_path)}",
        f"-ABSLOG={norm_path(log_path)}",
        "-AutoQuit",
        "-NoUI",
        f"-ExecOnAnalysisCompleteCmd=@={norm_path(rsp_path)}",
        "-log",
    ]
    res = subprocess.run(args, capture_output=True, text=True, timeout=300)
    return res.returncode


def read_delimited(path):
    if not os.path.isfile(path) or os.path.getsize(path) == 0:
        return []
    with open(path, "r", encoding="utf-8-sig", errors="replace") as fh:
        sample = fh.read(4096)
        fh.seek(0)
        delim = "\t" if sample.count("\t") > sample.count(",") else ","
        reader = csv.DictReader(fh, delimiter=delim)
        return list(reader)


def parse_float(row, *keys, default=0.0):
    for k in keys:
        if k in row and row[k] not in (None, ""):
            try:
                return float(row[k])
            except ValueError:
                pass
    return default


def parse_int(row, *keys, default=0):
    for k in keys:
        if k in row and row[k] not in (None, ""):
            try:
                return int(float(row[k]))
            except ValueError:
                pass
    return default


def parse_str(row, *keys, default=""):
    for k in keys:
        if k in row and row[k] not in (None, ""):
            return row[k].strip()
    return default


def parse_timer_stats(path, num_frames):
    rows = read_delimited(path)
    out = []
    div = max(num_frames, 1)
    for r in rows:
        name = parse_str(r, "TimerName", "Name", "Timer")
        if not name:
            continue
        count = parse_int(r, "Count", "InstanceCount", "Calls")
        incl_s = parse_float(r, "TotalInclTime", "Incl", "InclusiveTotal", "TotalInclusiveTime")
        excl_s = parse_float(r, "TotalExclTime", "Excl", "ExclusiveTotal", "TotalExclusiveTime")
        max_s = parse_float(r, "I.Max", "MaxInclTime", "Max", "MaxInclusiveTime", "E.Max")
        avg_s = parse_float(r, "I.Avg", "AvgInclTime", "Average", "AvgInclusiveTime", "E.Avg")
        # UE Insights exports seconds in ExportTimerStatistics
        out.append({
            "name": name,
            "count": count,
            "incl_total_ms": incl_s * 1000.0,
            "excl_total_ms": excl_s * 1000.0,
            "incl_per_frame_ms": (incl_s * 1000.0) / div,
            "excl_per_frame_ms": (excl_s * 1000.0) / div,
            "avg_call_ms": avg_s * 1000.0,
            "max_ms": max_s * 1000.0,
        })
    return out


RENDER_BUCKETS = [
    ("Visibility & Culling", ("visibility", "occlusion", "cull", "initviews")),
    ("Shadows (VSM/CSM)", ("shadow", "vsm", "virtualshadow", "csm", "projection", "clipmap", "shadowdepth")),
    ("BasePass & PrePass", ("basepass", "prepass", "depthpass", "nanite", "hzb")),
    ("ISM / Scene Proxy Updates", ("updateallprimitive", "sendrender", "sceneproxy", "instancedstatic", "instancestatic", "markrenderstate", "gpusecene", "gpuscene", "primitive", "recreate")),
    ("Water & Translucency", ("water", "singlelayerwater", "translucen", "separate", "fog", "volumetric", "atmosphere", "sky")),
    ("Lighting & Reflections", ("light", "reflection", "ssr", "lumen", "ssao", "ambientocclusion", "ao", "specular", "diffuse")),
    ("PostProcess, TSR & Velocities", ("postprocess", "temporalsuperresolution", "tsr", "taa", "fxaa", "bloom", "tonemap", "vrs", "velocit", "motionblur")),
    ("Slate & HUD", ("slate", "hud", "ui", "widget", "viewport", "backbuffer", "present", "swap")),
    ("Wait & Sync", ("wait", "stall", "flush", "fence", "sync", "idle", "sleep")),
]


def classify_render(name):
    low = name.lower()
    for bucket, needles in RENDER_BUCKETS:
        if any(n in low for n in needles):
            return bucket
    return "Other"


def bucket_summary(timers):
    # Sum exclusive time per bucket so categories do not double-count nested scopes.
    sums = defaultdict(float)
    top_in_bucket = defaultdict(list)
    for t in timers:
        b = classify_render(t["name"])
        sums[b] += t["excl_per_frame_ms"]
        top_in_bucket[b].append((t["excl_per_frame_ms"], t["name"]))
    out = []
    for b, ms in sorted(sums.items(), key=lambda kv: -kv[1]):
        top_in_bucket[b].sort(reverse=True)
        examples = [f"{n} ({v:.2f})" for v, n in top_in_bucket[b][:3] if v >= 0.02]
        out.append({"kind": b, "excl_ms_per_frame": round(ms, 3), "top": examples})
    return out


def analyze_trace(trace_path, insights_exe, start_time=None, end_time=None, top_n=18, slow_count=10):
    tmp = tempfile.mkdtemp(prefix="wb_xray_")
    try:
        threads_csv = norm_path(os.path.join(tmp, "threads.csv"))
        ticks_csv = norm_path(os.path.join(tmp, "game_ticks.csv"))
        ticks_fallback_csv = norm_path(os.path.join(tmp, "game_ticks_fb.csv"))

        # Pass 1a: discover threads and frame timings to auto-detect steady-state window if not specified
        cmds_1a = [
            f'TimingInsights.ExportThreads "{threads_csv}"',
            f'TimingInsights.ExportTimingEvents "{ticks_csv}" -columns="StartTime,EndTime,Duration" -threads="Game Frames"',
            f'TimingInsights.ExportTimingEvents "{ticks_fallback_csv}" -columns="StartTime,EndTime,Duration" -threads="GameThread" -timers="FEngineLoop::Tick"',
        ]
        run_insights(insights_exe, trace_path, cmds_1a, os.path.join(tmp, "pass1a.log"))

        threads = read_delimited(threads_csv)
        thread_names = [parse_str(r, "Name", "ThreadName") for r in threads if parse_str(r, "Name", "ThreadName")]

        tick_rows = read_delimited(ticks_csv)
        if not tick_rows:
            tick_rows = read_delimited(ticks_fallback_csv)
        frames = []
        for idx, r in enumerate(tick_rows):
            st = parse_float(r, "StartTime")
            en = parse_float(r, "EndTime")
            dur = parse_float(r, "Duration", default=max(en - st, 0.0))
            if dur > 0.0:
                frames.append((idx, st, en, dur * 1000.0))

        # Auto-select measurement window if start/end not explicitly given: skip startup/loading (>100ms early frames)
        if frames:
            t_min, t_max = frames[0][1], frames[-1][2]
            span = max(t_max - t_min, 0.1)
            win_start = start_time if start_time is not None else (t_min + min(span * 0.20, 8.0))
            win_end = end_time if end_time is not None else (t_max - min(span * 0.03, 0.5))
            if win_end <= win_start + 1.0:
                win_start, win_end = t_min, t_max
            win_frames = [f for f in frames if f[1] >= win_start and f[2] <= win_end]
            if not win_frames:
                win_frames = frames
        else:
            win_start, win_end = start_time or 0.0, end_time or 999999.0
            win_frames = []

        num_frames = len(win_frames)
        durs = sorted(f[3] for f in win_frames)
        frame_summary = {}
        if durs:
            avg_ms = sum(durs) / len(durs)
            p50_ms = durs[len(durs) // 2]
            p99_ms = durs[min(int(len(durs) * 0.99), len(durs) - 1)]
            frame_summary = {
                "frames": len(durs),
                "window_start_s": round(win_start, 2),
                "window_end_s": round(win_end, 2),
                "avg_ms": round(avg_ms, 2),
                "avg_fps": round(1000.0 / avg_ms, 1) if avg_ms > 0 else 0.0,
                "p50_ms": round(p50_ms, 2),
                "low_1_ms": round(p99_ms, 2),
                "low_1_fps": round(1000.0 / p99_ms, 1) if p99_ms > 0 else 0.0,
                "worst_ms": round(durs[-1], 2),
            }

        # Pick 10 slowest frames inside the measurement window
        slowest = sorted(win_frames, key=lambda x: -x[3])[:slow_count]

        # Pick exact GPU graphics track if present (UE 5.9 exposes GPU0-Graphics0 alongside GPU1/GPU2)
        gpu_pattern = "GPU0-Graphics0" if "GPU0-Graphics0" in thread_names else "GPU1" if "GPU1" in thread_names else "GPU*"
        render_pattern = next((t for t in thread_names if t.startswith("RenderThread")), "RenderThread*")

        # Pass 1b: export per-thread timer statistics in the steady-state window AND events for the 10 slowest frames
        stats_files = {
            "GameThread": (norm_path(os.path.join(tmp, "stats_game.csv")), "GameThread"),
            "RenderThread": (norm_path(os.path.join(tmp, "stats_render.csv")), render_pattern),
            "RHIThread": (norm_path(os.path.join(tmp, "stats_rhi.csv")), "RHIThread"),
            "GPU": (norm_path(os.path.join(tmp, "stats_gpu.csv")), gpu_pattern),
        }
        cmds_1b = []
        time_args = f"-startTime={win_start:.4f} -endTime={win_end:.4f}" if frames else ""
        for label, (out_csv, pattern) in stats_files.items():
            cmds_1b.append(f'TimingInsights.ExportTimerStatistics "{out_csv}" -threads="{pattern}" {time_args}')

        slow_event_files = []
        for rank, (fidx, st, en, dur_ms) in enumerate(slowest):
            ev_csv = norm_path(os.path.join(tmp, f"slow_{rank}.csv"))
            slow_event_files.append((rank, fidx, st, en, dur_ms, ev_csv))
            # Slightly pad window to catch the matching Render/GPU pass for this frame
            cmds_1b.append(
                f'TimingInsights.ExportTimingEvents "{ev_csv}" '
                f'-columns="ThreadName,TimerName,StartTime,EndTime,Duration,Depth" '
                f'-threads="GameThread,{render_pattern},RHIThread,{gpu_pattern}" '
                f'-startTime={st:.6f} -endTime={en + 0.005:.6f}'
            )

        run_insights(insights_exe, trace_path, cmds_1b, os.path.join(tmp, "pass1b.log"))

        per_thread = {}
        raw_by_label = {}
        for label, (out_csv, _) in stats_files.items():
            raw_by_label[label] = parse_timer_stats(out_csv, num_frames)

        # UE 5.9 ExportTimerStatistics always appends GPU track timers alongside CPU threads;
        # strip exact GPU-track duplicates from CPU thread tables so each thread stays 100% pure.
        gpu_sigs = {
            (t["name"], t["count"], round(t["excl_total_ms"], 2), round(t["incl_total_ms"], 2))
            for t in raw_by_label.get("GPU", [])
        }
        for label, timers in raw_by_label.items():
            if label != "GPU" and gpu_sigs:
                timers = [
                    t for t in timers
                    if (t["name"], t["count"], round(t["excl_total_ms"], 2), round(t["incl_total_ms"], 2)) not in gpu_sigs
                ]
            by_excl = sorted(timers, key=lambda x: -x["excl_per_frame_ms"])[:top_n]
            by_incl = sorted(timers, key=lambda x: -x["incl_per_frame_ms"])[:top_n]
            per_thread[label] = {
                "all_count": len(timers),
                "top_exclusive": by_excl,
                "top_inclusive": by_incl,
                "buckets": bucket_summary(timers) if label in ("RenderThread", "GPU") else [],
            }

        slow_details = []
        for rank, fidx, st, en, dur_ms, ev_csv in slow_event_files:
            ev_rows = read_delimited(ev_csv)
            by_thread_timers = defaultdict(lambda: defaultdict(float))
            for r in ev_rows:
                th = parse_str(r, "ThreadName")
                tm = parse_str(r, "TimerName")
                d_ms = parse_float(r, "Duration") * 1000.0
                depth = parse_int(r, "Depth", default=0)
                if not tm or d_ms < 0.05:
                    continue
                # Skip the outer root wrapper so we see what actually ran inside the frame
                if tm in ("FEngineLoop::Tick", "Frame", "RenderThread", "GPU"):
                    continue
                key = "GameThread" if th == "GameThread" else "RenderThread" if th.startswith("RenderThread") else "RHIThread" if th.startswith("RHIThread") else "GPU" if th.startswith("GPU") else th
                if depth <= 6 or key == "GPU":
                    by_thread_timers[key][tm] += d_ms
            top_by_th = {}
            for k in ("GameThread", "RenderThread", "RHIThread", "GPU"):
                items = sorted(by_thread_timers[k].items(), key=lambda kv: -kv[1])[:5]
                top_by_th[k] = [{"timer": n, "ms": round(v, 2)} for n, v in items]
            slow_details.append({
                "rank": rank + 1,
                "frame_index": fidx,
                "time_s": round(st, 3),
                "frame_ms": round(dur_ms, 2),
                "top_timers": top_by_th,
            })

        return {
            "trace": os.path.abspath(trace_path),
            "threads_found": thread_names,
            "frame_summary": frame_summary,
            "threads": per_thread,
            "slowest_frames": slow_details,
        }
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def analyze_csv(csv_path, top_n=18, slow_count=10):
    """Analyzes a UE CSV Profiler capture (-SpeedCsv) into the same agent-readable format."""
    with open(csv_path, "r", encoding="utf-8-sig", errors="replace") as fh:
        reader = csv.reader(fh)
        header = next(reader, [])
        rows = list(reader)
    if not header or not rows:
        return {"trace": os.path.abspath(csv_path), "frame_summary": {}, "threads": {}, "slowest_frames": []}

    # Strip trailing metadata/empty rows (UE CSV appends metadata rows at the end)
    data_rows = []
    ft_idx = header.index("FrameTime") if "FrameTime" in header else -1
    for r in rows:
        if len(r) < len(header) // 2:
            continue
        if ft_idx >= 0:
            try:
                v = float(r[ft_idx])
                if v > 0:
                    data_rows.append(r)
            except (ValueError, IndexError):
                continue
        else:
            data_rows.append(r)

    n = len(data_rows)
    if n == 0:
        return {"trace": os.path.abspath(csv_path), "frame_summary": {}, "threads": {}, "slowest_frames": []}

    col_vals = {}
    for ci, name in enumerate(header):
        if not name or name == "EVENTS":
            continue
        vals = []
        ok = True
        for r in data_rows:
            if ci >= len(r) or r[ci] == "":
                vals.append(0.0)
            else:
                try:
                    vals.append(float(r[ci]))
                except ValueError:
                    ok = False
                    break
        if ok:
            col_vals[name] = vals

    def metric_list(prefix_match, strip_prefix=None):
        out = []
        for col, vals in col_vals.items():
            if not prefix_match(col):
                continue
            avg = sum(vals) / n
            mx = max(vals)
            if avg < 0.005 and mx < 0.05:
                continue
            label = col[len(strip_prefix):] if (strip_prefix and col.startswith(strip_prefix)) else col
            out.append({
                "name": label,
                "count": n,
                "incl_total_ms": avg * n,
                "excl_total_ms": avg * n,
                "incl_per_frame_ms": round(avg, 3),
                "excl_per_frame_ms": round(avg, 3),
                "avg_call_ms": round(avg, 3),
                "max_ms": round(mx, 2),
            })
        out.sort(key=lambda x: -x["excl_per_frame_ms"])
        return out

    ft = col_vals.get("FrameTime", [])
    frame_summary = {}
    if ft:
        sft = sorted(ft)
        avg_ms = sum(sft) / len(sft)
        p99_ms = sft[min(int(len(sft) * 0.99), len(sft) - 1)]
        frame_summary = {
            "frames": len(sft),
            "window_start_s": 0.0,
            "window_end_s": round(sum(sft) / 1000.0, 2),
            "avg_ms": round(avg_ms, 2),
            "avg_fps": round(1000.0 / avg_ms, 1) if avg_ms > 0 else 0.0,
            "p50_ms": round(sft[len(sft) // 2], 2),
            "low_1_ms": round(p99_ms, 2),
            "low_1_fps": round(1000.0 / p99_ms, 1) if p99_ms > 0 else 0.0,
            "worst_ms": round(sft[-1], 2),
        }

    gt_timers = metric_list(lambda c: c.startswith("Exclusive/GameThread/"), "Exclusive/GameThread/")
    rt_timers = metric_list(lambda c: c.startswith("Exclusive/RenderThread/"), "Exclusive/RenderThread/")
    rhi_timers = metric_list(lambda c: c.startswith("Exclusive/RHIThread/"), "Exclusive/RHIThread/")
    gpu_timers = metric_list(lambda c: c.startswith("GPU/") and c != "GPU/Total", "GPU/")
    dc_timers = metric_list(lambda c: c.startswith("DrawCall/"), "DrawCall/")
    worker_timers = metric_list(lambda c: c.startswith("Exclusive/AllWorkers/"), "Exclusive/AllWorkers/")
    rhi_counters = metric_list(lambda c: c.startswith("RHI/") or c in ("ShadowCacheUsageMB", "LightCount/UpdatedShadowMaps"), None)

    # Slowest 10 frames from CSV
    slow_details = []
    if ft:
        ranked = sorted(range(n), key=lambda i: -ft[i])[:slow_count]
        for rank, idx in enumerate(ranked):
            def top_cols(prefix, strip_p):
                pairs = []
                for col, vals in col_vals.items():
                    if col.startswith(prefix) and col != "GPU/Total":
                        v = vals[idx]
                        if v >= 0.08:
                            pairs.append((v, col[len(strip_p):]))
                pairs.sort(reverse=True)
                return [{"timer": nm, "ms": round(val, 2)} for val, nm in pairs[:5]]
            slow_details.append({
                "rank": rank + 1,
                "frame_index": idx,
                "time_s": round(sum(ft[:idx]) / 1000.0, 2),
                "frame_ms": round(ft[idx], 2),
                "top_timers": {
                    "GameThread": top_cols("Exclusive/GameThread/", "Exclusive/GameThread/"),
                    "RenderThread": top_cols("Exclusive/RenderThread/", "Exclusive/RenderThread/"),
                    "RHIThread": top_cols("Exclusive/RHIThread/", "Exclusive/RHIThread/"),
                    "GPU": top_cols("GPU/", "GPU/"),
                },
            })

    return {
        "trace": os.path.abspath(csv_path),
        "kind": "csv",
        "frame_summary": frame_summary,
        "threads": {
            "GameThread": {"all_count": len(gt_timers), "top_exclusive": gt_timers[:top_n], "top_inclusive": [], "buckets": []},
            "RenderThread": {"all_count": len(rt_timers), "top_exclusive": rt_timers[:top_n], "top_inclusive": [], "buckets": bucket_summary(rt_timers)},
            "RHIThread": {"all_count": len(rhi_timers), "top_exclusive": rhi_timers[:top_n], "top_inclusive": [], "buckets": []},
            "GPU": {"all_count": len(gpu_timers), "top_exclusive": gpu_timers[:top_n], "top_inclusive": [], "buckets": bucket_summary(gpu_timers)},
            "AllWorkers": {"all_count": len(worker_timers), "top_exclusive": worker_timers[:top_n], "top_inclusive": [], "buckets": []},
        },
        "draw_calls_by_pass": dc_timers[:top_n],
        "rhi_counters": rhi_counters[:top_n],
        "slowest_frames": slow_details,
    }


def format_report(data, top_n=15):
    lines = []
    fs = data.get("frame_summary") or {}
    lines.append(f"# X-Ray Trace Report: {os.path.basename(data['trace'])}")
    if fs:
        lines.append(
            f"Window: {fs['window_start_s']}s..{fs['window_end_s']}s ({fs['frames']} frames) | "
            f"Avg {fs['avg_fps']} fps ({fs['avg_ms']} ms) | p50 {fs['p50_ms']} ms | "
            f"1% low {fs['low_1_fps']} fps ({fs['low_1_ms']} ms) | Worst {fs['worst_ms']} ms"
        )
    lines.append("")

    for thread_name in ("GameThread", "RenderThread", "RHIThread", "GPU", "AllWorkers"):
        tinfo = data["threads"].get(thread_name, {})
        excl = tinfo.get("top_exclusive", [])[:top_n]
        incl = tinfo.get("top_inclusive", [])[:top_n]
        if not excl and not incl:
            continue
        lines.append(f"## {thread_name} — Top Exclusive Timers (ms/frame)")
        lines.append(f"{'Timer':<48} {'Excl/f':>8} {'Incl/f':>8} {'Max ms':>8} {'Calls':>8}")
        for t in excl:
            lines.append(
                f"{t['name'][:48]:<48} {t['excl_per_frame_ms']:8.2f} {t['incl_per_frame_ms']:8.2f} "
                f"{t['max_ms']:8.2f} {t['count']:8d}"
            )
        lines.append("")
        if incl:
            lines.append(f"## {thread_name} — Top Inclusive Timers (ms/frame)")
            lines.append(f"{'Timer':<48} {'Incl/f':>8} {'Excl/f':>8} {'Max ms':>8} {'Calls':>8}")
            for t in incl[:min(12, top_n)]:
                lines.append(
                    f"{t['name'][:48]:<48} {t['incl_per_frame_ms']:8.2f} {t['excl_per_frame_ms']:8.2f} "
                    f"{t['max_ms']:8.2f} {t['count']:8d}"
                )
            lines.append("")

        buckets = tinfo.get("buckets") or []
        if buckets:
            lines.append(f"## {thread_name} — Grouped by Kind (exclusive ms/frame)")
            lines.append(f"{'Kind':<28} {'Excl/f':>8}  Top contributors")
            for b in buckets:
                if b["excl_ms_per_frame"] < 0.02:
                    continue
                lines.append(f"{b['kind']:<28} {b['excl_ms_per_frame']:8.2f}  {', '.join(b['top'])}")
            lines.append("")

    dc_pass = data.get("draw_calls_by_pass") or []
    if dc_pass:
        lines.append("## Draw Calls by Pass (avg / max per frame)")
        lines.append(f"{'Pass':<40} {'Avg DC':>8} {'Max DC':>8}")
        for d in dc_pass:
            lines.append(f"{d['name'][:40]:<40} {d['excl_per_frame_ms']:8.1f} {d['max_ms']:8.0f}")
        lines.append("")

    rcnt = data.get("rhi_counters") or []
    if rcnt:
        lines.append("## RHI & Memory Counters (avg / max per frame)")
        lines.append(f"{'Counter':<40} {'Avg':>12} {'Max':>12}")
        for d in rcnt:
            lines.append(f"{d['name'][:40]:<40} {d['excl_per_frame_ms']:12.1f} {d['max_ms']:12.1f}")
        lines.append("")

    slow = data.get("slowest_frames") or []
    if slow:
        lines.append(f"## {len(slow)} Slowest Frames — Inside Each Hitch")
        for s in slow:
            lines.append(f"### #{s['rank']} Frame {s['frame_index']} @ {s['time_s']}s — {s['frame_ms']} ms")
            for k in ("GameThread", "RenderThread", "RHIThread", "GPU"):
                items = s["top_timers"].get(k) or []
                if items:
                    summary = ", ".join(f"{x['timer']} {x['ms']:.2f}ms" for x in items[:4])
                    lines.append(f"  {k:<12}: {summary}")
        lines.append("")
    return "\n".join(lines)


def main():
    ap = argparse.ArgumentParser(description="Headless Unreal Insights trace X-ray")
    ap.add_argument("trace", help="Path to .utrace file")
    ap.add_argument("--insights", default=None, help="Path to UnrealInsights.exe")
    ap.add_argument("--start", type=float, default=None, help="Start time (seconds)")
    ap.add_argument("--end", type=float, default=None, help="End time (seconds)")
    ap.add_argument("--top", type=int, default=18, help="Rows per table")
    ap.add_argument("--slow", type=int, default=10, help="Slowest frames to inspect")
    ap.add_argument("--json", default=None, help="Optional JSON output path")
    ap.add_argument("--out", default=None, help="Optional text report output path")
    args = ap.parse_args()

    if args.trace.lower().endswith(".csv"):
        data = analyze_csv(args.trace, args.top, args.slow)
    else:
        insights_exe = find_insights(args.insights)
        data = analyze_trace(args.trace, insights_exe, args.start, args.end, args.top, args.slow)
    report = format_report(data, args.top)
    print(report)
    if args.json:
        with open(args.json, "w", encoding="utf-8") as fh:
            json.dump(data, fh, indent=2)
    if args.out:
        with open(args.out, "w", encoding="utf-8") as fh:
            fh.write(report)


if __name__ == "__main__":
    main()
