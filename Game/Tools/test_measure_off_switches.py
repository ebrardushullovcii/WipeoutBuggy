"""Unit tests for measure_off_switches.py (runs without Unreal or a PC queue ticket)."""
import json
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import measure_off_switches as mod


class MeasureOffSwitchesTests(unittest.TestCase):
    def test_plan_covers_all_unmeasured_group3_and_shadows(self):
        plan = mod.build_plan()
        covered = set()
        for job in plan:
            for sw in job.get("switches", []):
                covered.add(sw)
            if "switch" in job:
                covered.add(job["switch"])
        expected = {
            "OnePlants", "OneGround", "OnePeople", "OneRivals",
            "LowCascades", "SceneryCasters", "KeptDetail", "SoftSpots",
            "FlatShadowPictures", "ShadowStandIns", "AoBeside",
            "TowerFarShadows", "TowerShadowVersion", "MergedLightShadows",
            "RaceWheelShadows", "RaceBoxShadows", "RaceTwinWheels", "RaceLightPeople",
            "TsrPair", "SolidCrowd", "SolidWeapons", "SolidPuffs", "PrepareCrowd",
            "DrawFirst", "CalmPools", "FindsCull", "AirportPrepareFlight",
            "ShaderPrepCrowd", "HudCache", "UnregEmptyGroups", "HideRoom",
            "BoardingPlaneShadow", "DropShadows", "LightShadowContact",
        }
        self.assertEqual(expected - covered, set(), f"Missing switches from plan: {expected - covered}")
        self.assertTrue(any(j["kind"] == "menu_test" and j["menu_test"] == "runaway" for j in plan))
        # Every visual switch must have at least one job with shots=True.
        visual_with_shots = {
            sw for j in plan if j.get("shots") for sw in j.get("switches", [])
        }
        self.assertEqual(mod.VISUAL_SWITCHES - visual_with_shots, set())
        # SceneryCasters is forced on whenever Look 1 is active, so its job must disable Look 1 (LookOne=1).
        scenery_jobs = [j for j in plan if "SceneryCasters" in j.get("switches", [])]
        self.assertTrue(scenery_jobs and all("LookOne=1" in j.get("speed_on", []) for j in scenery_jobs))

    def test_queue_command_uses_turn_sh(self):
        cmd = mod.queue_command("D:/UnrealSetup/turn.sh", ["--job-id=shadow_plane"])
        self.assertEqual(cmd[1:4], ["D:/UnrealSetup/turn.sh", "unreal", "4000"])
        self.assertIn("--worker", cmd)
        self.assertIn("--job-id=shadow_plane", cmd)

    def test_windows_line_quotes_unreal_values(self):
        line = mod.windows_line([
            "D:/Game/WipeoutBuggy.exe",
            "-ExecCmds=t.MaxFPS 0, r.VSync 0, r.ScreenPercentage 100",
            "-ProfileDir=D:/My Folder/profile",
            "-RenderOffscreen",
        ])
        self.assertIn('-ExecCmds="t.MaxFPS 0, r.VSync 0, r.ScreenPercentage 100"', line)
        self.assertIn('-ProfileDir="D:/My Folder/profile"', line)
        self.assertIn("-RenderOffscreen", line)

    def test_summary_table_combines_repeated_abba_and_classifies_shadows(self):
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp)
            res = out / "results"
            shots = out / "shots" / "shadow_plane"
            res.mkdir(parents=True)
            shots.mkdir(parents=True)
            (shots / "race_finalboardingcall-BoardingPlaneShadow-base.png").write_bytes(b"png")
            (shots / "race_finalboardingcall-BoardingPlaneShadow-changed.png").write_bytes(b"png")

            # Two ABBA passes for BoardingPlaneShadow costing ~0.12 ms (should pass < 0.3 ms)
            for rep, saved in ((1, -0.11), (2, -0.13)):
                (res / f"shadow_plane_r{rep}-compare.json").write_text(json.dumps({
                    "scene": "race_finalboardingcall",
                    "compared": [{
                        "key": "BoardingPlaneShadow", "choice": "On", "value": 1,
                        "frames": 1200, "frame_ms_usual": 6.20,
                        "frame_ms_saved": saved, "frame_ms_se": 0.02, "frame_ms_ci95": 0.04,
                        "game_ms_saved": 0.0, "draw_ms_saved": -0.02, "gpu_ms_saved": saved,
                        "low_1_ms_saved": -0.15, "draw_calls_saved": -4,
                    }],
                }), encoding="utf-8")

            # One pass for a speed switch that saves 0.65 ms +- 0.08 ms (FASTER)
            (res / "late_cpu_r1-compare.json").write_text(json.dumps({
                "scene": "endgame",
                "compared": [{
                    "key": "HudCache", "choice": "30 Hz", "value": 30,
                    "frames": 1200, "frame_ms_usual": 8.50,
                    "frame_ms_saved": 0.65, "frame_ms_se": 0.04, "frame_ms_ci95": 0.08,
                    "game_ms_saved": 0.62, "draw_ms_saved": 0.02, "gpu_ms_saved": 0.0,
                    "low_1_ms_saved": 0.90, "draw_calls_saved": 0,
                }],
            }), encoding="utf-8")

            rows = mod.summarize_results(out)
            by_key = {r["key"]: r for r in rows}
            self.assertIn("UNDER 0.3ms", by_key["BoardingPlaneShadow"]["verdict"])
            self.assertEqual(len(by_key["BoardingPlaneShadow"]["shots"]), 2)
            self.assertIn("FASTER", by_key["HudCache"]["verdict"])
            self.assertTrue((out / "report.md").is_file())
            self.assertTrue((out / "report.json").is_file())


if __name__ == "__main__":
    unittest.main()
