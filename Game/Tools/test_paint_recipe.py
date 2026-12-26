"""python -m unittest Game/Tools/test_paint_recipe.py: what counts as a changed recipe for a paint, and what doesn't."""
import os, subprocess, sys, textwrap, unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import paint_recipe

SCRIPT = '''
SHARED = 'float3 p = Pos;'
SIZES = (170, 230)
memo = {}


class Graph:
    """A few shortcuts."""
    def num(self, v): return float(v)
    def twice(self, v): return self.num(v) * 2


def helper(g, start):
    # how far
    return g.twice(start) + 1


def paints(name='M_Prop', near=SIZES):
    """Four looks."""
    g = Graph(); memo['last'] = name
    return [helper(g, near[0]) + SIZES[1], SHARED, name in {'M_Prop', 'M_Item', 'M_Find'}, (lambda k: k * 3)(2)]


def other():
    return 7
'''


def made(text, name='paints'):
    """The script as the import runs it: compiled from its text into one shared place."""
    world = {'__name__': '__main__'}
    exec(compile(textwrap.dedent(text), 'script.py', 'exec'), world)
    return world[name]


class Fingerprint(unittest.TestCase):
    def print_of(self, text, *more): return paint_recipe.fingerprint(made(text), *more)

    def test_the_same_script_gives_the_same(self):
        self.assertEqual(self.print_of(SCRIPT), self.print_of(SCRIPT))

    def test_comments_blank_lines_and_moved_lines_dont_count(self):
        moved = '\n\n# a new comment\n' + SCRIPT.replace('# how far', '# how far, in cm').replace("return 7", "return 8")
        self.assertEqual(self.print_of(SCRIPT), self.print_of(moved))

    def test_a_number_in_the_function_counts(self):
        self.assertNotEqual(self.print_of(SCRIPT), self.print_of(SCRIPT.replace('k * 3', 'k * 4')))

    def test_a_number_in_a_helper_counts(self):
        self.assertNotEqual(self.print_of(SCRIPT), self.print_of(SCRIPT.replace('+ 1', '+ 2')))

    def test_a_method_of_a_class_it_uses_counts(self):
        self.assertNotEqual(self.print_of(SCRIPT), self.print_of(SCRIPT.replace('* 2', '* 5')))

    def test_a_text_and_a_row_of_numbers_it_uses_by_name_count(self):
        self.assertNotEqual(self.print_of(SCRIPT), self.print_of(SCRIPT.replace('float3 p = Pos;', 'float3 p = Pos * 2;')))
        self.assertNotEqual(self.print_of(SCRIPT), self.print_of(SCRIPT.replace('(170, 230)', '(170, 240)')))

    def test_a_usual_value_counts(self):
        self.assertNotEqual(self.print_of(SCRIPT), self.print_of(SCRIPT.replace("name='M_Prop'", "name='M_Item'")))
        self.assertNotEqual(self.print_of(SCRIPT), self.print_of(SCRIPT.replace("def helper(g, start):", "def helper(g, start, more=4):")))

    def test_what_it_is_handed_counts(self):
        self.assertNotEqual(self.print_of(SCRIPT, 'M_Prop', (170, 230)), self.print_of(SCRIPT, 'M_PropGlass', (170, 230)))
        self.assertNotEqual(self.print_of(SCRIPT, 'M_Prop', (170, 230)), self.print_of(SCRIPT, 'M_Prop', (170, 231)))
        self.assertEqual(self.print_of(SCRIPT, dict(a=1, b=[2, 3])), self.print_of(SCRIPT, dict(b=[2, 3], a=1)))

    def test_a_dictionary_it_only_uses_by_name_doesnt_count(self):
        a, b = made(SCRIPT), made(SCRIPT)
        b.__globals__['memo']['x'] = 1
        self.assertEqual(paint_recipe.fingerprint(a), paint_recipe.fingerprint(b))

    def test_the_same_in_a_new_python(self):
        # Sets are ordered differently in every start of Python, and the import starts a new one each time.
        ask = 'import sys; sys.path.insert(0, sys.argv[1]); import paint_recipe, test_paint_recipe as t; print(paint_recipe.fingerprint(t.made(t.SCRIPT), {"b", "a", "c"}))'
        here = os.path.dirname(os.path.abspath(__file__))
        got = {subprocess.run([sys.executable, '-c', ask, here], capture_output=True, text=True, check=True, env={**os.environ, 'PYTHONHASHSEED': seed}).stdout for seed in ('1', '2', '3')}
        self.assertEqual(len(got), 1)


class Numbers(unittest.TestCase):
    def test_what_unreal_keeps_of_a_number_is_the_same_number(self):
        self.assertTrue(paint_recipe.near(0.92, 0.9200000166893005))
        self.assertTrue(paint_recipe.near(0, 0.0))
        self.assertFalse(paint_recipe.near(0.92, 0.93))
        self.assertFalse(paint_recipe.near(None, 0.0))

    def test_a_paint_has_the_numbers_or_not(self):
        has = dict(Rough=0.5, Glow=0.2199999988079071, Tint=(1.0, 0.5, 0.25, 1.0), Old=3.0)
        self.assertTrue(paint_recipe.same_numbers(has, dict(Rough=.5, Glow=.22, Tint=(1, .5, .25, 1))))
        self.assertFalse(paint_recipe.same_numbers(has, dict(Rough=.5, Glow=.23)))
        self.assertFalse(paint_recipe.same_numbers(has, dict(Rough=.5, Metal=0)))
        self.assertFalse(paint_recipe.same_numbers(has, dict(Tint=(1, .5, .3, 1))))


if __name__ == '__main__':
    unittest.main()
