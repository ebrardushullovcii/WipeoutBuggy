"""Exercise the reports of new_pc.py on made-up logs and captures, without a game."""
import tempfile
import unittest
from pathlib import Path

import new_pc


def said(second, text): return f"[2026.12.26-13.05.{second:02}:500][ 12]{text}"


def miss(second, material, state="Missed", step="BasePass", part="FullPSO"):
    return [said(second, "LogEngine: "), "", "PSO PRECACHING MISS:", f"\tType:\t\t\t\t\t{part}", f"\tPSOPrecachingState:\t\t{state}", f"\tMaterial:\t\t\t\t{material}",
            "\tVertexFactoryType:\t\tFInstancedStaticMeshVertexFactory", "\tMDCStatsCategory:\t\tUnknown", f"\tMeshPassName:\t\t\t{step}", "\tShader Hashes:", "\t\tVertexShader:\t\tABC", ""]


def ready(second, where="Dam", left=0):
    return [said(second, f"LogTemp: Display: Shaders: the loading screen of {where} waited 3.20 s for them. At most 120 were on their way at once, {left} still were at the end")]


def hitch(second, ms):
    return [said(second, f"LogPSOHitching: Verbose: Runtime graphics PSO creation hitch ({ms} msec) for Resource  in Pass BasePass (precache status: Missed) - Breadcrumbs: ParallelDraw//M_Slide Slide (1 instances)")]


START = [said(20, "LogTemp: Display: SpeedTest: starting map_dam on Dam (seed 703, 16 towers, 6 weapons)")]


class Reports(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.folder = Path(temporary.name)

    def shaders(self, lines):
        file = self.folder / "game.log"
        file.write_text("\n".join(lines), encoding="utf-8")
        return new_pc.read_shaders(file)

    def test_only_what_comes_after_the_loading_screen_is_late(self):
        found = self.shaders(miss(5, "M_Early") + hitch(6, 30.0) + ready(10) + START + miss(25, "M_Late") + hitch(25, 41.5))
        self.assertEqual(found["early"], 1)
        self.assertEqual([r.get("material") for r in found["late"]], ["M_Late", None])
        self.assertEqual(found["late"][0]["scene"], "map_dam")
        self.assertEqual(found["late"][0]["after"], 15.0)
        self.assertEqual(found["late"][1]["ms"], 41.5)
        self.assertEqual(found["waits"][0]["seconds"], 3.2)

    def test_another_level_is_loading_again(self):
        found = self.shaders(ready(10) + [said(12, "LogLoad: LoadMap: /Game/Maps/Moon")] + miss(13, "M_Moon") + ready(15, "Moon"))
        self.assertEqual(found["late"], [])
        self.assertEqual(found["early"], 1)

    def test_the_same_shader_is_one_line_and_unreals_own_steps_are_apart(self):
        found = self.shaders(ready(10) + START + miss(21, "M_Late", part="ShadersOnly") + miss(22, "M_Late") + miss(23, "Unknown", step="Blur"))
        lines, late = new_pc.shader_report({"map_dam": found})
        text = "\n".join(lines)
        self.assertEqual(late, 1)
        self.assertIn("The game's own things: 1 late", text)
        self.assertIn("Unreal's own steps: 1 late", text)
        self.assertIn("map_dam at 11 s", text)

    def test_a_start_that_never_waited_is_no_good_news(self):
        lines, _ = new_pc.shader_report({"map_dam": self.shaders(START) | {"trouble": "wasn't done after 300 s"}})
        self.assertIn("NEVER WAITED", lines[0])
        self.assertIn("300 s", lines[0])

    def test_memory_of_a_capture_whose_columns_come_at_the_end(self):
        file = self.folder / "a.csv"
        file.write_text("FrameTime,GPUMem/LocalUsedMB\n16,3000\n16,3500,7000,90\nFrameTime,GPUMem/LocalUsedMB,GPUMem/LocalBudgetMB,GPUMem/SystemUsedMB\n[HasHeaderRowAtEnd],1,[platform],Windows\n", encoding="utf-8")
        self.assertEqual(new_pc.read_memory(file), {"LocalUsedMB": 3500, "LocalBudgetMB": 7000, "SystemUsedMB": 90})

    def run_of(self, used, **more):
        return {"size": "1920x1080", "quality": "Ultra", "scenes": {"endgame": {"LocalUsedMB": used, "LocalBudgetMB": 7188}}, "wanted": 1, "trouble": "", "drawn": "1920x1080"} | more

    def test_what_fits_on_which_card(self):
        self.assertEqual(new_pc.verdict(2000, 4096, 1000), "fits")
        self.assertEqual(new_pc.verdict(3000, 4096, 1000), "just fits")
        self.assertEqual(new_pc.verdict(4120, 4096, 1000), "1.0 GB short")
        lines, bad = new_pc.memory_report([self.run_of(4120)], 8188)
        self.assertFalse(bad)
        self.assertIn("1.0 GB of the card", lines[0])
        self.assertIn("1.0 GB short", lines[3])

    def test_a_smaller_picture_or_no_numbers_fail(self):
        self.assertTrue(new_pc.memory_report([self.run_of(4000, drawn="1280x720")], 8188)[1])
        self.assertTrue(new_pc.memory_report([self.run_of(4000, scenes={})], 8188)[1])


if __name__ == "__main__":
    unittest.main()
