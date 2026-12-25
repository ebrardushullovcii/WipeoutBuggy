"""Keep all rounds when the work is split over several machines."""
import unittest
from unittest.mock import patch

import ci_rounds as ci


class RoundTests(unittest.TestCase):
    def test_duplicate_variant_names_fail_before_play(self):
        s = {"title": "Test", "jobs": [{"name": "A"}, {"name": "A"}], "seed": 1, "rounds": 1}
        with patch.object(ci.harness, "play") as play:
            for part in (1, ci.PARTS):
                with self.assertRaisesRegex(ValueError, "duplicate variant name 'A'"):
                    ci.play_scenario("test.txt", s, part)
            play.assert_not_called()

    def test_short_scenario_skips_empty_parts_and_keeps_every_variant(self):
        s = {"title": "Test", "jobs": [{"name": "A"}, {"name": "B"}], "seed": 27, "rounds": 1}
        expected = [(job, [{"seed": 27}]) for job in s["jobs"]]
        with patch.object(ci.harness, "play") as play, patch.object(ci.harness, "load", return_value=expected) as load:
            parts = [ci.play_scenario("test.txt", s, part) for part in range(1, ci.PARTS + 1)]
            play.assert_called_once()
            load.assert_called_once_with("test.txt", s, 1, 27)
        self.assertEqual(parts[:-1], [{"A": [], "B": []}] * (ci.PARTS - 1))
        self.assertEqual(list(ci.combine(s, parts)), expected)

    def test_every_variant_and_seed_exactly_once(self):
        for name in ci.SCENARIOS:
            s = ci.scenario.read(ci.harness.HERE / "scenarios" / (name + ".txt"))
            expected = range(s["seed"], s["seed"] + s["rounds"])
            parts = [{job["name"]: [{"seed": seed} for seed in ci.seeds_for(s, part)]
                      for job in s["jobs"]} for part in range(1, ci.PARTS + 1)]
            got = [(job["name"], row["seed"]) for job, rows in ci.combine(s, parts) for row in rows]
            self.assertEqual(got, [(job["name"], seed) for job in s["jobs"] for seed in expected])

    def test_uneven_and_short_ranges(self):
        for n in (1, 3, 5, 41):
            s = {"seed": 27, "rounds": n}
            self.assertEqual([i for k in range(1, ci.PARTS + 1) for i in ci.seeds_for(s, k)],
                             list(range(27, 27 + n)))

    def test_missing_or_repeated_seed_fails_even_with_the_right_total(self):
        s = {"title": "Test", "jobs": [{"name": "A"}], "seed": 1, "rounds": 4}
        for seeds in ([1, 2, 4], [1, 2, 2, 4], [1, 2, 3, 4, 5]):
            with self.assertRaises(ValueError):
                list(ci.combine(s, [{"A": [{"seed": i}]} for i in seeds]))

    def test_missing_variant_fails(self):
        s = {"title": "Test", "jobs": [{"name": "A"}], "seed": 1, "rounds": 4}
        with self.assertRaises(KeyError):
            list(ci.combine(s, [{}]))

    def test_missing_asset_with_or_without_wave_prefix(self):
        s = {"title": "Test", "jobs": [{"name": "A"}], "seed": 1, "rounds": 1}
        for prefix in ("", "wave 1, 3 s: "):
            row = {"seed": 1, "notes": [prefix + "missing-asset: test"]}
            with self.assertRaisesRegex(ValueError, "missing-asset"):
                list(ci.combine(s, [{"A": [row]}]))
