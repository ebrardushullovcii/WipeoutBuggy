"""Run with python Game/Tools/test_seat_masks.py."""
import tempfile
import unittest
from pathlib import Path

import numpy as np

from seat_masks import measure


class SeatMaskTest(unittest.TestCase):
    def sample(self, mask, rows):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "000015.bin"
            mask.tofile(path)
            path.with_suffix(".csv").write_text("90,640,360,26,0,0\n" + rows)
            return measure(path)

    def test_hidden_fallen_and_small(self):
        # Two riders line up exactly. The fallen one is nearer. Another
        # living rider has only a few pixels left above a tower.
        mask = np.zeros((360, 640), dtype="<u2")
        mask[150:180, 316:324] = 2000
        mask[150:180, 348:356] = 60002
        mask[150:154, 348:356] = 2000
        result = self.sample(mask, "1,2000,0,0,2000,0,190,0,0\n"
                                   "2,3500,0,0,3500,0,190,1,1\n"
                                   "3,2000,200,0,2000,200,190,1,0\n")
        self.assertEqual(result["visible"], 0)
        self.assertEqual(result["bodies_pct"], 0)
        self.assertGreater(result["towers_pct"], 0)

    def test_overlap_and_effects(self):
        mask = np.zeros((360, 640), dtype="<u2")
        mask[150:180, 316:324] = 2000
        mask[160:180, 324:328] = 3000
        mask[170:173, :] = 60000
        mask[173:174, :] = 60001
        result = self.sample(mask, "1,2000,0,0,2000,0,190,1,1\n"
                                   "2,3000,50,0,3000,50,190,1,0\n")
        self.assertEqual((result["visible"], result["large"], result["riding"]), (2, 1, 1))
        self.assertEqual((result["road_visible"], result["road_large"]), (2, 1))
        self.assertEqual(result["bodies_pct"], round((26 * 8 + 16 * 4) * 100 / mask.size, 4))
        self.assertEqual(result["weapons_pct"], round(300 / 360, 4))
        self.assertEqual(result["effects_pct"], round(100 / 360, 4))

    def test_edge_pack_is_not_a_road_pack(self):
        mask = np.zeros((360, 640), dtype="<u2")
        mask[150:180, 76:84] = 2000
        result = self.sample(mask, "1,2000,-1500,0,2000,-1500,190,1,1\n")
        self.assertEqual((result["large"], result["road_large"]), (1, 0))


if __name__ == "__main__":
    unittest.main()
