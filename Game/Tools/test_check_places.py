"""Run with python -m unittest discover -s Game/Tools -p test_check_places.py."""
import csv
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import numpy as np
import check_places as cp


class PlacementTest(unittest.TestCase):
    def test_changed_rows(self):
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / 'Coast.csv'
            old = ['gap', 'Plant, small', 2, -9, 5, .4, 'ground']
            same = ['wall', 'Shop sign', 4, -9, 7, .5, 'wall']
            moved = [*old[:5], .7, 'ground']
            self.assertEqual(cp.report(out, [old, same, old]), 2)
            self.assertEqual(cp.report(out, [same, moved]), 2)
            with (out.parent / 'Coast-new.csv').open(encoding='utf8') as f:
                self.assertEqual(list(csv.reader(f))[1:], [list(map(str, moved))])

    @patch.object(cp, 'np', np, create=True)
    def test_box_uses_lane_and_bank_instead_of_marker_height(self):
        road = dict(points=[[0, 0, 10], [2, 0, 12]], half=[10, 10], bank=[.06, .1])
        z, u, half = cp.box_surface(road, np.array([1., -5., 42.]))
        self.assertEqual((u, half), (5, 10))
        self.assertAlmostEqual(z, 11 + .08*5 - .095*.25)

    @patch.object(cp, 'np', np, create=True)
    def test_island_and_one_cell_path_fail_until_a_wider_bridge_opens(self):
        def marker(x):
            m = np.eye(4)
            m[:2, 3] = [x, 10]
            return dict(matrix=m)
        marks = dict(PlayerStart=marker(5), TowerSquare_01=marker(35))
        heights = np.zeros((20, 42))
        island = np.ones_like(heights, dtype=bool)
        island[:, 20:22] = False
        thin = island.copy()
        thin[10, :] = True
        wide = thin.copy()
        wide[9:12, :] = True
        stages = [(i, heights, dry, np.zeros(2), 1) for i, dry in enumerate([island, thin, wide], 1)]
        def failed(unlock):
            sites = [dict(Site='1', Name='Berth', FromWave=str(unlock))]
            return [wave for _, _, _, wave in cp.tower_approaches('Test', marks, stages, sites)]
        self.assertEqual(failed(1), [1, 2])
        self.assertEqual(failed(3), [])
