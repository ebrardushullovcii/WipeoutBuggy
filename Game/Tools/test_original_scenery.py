"""Run with python -m unittest discover -s Game/Tools -p test_original_scenery.py."""
from copy import deepcopy
import csv
import math
from pathlib import Path
import unittest

import original_scenery


class SceneryTest(unittest.TestCase):
    def test_only_the_reviewed_copy_moves(self):
        with Path(__file__).with_name('race_scenery.csv').open(encoding='utf8') as f:
            rows = list(csv.DictReader(f))
        self.assertEqual(len(rows), len({(r['Track'], r['Name']) for r in rows}))
        for track in {r['Track'] for r in rows}:
            wanted = [r for r in rows if r['Track'] == track]
            places = []
            for r in wanted:
                m = [[0., -1., 0., float(r['X'])], [1., 0., 0., float(r['Y'])],
                     [0., 0., 1., float(r['Z'])], [0., 0., 0., 1.]]
                places.append(dict(name=r['Name'], role=r['Role'], matrix=m))
            changed = deepcopy(places)
            changed[0]['matrix'][0][3] += 1
            for p in changed[1:]:
                p['role'] = 'solid'
            before = deepcopy(changed)
            original_scenery.place(track, changed + places)
            self.assertEqual(before, changed)
            for place, row in zip(places, wanted):
                m = place['matrix']
                self.assertIn(place['role'], ('prop', 'far'))
                for i, key in enumerate('XYZ'):
                    self.assertAlmostEqual(m[i][3], float(row[key]) + float(row['Move' + key]))
                scale = float(row['Scale'])
                self.assertAlmostEqual(math.hypot(m[0][0], m[1][0]), scale)
                self.assertAlmostEqual(m[2][2], scale)
                self.assertAlmostEqual(math.degrees(math.atan2(-m[0][0], m[1][0])), float(row['Turn']))
