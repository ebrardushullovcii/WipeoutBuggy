"""python test_map_pieces.py: whether a map's own list ends up in sets of its own. Needs numpy, but neither Blender nor Unreal."""
import contextlib, io, json, os, sys, tempfile, unittest
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import bake_pieces, bake_props, map_pieces


def triangle(path, name):
    zero = lambda n: [np.zeros((3, n), np.float32)]
    os.makedirs(os.path.dirname(path), exist_ok=True)
    bake_props.save(os.path.join(os.path.dirname(path), name + '.glb'), dict(Paint=dict(at=dict(POSITION=[np.float32([[0, 0, 0], [1, 0, 0], [0, 1, 0]])], NORMAL=[np.float32([[0, 0, 1]] * 3)], TEXCOORD_0=zero(2)), tris=[np.array([[0, 1, 2]])])))
    os.replace(os.path.join(os.path.dirname(path), name + '.glb'), path)


class Pieces(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory(); self.addCleanup(self.tmp.cleanup); t = self.tmp.name
        self.art, self.cache, lists = (os.path.join(t, n) for n in ('art', 'cache', 'tools')); os.makedirs(os.path.join(lists, 'pieces'))
        was = map_pieces.HERE; map_pieces.HERE = lists; self.addCleanup(setattr, map_pieces, 'HERE', was); self.list = os.path.join(lists, 'pieces', 'Airport.py')
        triangle(os.path.join(self.art, 'map-airport', 'bags.glb'), 'Bag'); triangle(os.path.join(self.art, 'map-airport', 'hats.glb'), 'Hat_Sock')

    def bake(self, text):
        with open(self.list, 'w') as f: f.write(text)
        with contextlib.redirect_stdout(io.StringIO()): bake_pieces.main(self.art, self.cache)

    def test_two_sets(self):
        self.bake("PIECES = {'map-airport/bags': dict(Bag=dict(shadow=0), Case=dict(root='Bag'))}\nHATS = {'map-airport/hats': dict(Hat_Sock={})}")
        for set_, sheet, names in (('Airport', 'pieces-Airport', ['Bag', 'Case']), ('AirportHats', 'hats-Airport', ['Hat_Sock'])):
            out = os.path.join(self.cache, 'pieces', 'Airport', set_)
            with open(os.path.join(out, sheet + '.json')) as f: said = json.load(f)['pieces']
            self.assertEqual(sorted(said), names)
            for n in names:
                self.assertEqual(said[n]['mesh'], f'/Game/Art/Pieces/{set_}/{n}.{n}'); self.assertIn(said[n]['first'], said[n]['clips'])
                self.assertTrue(os.path.exists(os.path.join(out, 'pieces', n + '.glb')))
            self.assertTrue(os.path.exists(os.path.join(out, f'Moves_{set_}.exr')))

    def test_same_name_twice(self):
        with self.assertRaises(SystemExit): self.bake("PIECES = {'map-airport/bags': dict(Bag={}, BAG=dict(root='Bag'))}")

    def test_missing_art(self):
        with self.assertRaises(SystemExit): self.bake("PIECES = {'map-airport/nothing': dict(Bag={})}")

    def test_real_lists(self):
        map_pieces.HERE = HERE
        for name in map_pieces.maps():
            self.assertTrue(map_pieces.sets(name), name); map_pieces.loops(name)
            for set_, _, list_ in map_pieces.sets(name):
                if set_.endswith('Hats'): self.assertTrue(all(n.startswith('Hat_') for specs in list_.values() for n in specs), name)


if __name__ == '__main__': unittest.main()
