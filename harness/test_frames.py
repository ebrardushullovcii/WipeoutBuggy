#!/usr/bin/env python3
"""Regression tests for scenario.check_frames() input validation."""
import sys, unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import scenario  # noqa: E402


class CheckFramesTest(unittest.TestCase):
    def test_valid_specs(self):
        for spec in (
            "steady",
            "unclamped",
            "jitter 8-25",
            "jitter 5",
            "jitter 0.5-2.5",
            "spike 100 every 2",
            "spike 50-250 every 4",
            "spike 250 every 0.5",
            "pause 3 at 15",
            "pause 2 at 0",
            "jitter 8-25, spike 50-250 every 4, pause 3 at 15, unclamped",
            "jitter 8-25 + pause 2 at 10",
        ):
            with self.subTest(spec=spec):
                self.assertEqual(scenario.check_frames(spec), spec)

    def test_rejects_degenerate_and_invalid_specs(self):
        for bad in (
            "spike 100 every 0",
            "spike 100 every 0.0",
            "spike 0 every 1",
            "spike 0-0 every 1",
            "spike 0-100 every 1",
            "pause 0 at 5",
            "pause 0.0 at 5",
            "jitter 0-0",
            "jitter 0",
            "jitter 0-25",
            "garbage",
            "spike 100 every -1",
            "pause -1 at 5",
            "pause 2 at -1",
        ):
            with self.subTest(bad=bad):
                with self.assertRaises(scenario.Wrong, msg=f"expected Wrong for {bad!r}"):
                    scenario.check_frames(bad)


if __name__ == "__main__":
    unittest.main()
