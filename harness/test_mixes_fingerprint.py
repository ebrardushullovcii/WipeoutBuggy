#!/usr/bin/env python3
"""Regression tests for mixes/count fingerprint guards and stage() invalidation.

Fails on unpatched mixes.py / count.py (where exact.jsonl and stage/ silently
reuse stale rounds/tables across commits, binaries, maps, tables, and settings),
and passes once run_guard enforces fingerprints, --fresh archiving, and end checks.
"""
import json, os, shutil, sys, tempfile, unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import count, harness, mixes, scenario  # noqa: E402


class MixesFingerprintGuardTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        root = Path(self.tmp.name)
        self.repo = root / "repo"
        self.here = root / "harness"
        self.maps = root / "maps"
        self.build = root / "build"
        self.runs = root / "runs"
        self.counts_out = root / "counts"

        (self.repo / "data").mkdir(parents=True)
        (self.repo / "sim").mkdir(parents=True)
        (self.repo / "Game" / "Config").mkdir(parents=True)
        (self.repo / "Game" / "Content" / "Data").mkdir(parents=True)
        (self.repo / "Game" / "Source" / "WipeoutBuggy").mkdir(parents=True)
        (self.here / "art").mkdir(parents=True)
        self.maps.mkdir(parents=True)
        self.build.mkdir(parents=True)
        self.runs.mkdir(parents=True)
        self.counts_out.mkdir(parents=True)

        (self.repo / "data" / "rules.csv").write_text("Key,Value,Notes\nArmorLeast,0.2,test\n", encoding="utf-8")
        (self.repo / "data" / "towers.csv").write_text("Name,Ready,PathA,PathB,BuildXp\nWaterCannon,True,A,B,100\n", encoding="utf-8")
        (self.repo / "data" / "tower_upgrades.csv").write_text("Id,Tower,Path,Tier,Name,Cost\n", encoding="utf-8")
        (self.repo / "sim" / "game.mjs").write_text("// sim v1\n", encoding="utf-8")
        (self.repo / "Game" / "Config" / "DefaultEngine.ini").write_text("[/Script/Engine.PhysicsSettings]\nMaxPhysicsDeltaTime=0.05\n", encoding="utf-8")
        (self.repo / "Game" / "Source" / "WipeoutBuggy" / "BuggyTuning.h").write_text("// tuning v1\n", encoding="utf-8")
        (self.here / "art" / "props.json").write_text('{"v": 1}\n', encoding="utf-8")
        (self.here / "rough.mjs").write_text("// rough v1\n", encoding="utf-8")
        (self.maps / "Coast.bin").write_bytes(b"coast-bin-v1")
        (self.maps / "Coast.json").write_text('{"pieces": []}\n', encoding="utf-8")
        (self.build / "play").write_bytes(b"play-binary-v1")

        self._orig = (
            harness.REPO, harness.HERE, harness.BUILD, harness.RUNS,
            scenario.REPO, scenario.DATA,
            mixes.HERE, mixes.MAPS, mixes.STEPS,
            count.REPO, count.HERE, count.OUT,
        )
        env_keys = (
            "HARNESS_MAPS", "HARNESS_FPS", "HARNESS_FRAMES", "HARNESS_SWITCHES",
            "HARNESS_CHECKSUM", "MIX_STEPS", "MIX_CROWD", "MIX_MAPS", "MIX_HAS", "MIX_REROLL", "MIX_PAIRS",
        )
        self._env = {k: os.environ.get(k) for k in env_keys}
        harness.REPO = self.repo
        harness.HERE = self.here
        harness.BUILD = self.build
        harness.RUNS = self.runs
        scenario.REPO = self.repo
        scenario.DATA = self.repo / "data"
        mixes.HERE = self.here
        mixes.MAPS = ("Coast",)
        mixes.STEPS = 1
        count.REPO = self.repo
        count.HERE = self.here
        count.OUT = self.counts_out
        os.environ["HARNESS_MAPS"] = str(self.maps)
        for k in env_keys[1:]:
            os.environ.pop(k, None)

    def tearDown(self):
        (
            harness.REPO, harness.HERE, harness.BUILD, harness.RUNS,
            scenario.REPO, scenario.DATA,
            mixes.HERE, mixes.MAPS, mixes.STEPS,
            count.REPO, count.HERE, count.OUT,
        ) = self._orig
        for k, v in self._env.items():
            if v is None:
                os.environ.pop(k, None)
            else:
                os.environ[k] = v
        self.tmp.cleanup()

    def test_exact_fingerprint_changes_for_every_input(self):
        import run_guard
        t = scenario.Tables()
        base_fp, _ = run_guard.exact_fingerprint(harness, t, maps=("Coast",), steps=1, crowd=0, garage=0)

        def check_changes(label, fn):
            with self.subTest(changed=label):
                fp2 = fn()
                self.assertNotEqual(base_fp, fp2, f"changing {label} must change exact fingerprint")

        # Binary
        (self.build / "play").write_bytes(b"play-binary-v2")
        check_changes("binary", lambda: run_guard.exact_fingerprint(harness, scenario.Tables(), maps=("Coast",), steps=1, crowd=0, garage=0)[0])
        (self.build / "play").write_bytes(b"play-binary-v1")

        # Map .bin and .json
        (self.maps / "Coast.bin").write_bytes(b"coast-bin-v2")
        check_changes("Coast.bin", lambda: run_guard.exact_fingerprint(harness, scenario.Tables(), maps=("Coast",), steps=1, crowd=0, garage=0)[0])
        (self.maps / "Coast.bin").write_bytes(b"coast-bin-v1")
        (self.maps / "Coast.json").write_text('{"pieces": [1]}\n', encoding="utf-8")
        check_changes("Coast.json", lambda: run_guard.exact_fingerprint(harness, scenario.Tables(), maps=("Coast",), steps=1, crowd=0, garage=0)[0])
        (self.maps / "Coast.json").write_text('{"pieces": []}\n', encoding="utf-8")

        # Base data/*.csv and --data rule override
        (self.repo / "data" / "rules.csv").write_text("Key,Value,Notes\nArmorLeast,0.4,test\n", encoding="utf-8")
        check_changes("data/rules.csv", lambda: run_guard.exact_fingerprint(harness, scenario.Tables(), maps=("Coast",), steps=1, crowd=0, garage=0)[0])
        (self.repo / "data" / "rules.csv").write_text("Key,Value,Notes\nArmorLeast,0.2,test\n", encoding="utf-8")

        alt_data = Path(self.tmp.name) / "alt_data"
        shutil.copytree(self.repo / "data", alt_data)
        (alt_data / "rules.csv").write_text("Key,Value,Notes\nArmorLeast,0.4,override\n", encoding="utf-8")
        check_changes("--data rule change", lambda: run_guard.exact_fingerprint(harness, scenario.Tables(folder=alt_data), maps=("Coast",), steps=1, crowd=0, garage=0, data_dir=alt_data)[0])

        # Config and art JSONs
        (self.repo / "Game" / "Config" / "DefaultEngine.ini").write_text("[/Script/Engine.PhysicsSettings]\nMaxPhysicsDeltaTime=0.1\n", encoding="utf-8")
        check_changes("DefaultEngine.ini", lambda: run_guard.exact_fingerprint(harness, scenario.Tables(), maps=("Coast",), steps=1, crowd=0, garage=0)[0])
        (self.repo / "Game" / "Config" / "DefaultEngine.ini").write_text("[/Script/Engine.PhysicsSettings]\nMaxPhysicsDeltaTime=0.05\n", encoding="utf-8")

        (self.here / "art" / "props.json").write_text('{"v": 2}\n', encoding="utf-8")
        check_changes("harness/art/props.json", lambda: run_guard.exact_fingerprint(harness, scenario.Tables(), maps=("Coast",), steps=1, crowd=0, garage=0)[0])
        (self.here / "art" / "props.json").write_text('{"v": 1}\n', encoding="utf-8")

        # Settings: steps, crowd, garage, and HARNESS_* env vars
        check_changes("MIX_STEPS", lambda: run_guard.exact_fingerprint(harness, scenario.Tables(), maps=("Coast",), steps=2, crowd=0, garage=0)[0])
        check_changes("MIX_CROWD", lambda: run_guard.exact_fingerprint(harness, scenario.Tables(), maps=("Coast",), steps=1, crowd=1, garage=0)[0])
        check_changes("garage", lambda: run_guard.exact_fingerprint(harness, scenario.Tables(), maps=("Coast",), steps=1, crowd=0, garage=1)[0])

        for var, val in (
            ("HARNESS_FPS", "144"),
            ("HARNESS_FRAMES", "jitter 8-25"),
            ("HARNESS_SWITCHES", "-OwnWaves"),
            ("HARNESS_CHECKSUM", "1"),
            ("MIX_REROLL", "1"),
            ("MIX_PAIRS", "1"),
        ):
            os.environ[var] = val
            try:
                check_changes(var, lambda: run_guard.exact_fingerprint(harness, scenario.Tables(), maps=("Coast",), steps=1, crowd=0, garage=0)[0])
            finally:
                os.environ.pop(var, None)

    def test_exact_refuses_stale_or_legacy_resume_and_fresh_archives_aside(self):
        folder = self.runs / "mixes" / "count-good"
        folder.mkdir(parents=True)
        exact_file = folder / "exact.jsonl"
        # Legacy pre-guard row (no fingerprint field)
        legacy_row = {"group": "good", "n": 0, "map": "Coast", "difficulty": "Medium", "seed": 1, "won": True, "wave": 30}
        exact_file.write_text(json.dumps(legacy_row) + "\n", encoding="utf-8")

        # Without --fresh, exact() must stop instead of reusing/mixing the legacy row.
        with self.assertRaises(scenario.Wrong):
            mixes.exact([], folder, harness, scenario.Tables(), workers=1, minutes=1, garage=0)

        # With --fresh, the old file is moved aside into archive/ and a clean fingerprint file is written.
        mixes.exact([], folder, harness, scenario.Tables(), workers=1, minutes=1, garage=0, fresh=True)
        self.assertFalse(exact_file.exists(), "old exact.jsonl must be moved aside on --fresh")
        archived = list((folder / "archive").glob("*exact.jsonl"))
        self.assertEqual(len(archived), 1, "old exact.jsonl must be archived, not deleted")
        self.assertIn('"seed": 1', archived[0].read_text(encoding="utf-8"))
        self.assertTrue((folder / "exact.fingerprint.json").is_file())

    def test_exact_refuses_mismatched_fingerprint_after_binary_change(self):
        import run_guard
        folder = self.runs / "mixes" / "count-good"
        folder.mkdir(parents=True)
        fp1, parts1 = run_guard.exact_fingerprint(harness, scenario.Tables(), maps=("Coast",), steps=1, crowd=0, garage=0)
        (folder / "exact.fingerprint.json").write_text(json.dumps({"fingerprint": fp1, "parts": parts1}), encoding="utf-8")
        row = {"group": "good", "n": 0, "map": "Coast", "difficulty": "Medium", "seed": 1, "won": True, "fingerprint": fp1}
        (folder / "exact.jsonl").write_text(json.dumps(row) + "\n", encoding="utf-8")

        # Matching fingerprint resumes cleanly with zero error.
        mixes.exact([], folder, harness, scenario.Tables(), workers=1, minutes=1, garage=0)

        # After rebuilding play binary, resume must fail with a clear message naming 'binary'.
        (self.build / "play").write_bytes(b"play-binary-v2")
        with self.assertRaises(scenario.Wrong) as ctx:
            mixes.exact([], folder, harness, scenario.Tables(), workers=1, minutes=1, garage=0)
        self.assertIn("binary", str(ctx.exception))
        self.assertIn("--fresh", str(ctx.exception))

    def test_stage_rebuilds_when_inputs_change(self):
        folder = self.runs / "mixes" / "stage-test"
        folder.mkdir(parents=True)
        s1 = mixes.stage(folder, harness, scenario.Tables())
        self.assertIn("ArmorLeast,0.2", (s1 / "data" / "rules.csv").read_text(encoding="utf-8"))
        self.assertIn("sim v1", (s1 / "sim" / "game.mjs").read_text(encoding="utf-8"))

        # Update table and sim file; stage() must NOT reuse stale stage/ directory.
        (self.repo / "data" / "rules.csv").write_text("Key,Value,Notes\nArmorLeast,0.4,updated\n", encoding="utf-8")
        (self.repo / "sim" / "game.mjs").write_text("// sim v2\n", encoding="utf-8")
        s2 = mixes.stage(folder, harness, scenario.Tables())
        self.assertIn("ArmorLeast,0.4", (s2 / "data" / "rules.csv").read_text(encoding="utf-8"))
        self.assertIn("sim v2", (s2 / "sim" / "game.mjs").read_text(encoding="utf-8"))

    def test_count_end_check_fails_on_mixed_fingerprints(self):
        import run_guard
        mixed = Path(self.tmp.name) / "exact.jsonl"
        mixed.write_text(
            json.dumps({"seed": 1, "fingerprint": "aaaa1111bbbb2222"}) + "\n"
            + json.dumps({"seed": 2, "fingerprint": "cccc3333dddd4444"}) + "\n",
            encoding="utf-8",
        )
        with self.assertRaises(scenario.Wrong):
            run_guard.verify_jsonl_fingerprint(mixed, expected_fp="aaaa1111bbbb2222")

        missing = Path(self.tmp.name) / "missing_fp.jsonl"
        missing.write_text(json.dumps({"seed": 1}) + "\n", encoding="utf-8")
        with self.assertRaises(scenario.Wrong):
            run_guard.verify_jsonl_fingerprint(missing, expected_fp="aaaa1111bbbb2222")

        clean = Path(self.tmp.name) / "clean.jsonl"
        clean.write_text(
            json.dumps({"seed": 1, "fingerprint": "aaaa1111bbbb2222"}) + "\n"
            + json.dumps({"seed": 2, "fingerprint": "aaaa1111bbbb2222"}) + "\n",
            encoding="utf-8",
        )
        n, fp = run_guard.verify_jsonl_fingerprint(clean, expected_fp="aaaa1111bbbb2222")
        self.assertEqual((n, fp), (2, "aaaa1111bbbb2222"))


if __name__ == "__main__":
    unittest.main()
