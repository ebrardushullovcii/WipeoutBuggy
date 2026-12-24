#!/usr/bin/env python3
"""
speed_map.py: Generates docs/speed-map.md from the newest benchmark, cost-map, X-ray, and A/B compare results.

Usage:
  python Game/Tools/speed_map.py --results D:/UnrealSetup/perf/results --traces D:/UnrealSetup/perf/traces --out docs/speed-map.md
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


def latest_matching(folder, pattern):
    files = glob.glob(os.path.join(folder, pattern))
    if not files:
        return None
    files.sort(key=lambda p: os.path.getmtime(p), reverse=True)
    return files[0]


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

    # Collect newest cost-map compare JSONs (one per scene)
    compare_by_scene = {}
    if args.results and os.path.isdir(args.results):
        for p in sorted(glob.glob(os.path.join(args.results, "*-compare.json")), key=os.path.getmtime):
            d = load_json(p)
            if d and "compared" in d:
                compare_by_scene[d.get("scene", os.path.basename(p))] = (p, d)

    # Collect newest scene baseline results (preferring files matching --tag-prefix if given)
    scene_latest = {}
    if args.results and os.path.isdir(args.results):
        for p in sorted(glob.glob(os.path.join(args.results, "*.json")), key=os.path.getmtime):
            bn = os.path.basename(p)
            if bn.endswith("-compare.json") or bn.endswith("-summary.json") or bn.endswith("-noise.json"):
                continue
            d = load_json(p)
            if not d or "scenes" not in d:
                continue
            tag = d.get("tag", bn)
            for s in d["scenes"]:
                if s.get("skipped"):
                    continue
                scene_latest[s["name"]] = (p, tag, d, s)

    # Collect fullscreen vs offscreen check if present
    fs_check = load_json(args.fullscreen_json) if args.fullscreen_json else load_json(os.path.join(args.results, "fullscreen-vs-offscreen.json"))

    # Collect newest X-ray JSONs
    xray_files = []
    if args.traces and os.path.isdir(args.traces):
        for p in sorted(glob.glob(os.path.join(args.traces, "*.xray.json")), key=os.path.getmtime, reverse=True)[:3]:
            d = load_json(p)
            if d:
                xray_files.append((p, d))

    lines = []
    lines.append("# Wipeout Buggy — Live Speed Map")
    lines.append("")
    lines.append(f"*Generated automatically by `Game/Tools/speed_map.py` on **{now}** from commit `{info['commit']}` (`{info['branch']}`: {info['subject']}).*")
    lines.append("")
    lines.append("Re-generate anytime:")
    lines.append("```sh")
    lines.append("python Game/Tools/speed_map.py --results D:/UnrealSetup/perf/results --traces D:/UnrealSetup/perf/traces --out docs/speed-map.md")
    lines.append("```")
    lines.append("")

    # Section 1: Visible Fullscreen vs Offscreen reality check
    if fs_check:
        lines.append("## 1. Fullscreen (1920×1080, 144 Hz, sound) vs Offscreen (`-RenderOffscreen -nosound`)")
        lines.append("")
        lines.append(fs_check.get("note", "Direct comparison on the same packaged build (`yardstick-big`)."))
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

    # Section 2: Cost Map (ABBA) — take one thing away at a time + groups
    if compare_by_scene:
        lines.append("## 2. Cost Map — Take One Thing Away at a Time (ABBA)")
        lines.append("")
        lines.append("Positive `saved` means turning that feature **off** made the frame faster. Every switch is measured A1 → B1 → B2 → A2 in the same run so drift cancels out, with 95% confidence intervals (`± CI`).")
        lines.append("")
        for sc_name, (cpath, cdata) in sorted(compare_by_scene.items()):
            rows = cdata.get("compared", [])
            mtime = datetime.datetime.fromtimestamp(os.path.getmtime(cpath)).strftime("%Y-%m-%d %H:%M")
            lines.append(f"### Scene: `{sc_name}` ({len(rows)} switches, {cdata.get('block_seconds')}s/block, measured {mtime})")
            lines.append("")

            # Split Big Groups vs Individual Switches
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
                best_saved = max(abs(r.get("frame_ms_saved", 0)), abs(r.get("game_ms_saved", 0)), abs(r.get("draw_ms_saved", 0)), abs(r.get("gpu_ms_saved", 0)))
                cert = certainty_label(r.get("frame_ms_saved"), r.get("frame_ms_ci95"))
                lines.append(
                    f"| {r.get('category','')} | {r.get('what')} (`{r.get('key')}`) | "
                    f"{fmt_saved(r.get('frame_ms_saved'), r.get('frame_ms_ci95'))} | "
                    f"{fmt_saved(r.get('game_ms_saved'))} | {fmt_saved(r.get('draw_ms_saved'))} | "
                    f"{fmt_saved(r.get('gpu_ms_saved'))} | {fmt_saved(r.get('unnamed_ms_saved'))} | "
                    f"{r.get('draw_calls_saved', 0):+.0f} | {cert} |"
                )
            lines.append("")

    # Section 3: Newest Scene Baselines
    if scene_latest:
        lines.append("## 3. Newest Scene Baselines")
        lines.append("")
        lines.append("| Scene | Map | Surfers | Towers | Avg FPS | 1% Low FPS | Game ms | Draw ms | GPU ms | RHI ms | Worst ms | Draw calls | Tris | Unnamed Game ms | Tag |")
        lines.append("|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|")
        for sc_name in sorted(scene_latest):
            _, tag, _, s = scene_latest[sc_name]
            parts = s.get("game_parts_ms") or {}
            unnamed = parts.get("unreal_and_unnamed", 0.0)
            tris_k = f"{s.get('tris_avg', 0)/1000:.0f}k" if s.get("tris_avg") else "-"
            dc = f"{s.get('draw_calls_avg', 0):.0f}" if s.get("draw_calls_avg") else "-"
            rhi = fmt_ms(s.get("rhi_avg_ms")) if "rhi_avg_ms" in s else "-"
            tow = f"{s.get('towers', 0)} ({s.get('merged_towers')}m)" if s.get("merged_towers") else str(s.get("towers", 0))
            lines.append(
                f"| `{sc_name}` | {s.get('map','')} | {s.get('alive',0)} | {tow} | "
                f"{s.get('avg_fps',0):.1f} | {s.get('low_1_fps',0):.1f} | "
                f"{s.get('game_avg_ms',0):.2f} | {s.get('draw_avg_ms',0):.2f} | {s.get('gpu_avg_ms',0):.2f} | "
                f"{rhi} | {s.get('worst_ms',0):.1f} | {dc} | {tris_k} | {unnamed:.2f} | `{tag}` |"
            )
        lines.append("")

    # Section 4: Unreal Insights X-Ray summaries
    if xray_files:
        lines.append("## 4. Unreal Insights X-Ray Breakdown")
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

    return "\n".join(lines) + "\n"


def main():
    ap = argparse.ArgumentParser(description="Generate docs/speed-map.md from newest perf results")
    ap.add_argument("--results", default="D:/UnrealSetup/perf/results")
    ap.add_argument("--traces", default="D:/UnrealSetup/perf/traces")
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
