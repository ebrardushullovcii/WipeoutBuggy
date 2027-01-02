#!/usr/bin/env python3
"""Smoke & determinism check for FThumbDriver (real STouchControls via -faketouches).

Usage:
  python3 harness/test_thumb_driver.py
"""
import json
import os
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import harness
import scenario


def run_one(play: Path, maps: Path, job: dict, seed: int, out_dir: Path) -> dict:
    out_dir.mkdir(parents=True, exist_ok=True)
    j = dict(job, seeds=[seed], workers=1)
    jf = out_dir / "job.json"
    jf.write_text(json.dumps(j), encoding="utf-8")
    r = subprocess.run(
        [str(play), "job", str(harness.REPO), str(maps), str(jf), str(out_dir)],
        capture_output=True, text=True, env={**os.environ, "HARNESS_LOG": "0"},
    )
    f = out_dir / f"{seed}.json"
    if r.returncode not in (0, 1) or not f.is_file():
        raise RuntimeError(f"job {job['name']} failed ({r.returncode}): {r.stderr[-800:]}")
    return json.loads(f.read_text(encoding="utf-8"))


def main() -> int:
    play = harness.BUILD / "play"
    if not play.is_file():
        harness.build(True)
    maps = harness.maps()

    txt = """
name: Thumb smoke
map: Coast
difficulty: Easy
waves: 1-5
car: Buggy
driver: NanaNitro
garage: 0
bring: WaterCannon Freezer GiantFan LightningTower RampTower
fps: 60
player: average
item: Grandpa
item: Goat
rounds: 1

[KB]
thumbs: off

[Thumb]
thumbs: normal
"""
    jobs = {j["name"]: j for j in scenario.parse(txt, "thumb-smoke")["jobs"]}
    with tempfile.TemporaryDirectory() as tmp:
        t = Path(tmp)
        kb = run_one(play, maps, jobs["KB"], 1001, t / "kb")
        th1 = run_one(play, maps, jobs["Thumb"], 1001, t / "th1")
        th2 = run_one(play, maps, jobs["Thumb"], 1001, t / "th2")

    wrong = []
    for name, r in (("KB", kb), ("Thumb1", th1), ("Thumb2", th2)):
        if r.get("result") in ("crashed", "couldn't start", "took too long to work out"):
            wrong.append(f"{name} broke: {r.get('result')} {r.get('notes')}")
        for k in ("water_falls", "non_ramp_tower_hits", "ramp_attempts", "ramp_misses", "air_jumps", "flips_attempted"):
            if k not in r:
                wrong.append(f"{name} missing metric {k}")
    if th1.get("speed", 0) < 3.0:
        wrong.append(f"Thumb barely moved (speed={th1.get('speed')}) — STouchControls may not be driving the car")
    if th1.get("thumb_btn_switches", 0) <= 0:
        wrong.append("Thumb never pressed any right-thumb button (thumb_btn_switches=0)")
    # Determinism check on identical seed
    for k in ("result", "wave", "kills", "water_falls", "non_ramp_tower_hits", "thumb_lifts", "thumb_btn_switches"):
        if th1.get(k) != th2.get(k):
            wrong.append(f"Non-deterministic {k}: {th1.get(k)} vs {th2.get(k)}")

    for w in wrong:
        print("FAIL:", w)
    print(
        f"Thumb smoke: {'FAIL' if wrong else 'PASS'} | "
        f"KB speed={kb.get('speed')} items={kb.get('items_thrown')} twr_hits={kb.get('non_ramp_tower_hits')} | "
        f"Thumb speed={th1.get('speed')} items={th1.get('items_thrown')} twr_hits={th1.get('non_ramp_tower_hits')} "
        f"lifts={th1.get('thumb_lifts')} slides={th1.get('thumb_slide_offs')} switches={th1.get('thumb_btn_switches')}"
    )
    return 1 if wrong else 0


if __name__ == "__main__":
    sys.exit(main())
