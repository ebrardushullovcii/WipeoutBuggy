"""Run with python Game/Tools/test_sound_names.py. The import has to find every sound that the game asks for."""
import csv
from pathlib import Path
import unittest

import sound_names

ROOT = Path(__file__).resolve().parents[2]
SOUNDS = ROOT / 'art/sound/sounds.csv'


class SoundNames(unittest.TestCase):
    def setUp(self):
        self.found = sound_names.wanted(sound_names.read(SOUNDS), ROOT / 'Game/Source/WipeoutBuggy', ROOT / 'data')

    def test_single_words(self):
        self.assertLessEqual({'evolve', 'jackpot'}, self.found)

    def test_sounds_of_the_water(self):
        with open(ROOT / 'data/map_events.csv', encoding='utf-8-sig', newline='') as f:
            asked = {r[c] for r in csv.DictReader(f) for c in ('RiseSound', 'FallSound')} - {'None', ''}
        self.assertLessEqual({'tide_rises', 'tide_falls', 'flood_rises', 'flood_slurps'}, asked)
        self.assertLessEqual(asked, self.found)

    def test_lines_of_the_drivers(self):
        for driver in ('nana_nitro', 'kevin'):
            for moment in ('start', 'boost', 'jump', 'ouch', 'win', 'lose'):
                self.assertIn(f'{driver}_{moment}', self.found)

    def test_single_versions(self):
        self.assertIn('king_burp', self.found)

    def test_leaves_out_what_nobody_plays(self):
        self.assertNotIn('freezer_snowball_loop', self.found)

    def test_gameplay_sound_previews(self):
        # An F1 entry alone should never be the only reason a file gets imported.
        import re
        code = ROOT / 'Game/Source/WipeoutBuggy'
        menu = (code / 'SoundTryPage.cpp').read_text(encoding='utf-8')
        previews = set(re.findall(r'"([a-z][a-z0-9_]+)"', menu))
        gameplay = set()
        for f in code.glob('*.*'):
            if f.name != 'SoundTryPage.cpp':
                gameplay.update(re.findall(r'"([a-z][a-z0-9_]*)(?:#[^"\n]*)?"', f.read_text(encoding='utf-8')))
        self.assertLessEqual({'breaker_growl', 'tide_score', 'barry_puffs', 'regatta_loop', 'fan_circus_loop'}, previews)
        self.assertLessEqual(previews, self.found)
        self.assertLessEqual(previews - {'tide_rises', 'tide_falls', 'flood_rises', 'flood_slurps'}, gameplay)


if __name__ == '__main__':
    unittest.main()
