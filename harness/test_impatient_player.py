"""Unit and regression tests for the impatient chaos player and its shrunk reproducers."""
import json
import os
from pathlib import Path
import tempfile
import unittest

import random_player

HERE = Path(__file__).resolve().parent
REPRO_DIR = HERE / "tests" / "impatient"


class ImpatientPlayerTests(unittest.TestCase):
    def test_available_races_and_detection(self):
        with tempfile.TemporaryDirectory() as tmp:
            d = Path(tmp)
            for name, is_race in (("Coast", False), ("SaltRush", True), ("SaltRushLong", True)):
                (d / f"{name}.bin").write_bytes(b"x")
                (d / f"{name}.json").write_text(json.dumps({"name": name, "race": is_race}), encoding="utf-8")
            self.assertEqual(random_player.available_races(d), ["SaltRush", "SaltRushLong"])
            self.assertFalse(random_player.is_race_map(d, "Coast"))
            self.assertTrue(random_player.is_race_map(d, "SaltRush"))
            self.assertTrue(random_player.is_race_map(d, "SaltRushLong"))

    def test_summarize_counts_vanilla_and_f1_findings(self):
        rows = [
            {
                "seed": 1, "map": "Coast", "difficulty": "Medium", "mode": "normal",
                "habit": "wild", "car": "ShoppingCart", "result": "lost_tank",
                "round_seconds": 120.0, "real_seconds": 140.0, "counts": {"drive": 10}, "findings": [],
            },
            {
                "seed": 2, "map": "SaltRushLong", "difficulty": "Medium", "mode": "race",
                "habit": "impatient", "car": "Buggy", "result": "bug",
                "round_seconds": 45.0, "real_seconds": 50.0, "counts": {"pause": 3},
                "findings": [{"kind": "crash", "detail": "boom", "wave": 0, "step": 12, "after_f1": False}],
            },
        ]
        self.assertEqual(random_player.summarize(rows, 1.0), 1)
        self.assertEqual(random_player.summarize(rows[:1], 1.0), 0)

    def test_saved_regression_reproducers(self):
        """Replay every minimal reproducer kept in harness/tests/impatient/ when its map is present."""
        if not REPRO_DIR.is_dir():
            return
        play_bin = Path(os.environ.get("HARNESS_BUILD", HERE / "build")) / "play"
        if not play_bin.exists():
            self.skipTest("harness/build/play not built")
        maps_dir = None
        for cand in (os.environ.get("HARNESS_MAPS"), HERE / "maps", HERE / "defense-maps"):
            if cand and Path(cand).is_dir():
                maps_dir = Path(cand)
                break
        if maps_dir is None:
            self.skipTest("no maps folder available")

        repros = sorted(REPRO_DIR.glob("*.json"))
        if not repros:
            return
        with tempfile.TemporaryDirectory(prefix="wb-repro-") as tmp:
            for idx, repro in enumerate(repros):
                job = json.loads(repro.read_text(encoding="utf-8"))
                m = job.get("map")
                if not m or not (maps_dir / f"{m}.bin").exists() or not (maps_dir / f"{m}.json").exists():
                    continue
                with self.subTest(repro=repro.name):
                    res = random_player.run_job(play_bin, maps_dir, job, Path(tmp) / f"r{idx}")[0]
                    self.assertEqual(res.get("findings", []), [], f"{repro.name} regressed: {res.get('findings')}")
