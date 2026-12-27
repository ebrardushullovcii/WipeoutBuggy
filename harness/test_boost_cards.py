"""The garage must quote the actual duration on both sides of every tank upgrade."""
import csv
import unittest
from pathlib import Path

DATA = Path(__file__).resolve().parents[1] / "data"


def rows(name):
    with (DATA / f"{name}.csv").open(encoding="utf-8-sig", newline="") as file:
        return list(csv.DictReader(file))


class BoostCards(unittest.TestCase):
    def test_duration_and_description_at_every_level(self):
        descriptions = {r["Name"]: r["What"] for r in rows("garage_upgrades")}
        stats = rows("garage_stats")
        for car in rows("cars"):
            name = car["Name"]
            previous = float(car["BoostSeconds"])
            upgrades = [r for r in stats if r["Car"] == name and r["Stat"] == "BoostSeconds"]
            self.assertTrue(upgrades, name)
            for row in upgrades:
                key = f"{name}_{row['Part']}_{row['Level']}"
                duration = float(row["Value"])
                with self.subTest(upgrade=key):
                    self.assertGreater(duration, previous)
                    self.assertEqual(descriptions[key], f"Boost lasts {previous:g} to {duration:g} seconds")
                previous = duration
