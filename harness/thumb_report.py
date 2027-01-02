#!/usr/bin/env python3
"""Generate markdown tables from harness/counts/thumb-player/*.jsonl for docs/findings/thumb-vs-keyboard.md.

Usage:
  python3 harness/thumb_report.py --dir harness/counts/thumb-player --seeds-per-map 25
"""
import argparse
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import thumb_bench as TB


def fmt_pct(pct: float, ci: list[float]) -> str:
    return f"{pct:.1f}% ({ci[0]:.0f}–{ci[1]:.0f}%)"


def fmt_diff(d: float, ci: float) -> str:
    return f"{d:+.1f} ± {ci:.1f} pp"


def fmt_rate(m: dict) -> str:
    return f"{m['base']:.2f} → {m['test']:.2f} ({m['diff']:+.2f} ± {m['ci95']:.2f})"


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--dir", default="harness/counts/thumb-player")
    p.add_argument("--seeds-per-map", type=int, default=25)
    p.add_argument("--seed-start", type=int, default=1001)
    p.add_argument("--arm", default="thumb")
    o = p.parse_args()

    out_dir = Path(o.dir)
    seeds = list(range(o.seed_start, o.seed_start + o.seeds_per_map))

    # 1. Pooled summary across Easy, Medium, Hard
    print("## Overall Summary (Keyboard `average` vs Normal Thumb, Paired Same Seeds)\n")
    print("| Difficulty | Paired Seeds | Keyboard Win% (95% CI) | Thumb Win% (95% CI) | Paired Diff (95% CI) | Discordant (KB-only / Th-only) | McNemar p |")
    print("|---|---:|---:|---:|---:|---:|---:|")
    by_diff = {}
    for diff in TB.DIFFICULTIES:
        pb, pt, per_map = [], [], {}
        for m in TB.MAPS:
            kb = TB.load_cell(TB.cell_file(out_dir, diff, m, "keyboard"))
            th = TB.load_cell(TB.cell_file(out_dir, diff, m, o.arm))
            common = [s for s in seeds if s in kb and s in th]
            if not common:
                continue
            bs, ts = [kb[s] for s in common], [th[s] for s in common]
            per_map[m] = TB.paired_summary(bs, ts)
            pb.extend(bs)
            pt.extend(ts)
        if not pb:
            continue
        ov = TB.paired_summary(pb, pt)
        by_diff[diff] = (ov, per_map)
        print(
            f"| **{diff}** | {ov['n']} | {ov['base_wins']}/{ov['n']} = {fmt_pct(ov['base_pct'], ov['base_ci'])} "
            f"| {ov['test_wins']}/{ov['n']} = {fmt_pct(ov['test_pct'], ov['test_ci'])} "
            f"| **{fmt_diff(ov['diff_pp'], ov['diff_ci95_pp'])}** "
            f"| {ov['base_only']} / {ov['test_only']} | {ov['mcnemar_p']:.4g} |"
        )

    # 2. Map x Difficulty matrix
    print("\n## Map × Difficulty Matrix (Keyboard → Normal Thumb, Paired Diff in pp)\n")
    hdr = "| Map | " + " | ".join(f"{d} (KB → Th, Δ)" for d in by_diff) + " |"
    sep = "|---|" + "|".join("---:" for _ in by_diff) + "|"
    print(hdr)
    print(sep)
    for m in TB.MAPS:
        cells = []
        for d in by_diff:
            s = by_diff[d][1].get(m)
            if s:
                cells.append(f"{s['base_pct']:.0f}% → {s['test_pct']:.0f}% ({s['diff_pp']:+.0f}±{s['diff_ci95_pp']:.0f})")
            else:
                cells.append("—")
        print(f"| **{m}** | " + " | ".join(cells) + " |")

    # 3. Driving incidents table (pooled across all completed difficulties)
    print("\n## Driving Incidents & Telemetry (Keyboard vs Normal Thumb)\n")
    print("| Difficulty | Water Falls / rd | Tower Hits / rd | Ramp Misses / Attempts | Flips Landed / Attempted | Chests / rd | Items Thrown / rd | Speed (m/s) | Boost% | Drift% |")
    print("|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|")
    for d, (ov, _) in by_diff.items():
        tt = ov["totals"]
        b_rm = f"{tt['base_ramp_misses']}/{tt['base_ramp_attempts']}"
        t_rm = f"{tt['test_ramp_misses']}/{tt['test_ramp_attempts']}"
        b_fl = f"{tt['base_flips_landed']}/{tt['base_flips_attempted']}"
        t_fl = f"{tt['test_flips_landed']}/{tt['test_flips_attempted']}"
        print(
            f"| **{d}** | {fmt_rate(ov['water_falls'])} | {fmt_rate(ov['non_ramp_tower_hits'])} "
            f"| {b_rm} → {t_rm} | {b_fl} → {t_fl} "
            f"| {ov['chests']['base']:.1f} → {ov['chests']['test']:.1f} "
            f"| {ov['items_thrown']['base']:.1f} → {ov['items_thrown']['test']:.1f} "
            f"| {ov['speed']['base']:.1f} → {ov['speed']['test']:.1f} "
            f"| {ov['boost_percent']['base']:.1f} → {ov['boost_percent']['test']:.1f} "
            f"| {ov['drift_percent']['base']:.1f} → {ov['drift_percent']['test']:.1f} |"
        )

    # 4. Sensitivity table (clumsy / normal / good on Medium)
    sens_arms = ("thumb_good", "thumb", "thumb_clumsy")
    sens_rows = []
    for arm in sens_arms:
        pb, pt = [], []
        for m in TB.MAPS:
            kb = TB.load_cell(TB.cell_file(out_dir, "Medium", m, "keyboard"))
            th = TB.load_cell(TB.cell_file(out_dir, "Medium", m, arm))
            common = [s for s in seeds if s in kb and s in th]
            pb.extend(kb[s] for s in common)
            pt.extend(th[s] for s in common)
        if pb:
            sens_rows.append((arm, TB.paired_summary(pb, pt)))
    if sens_rows:
        print("\n## Thumb Skill Sensitivity on Medium (All 8 Maps Paired vs Same Keyboard Seeds)\n")
        print("| Profile | N | Win% (95% CI) | Paired Diff vs KB | Water Falls / rd | Tower Hits / rd | Lifts / Slide-offs / Btn-Miss |")
        print("|---|---:|---:|---:|---:|---:|---:|")
        for arm, ov in sens_rows:
            print(
                f"| **{arm}** | {ov['n']} | {ov['test_wins']}/{ov['n']} = {fmt_pct(ov['test_pct'], ov['test_ci'])} "
                f"| **{fmt_diff(ov['diff_pp'], ov['diff_ci95_pp'])}** (p={ov['mcnemar_p']:.4g}) "
                f"| {ov['water_falls']['test']:.2f} ({ov['water_falls']['diff']:+.2f}) "
                f"| {ov['non_ramp_tower_hits']['test']:.2f} ({ov['non_ramp_tower_hits']['diff']:+.2f}) "
                f"| {ov['thumb_lifts']:.1f} / {ov['thumb_slide_offs']:.1f} / {ov['thumb_btn_misses']:.1f} |"
            )


if __name__ == "__main__":
    main()
