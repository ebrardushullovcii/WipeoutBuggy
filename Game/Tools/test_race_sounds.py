"""Run with python Game/Tools/test_race_sounds.py. Every sound that a race's code names must get past the filter in USoundBoard::Open, or it stays silent."""
import csv
from pathlib import Path
import re
import unittest

ROOT = Path(__file__).resolve().parents[2]
CODE = ROOT / 'Game/Source/WipeoutBuggy'
QUOTED = re.compile(r'"([a-z]+(?:_[a-z0-9%]+)+)"')
# RaceSettings.cpp loads its clicks itself, without the sound board.
NOT_ON_THE_BOARD = {'RaceSettings.cpp', 'SoundBoard.cpp'}


def read(name):
    return (CODE / name).read_text(encoding='utf-8')


def without_comments(text):
    return re.sub(r'//[^\n]*', '', text)


def loader():
    """What Open lets through in a race: name beginnings, single names, and what each race borrows."""
    lines = [l for l in read('SoundBoard.cpp').splitlines() if '!= bRace' in l or '!(bRace &&' in l]
    rule = '\n'.join(lines)
    starts = tuple(re.findall(r'Name\.StartsWith\(TEXT\("(\w+)"\)\)', rule))
    single = set(re.findall(r'Name == TEXT\("(\w+)"\)', rule))
    around = re.search(r'AllSurroundings\(\)\s*\{(.*?)\}', read('MapMusic.cpp'), re.S)
    single |= set(QUOTED.findall(around[1]))
    table = re.search(r'Borrowed\(\)\s*\{(.*?)return Map;', read('RaceSound.cpp'), re.S)[1]
    borrowed = {race: set(QUOTED.findall(names)) for race, names in re.findall(r'\{ "(\w+)", \{(.*?)\} \}', without_comments(table), re.S)}
    assert starts and 'URaceSound::Borrows(' in rule, 'the filter in USoundBoard::Open looks different now, so this test has to learn it'
    return starts, single, borrowed


def sounds():
    with open(ROOT / 'art/sound/sounds.csv', encoding='utf-8-sig', newline='') as f:
        return {r['Name'] for r in csv.DictReader(f)}


def named_by_races():
    """(file, the race it belongs to or None for all of them, sound name) for all code that uses the race's sound board."""
    known = sounds()
    for path in sorted(CODE.glob('*.cpp')):
        text = path.read_text(encoding='utf-8')
        if '#include "RaceSound.h"' not in text or path.name in NOT_ON_THE_BOARD:
            continue
        text = without_comments(text)
        race = re.search(r'TrackName == "(\w+)"', text)
        if path.name == 'RaceSound.cpp':
            text = re.sub(r'Borrowed\(\)\s*\{.*?return Map;', '', text, flags=re.S)
        # What is said by name counts even if the table doesn't know it. Other words in quotes count if they are sounds.
        said = {n for call in re.findall(r'\b(?:Say|Noise|Hush|Loop2?)\((.*)', text) for n in QUOTED.findall(call) if '%' not in n}
        for name in sorted(said | (set(QUOTED.findall(text)) & known)):
            yield path.name, race and race[1], name


class RaceSounds(unittest.TestCase):
    def test_every_named_sound_is_loaded(self):
        starts, single, borrowed = loader()
        known, found, wrong = sounds(), 0, []
        for file, race, name in named_by_races():
            found += 1
            if name not in known:
                wrong.append(f'{file}: {name} is not in art/sound/sounds.csv')
            elif not (name.startswith(starts) or name in single or name in borrowed.get(race, ())):
                wrong.append(f'{file}: the loader drops {name}. Add it to Borrowed() in RaceSound.cpp, under {race or "every race"}')
        self.assertGreater(found, 40, 'the test no longer finds the sounds in the code')
        self.assertEqual(wrong, [], '\n' + '\n'.join(wrong))

    def test_nothing_is_borrowed_for_nobody(self):
        _, _, borrowed = loader()
        with open(ROOT / 'data/race_tracks.csv', encoding='utf-8-sig', newline='') as f:
            races = {r['Name'] for r in csv.DictReader(f)}
        used = {(race, name) for _, race, name in named_by_races()}
        self.assertLessEqual(set(borrowed), races)
        self.assertEqual({(r, n) for r, names in borrowed.items() for n in names} - used, set())

    def test_every_race_has_its_own_background(self):
        with open(ROOT / 'data/race_tracks.csv', encoding='utf-8-sig', newline='') as f:
            races = [r['Name'] for r in csv.DictReader(f)]
        places = dict(re.findall(r'\{ "(\w+)", \d, \d, "(\w+)" \}', read('MapMusic.cpp')))
        for race in races:
            self.assertIn(places.get(race), sounds(), f'{race} has no background in MapMusic.cpp')
        # A race's level has no map name, so the map says Coast there and every race gets the beach.
        self.assertEqual(read('SoundBoard.cpp').count('ADriveMap::NameOf('), 1, 'ask PlaceName() which map or race it is')


if __name__ == '__main__':
    unittest.main()
