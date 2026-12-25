"""Exercise the source slices without starting Blender or a compiler."""
from pathlib import Path
import runpy
import unittest

from drive.drive import extract_cars_new

SIM = Path(__file__).resolve().parent
ground_rules = runpy.run_path(str(SIM / 'read-ground.py'))['ground_rules']


class SourceSlices(unittest.TestCase):
    body = 'namespace\n{\n#ifdef A\n# ifndef B\nint x;\n# endif\n#endif\n}\nint y;\n'

    def test_unguarded_keeps_inner_conditionals_and_tail(self):
        self.assertEqual(extract_cars_new('#if A\n#endif\n' + self.body), self.body)

    def test_outer_guard_ends_before_unrelated_code(self):
        text = '#if CARS\n' + self.body + '#endif\n#if OTHER\n#endif\n'
        self.assertEqual(extract_cars_new(text), self.body)

    def test_nested_outer_guards(self):
        text = '#ifndef A\n#ifdef B\n' + self.body + '#else\nother\n#endif\n#endif\n'
        self.assertEqual(extract_cars_new(text), self.body)

    def test_missing_guard_end(self):
        with self.assertRaisesRegex(ValueError, 'CarsNew.cpp'):
            extract_cars_new('#if CARS\n' + self.body)

    def test_actual_car_source(self):
        text = (SIM.parent / 'Game/Source/WipeoutBuggy/CarsNew.cpp').read_text(encoding='utf-8-sig')
        cars = extract_cars_new(text)
        self.assertIn('FCarModel Make', cars)
        self.assertEqual(cars.count('#if'), cars.count('#endif'))

    def test_actual_ground_source(self):
        text = (SIM.parent / 'Game/Tools/export_art.py').read_text(encoding='utf8')
        rules = {}
        exec(ground_rules(text), rules)
        self.assertIn('ground', rules['GROUND'])
        self.assertTrue(callable(rules['classify']))
        self.assertNotIn('trunk', rules)

    def test_missing_or_reversed_markers(self):
        for text in ['# GROUND = (\ndef trunk(', 'GROUND = (', 'def trunk(\nGROUND = (']:
            with self.assertRaisesRegex(ValueError, 'export_art.py'):
                ground_rules(text)


if __name__ == '__main__': unittest.main()
