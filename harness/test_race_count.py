"""RaceDirector records every put-back as a fall, and only finishers get a time."""
import json
from pathlib import Path
import tempfile
import unittest

import race_count


def count(*players):
    with tempfile.TemporaryDirectory() as tmp:
        folder = Path(tmp)
        info = dict(name="Test", version="long", car="Buggy:new", track="FinalBoardingCall")
        (folder / "set.json").write_text(json.dumps(info), encoding="utf-8")
        for seed, player in enumerate(players):
            car = dict(name="You", falls=0, stuck=0, wipeouts=0, troubles=[]) | player
            watch = dict(length=4350, lips=[], gaps=[], who=["You"], at=[], slow=[])
            row = dict(seed=seed, result="raced", race=dict(racers=[car]), watch=watch)
            (folder / f"{seed}.json").write_text(json.dumps(row), encoding="utf-8")
        return race_count.look(folder)


class RaceCountTests(unittest.TestCase):
    def test_rescue_is_already_in_falls(self):
        report = count(dict(place=2, time=259, falls=2, stuck=1), dict(place=1, time=233))
        self.assertEqual(report["put_back"], 1)
        self.assertEqual(report["falls"], 1)
        self.assertEqual(report["stuck"], .5)

    def test_leading_when_time_runs_out_is_not_a_win(self):
        report = count(dict(place=1, time=0), dict(place=1, time=217), dict(place=2, time=221))
        self.assertEqual(report["won"], 1 / 3)
        self.assertEqual(report["free_won"], 1 / 3)
        self.assertEqual(report["never_arrives"], 1 / 3)
        self.assertEqual(report["time"], 219)
        self.assertNotIn("nobody missed the finish", race_count.text(report))
