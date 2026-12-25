#!/usr/bin/env python3
"""Regression tests for harness.folder() cache key invalidation.

Verifies that changing any input that can alter a round or race (env vars,
harness/art/*.json, Game/Content/Data/*.json, Game/Config/Default*.ini,
map .bin/.json files, data/*.csv, or the compiled play binary) produces a
different cache folder.
"""
import os, sys, tempfile, unittest
from pathlib import Path
from unittest.mock import patch

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import harness  # noqa: E402


class FolderCacheKeyTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        root = Path(self.tmp.name)
        self.repo = root / "repo"
        self.here = root / "harness"
        self.maps = root / "maps"
        self.build = root / "build"
        self.runs = root / "runs"

        (self.repo / "data").mkdir(parents=True)
        (self.repo / "Game" / "Config").mkdir(parents=True)
        (self.repo / "Game" / "Content" / "Data").mkdir(parents=True)
        (self.here / "art").mkdir(parents=True)
        self.maps.mkdir(parents=True)
        self.build.mkdir(parents=True)
        self.runs.mkdir(parents=True)

        # Fixed line endings keep the original folder names portable.
        (self.repo / "data" / "rules.csv").write_text("Key,Value\nA,1\n", encoding="utf-8", newline="\n")
        (self.repo / "Game" / "Config" / "DefaultEngine.ini").write_text("[/Script/Engine.PhysicsSettings]\nMaxPhysicsDeltaTime=0.05\n", encoding="utf-8", newline="\n")
        (self.here / "art" / "props.json").write_text('{"a": 1}\n', encoding="utf-8", newline="\n")
        (self.maps / "Coast.bin").write_bytes(b"coast-bin-v1")
        (self.maps / "Coast.json").write_text('{"pieces": []}\n', encoding="utf-8", newline="\n")
        (self.maps / "SaltRush.bin").write_bytes(b"saltrush-bin-v1")
        (self.maps / "SaltRush.json").write_text('{"race": true}\n', encoding="utf-8", newline="\n")
        (self.build / "play").write_bytes(b"play-binary-v1")

        self._orig = (harness.REPO, harness.HERE, harness.BUILD, harness.RUNS)
        self._env = {k: os.environ.get(k) for k in ("HARNESS_MAPS", "HARNESS_FPS", "HARNESS_FRAMES", "HARNESS_SWITCHES", "HARNESS_CHECKSUM")}
        harness.REPO = self.repo
        harness.HERE = self.here
        harness.BUILD = self.build
        harness.RUNS = self.runs
        os.environ["HARNESS_MAPS"] = str(self.maps)
        for k in ("HARNESS_FPS", "HARNESS_FRAMES", "HARNESS_SWITCHES", "HARNESS_CHECKSUM"):
            os.environ.pop(k, None)

        self.round_job = {"name": "Coast test", "map": "Coast", "switches": "-Waves=Normal"}
        self.race_job = {"name": "SaltRush test", "race": "SaltRush", "switches": "-RaceTest=1"}

    def tearDown(self):
        harness.REPO, harness.HERE, harness.BUILD, harness.RUNS = self._orig
        for k, v in self._env.items():
            if v is None:
                os.environ.pop(k, None)
            else:
                os.environ[k] = v
        self.tmp.cleanup()

    def test_stable_when_nothing_changes(self):
        a = harness.folder("demo.txt", self.round_job)
        b = harness.folder("demo.txt", self.round_job)
        self.assertEqual(a, b)

    def test_original_folder_names(self):
        # Captured before sharing inputs between variants.
        cache = {}
        self.assertEqual(harness.folder("demo.txt", self.round_job, cache).name, "Coast-test-cce00f4e9d")
        self.assertEqual(harness.folder("demo.txt", self.race_job, cache).name, "SaltRush-test-04f1c4e007")

    def test_play_and_load_share_inputs_only_within_each_call(self):
        jobs = [self.round_job, self.race_job, dict(self.round_job, switches="-Waves=Fast")]
        scenario = {"jobs": jobs}
        folders = [harness.folder("demo.txt", job) for job in jobs]
        self.assertEqual(len(set(folders)), len(jobs))
        with patch.object(harness, "_file_digest", wraps=harness._file_digest) as digest:
            # Zero rounds prepares the same folders without launching the game.
            harness.play("demo.txt", scenario, rounds=0, first=1, workers=1)
            for i, folder in enumerate(folders):
                (folder / "1.json").write_text(str(i), encoding="utf-8")
            self.assertEqual(harness.load("demo.txt", scenario, 1, 1),
                             [(job, [i]) for i, job in enumerate(jobs)])
            reads = [call.args[0] for call in digest.call_args_list]
            self.assertEqual(reads.count(self.maps / "Coast.bin"), 2)
            self.assertEqual(reads.count(self.maps / "SaltRush.bin"), 2)
            self.assertEqual(reads.count(self.repo / "data" / "rules.csv"), 4)

        (self.maps / "Coast.bin").write_bytes(b"coast-bin-v2")
        self.assertEqual(harness.load("demo.txt", scenario, 1, 1),
                         [(jobs[0], []), (jobs[1], [1]), (jobs[2], [])])

    def test_env_vars_invalidate_cache(self):
        base = harness.folder("demo.txt", self.round_job)
        for var, val in (
            ("HARNESS_FPS", "120"),
            ("HARNESS_FRAMES", "jitter 8-25"),
            ("HARNESS_SWITCHES", "-FightBeat=0"),
            ("HARNESS_CHECKSUM", "1"),
        ):
            with self.subTest(var=var):
                os.environ[var] = val
                try:
                    changed = harness.folder("demo.txt", self.round_job)
                    self.assertNotEqual(base, changed, f"{var} must change cache key")
                finally:
                    os.environ.pop(var, None)

    def test_harness_art_json_invalidates_cache(self):
        base = harness.folder("demo.txt", self.round_job)
        (self.here / "art" / "props.json").write_text('{"a": 2}\n', encoding="utf-8")
        self.assertNotEqual(base, harness.folder("demo.txt", self.round_job))

    def test_content_data_json_invalidates_cache(self):
        base = harness.folder("demo.txt", self.round_job)
        (self.repo / "Game" / "Content" / "Data" / "props.json").write_text('{"a": 9}\n', encoding="utf-8")
        self.assertNotEqual(base, harness.folder("demo.txt", self.round_job))

    def test_config_ini_invalidates_cache(self):
        base = harness.folder("demo.txt", self.round_job)
        (self.repo / "Game" / "Config" / "DefaultEngine.ini").write_text("[/Script/Engine.PhysicsSettings]\nMaxPhysicsDeltaTime=0.1\n", encoding="utf-8")
        self.assertNotEqual(base, harness.folder("demo.txt", self.round_job))

    def test_map_bin_and_json_invalidate_cache(self):
        base = harness.folder("demo.txt", self.round_job)
        (self.maps / "Coast.bin").write_bytes(b"coast-bin-v2")
        after_bin = harness.folder("demo.txt", self.round_job)
        self.assertNotEqual(base, after_bin, "Coast.bin change must invalidate cache")
        (self.maps / "Coast.json").write_text('{"pieces": [1]}\n', encoding="utf-8")
        after_json = harness.folder("demo.txt", self.round_job)
        self.assertNotEqual(after_bin, after_json, "Coast.json change must invalidate cache")

    def test_race_map_bin_and_json_invalidate_cache(self):
        base = harness.folder("races.txt", self.race_job)
        (self.maps / "SaltRush.bin").write_bytes(b"saltrush-bin-v2")
        after_bin = harness.folder("races.txt", self.race_job)
        self.assertNotEqual(base, after_bin, "SaltRush.bin change must invalidate cache")
        (self.maps / "SaltRush.json").write_text('{"race": true, "v": 2}\n', encoding="utf-8")
        after_json = harness.folder("races.txt", self.race_job)
        self.assertNotEqual(after_bin, after_json, "SaltRush.json change must invalidate cache")

    def test_binary_and_csv_invalidate_cache(self):
        base = harness.folder("demo.txt", self.round_job)
        (self.build / "play").write_bytes(b"play-binary-v2")
        after_bin = harness.folder("demo.txt", self.round_job)
        self.assertNotEqual(base, after_bin, "play binary change must invalidate cache")
        (self.repo / "data" / "rules.csv").write_text("Key,Value\nA,2\n", encoding="utf-8")
        after_csv = harness.folder("demo.txt", self.round_job)
        self.assertNotEqual(after_bin, after_csv, "data/*.csv change must invalidate cache")


if __name__ == "__main__":
    unittest.main()
