"""Do the moon's hats touch anything on the water tank? The test of art/tank-hats/source/fit.py, with these three. python fit.py"""
import os
HERE_ = os.path.dirname(os.path.abspath(__file__)); THERE = os.path.normpath(HERE_ + '/../../../tank-hats/source'); H = {'__file__': THERE + '/fit.py', '__name__': 'fit'}
for f in ('kit', 'hats'): exec(open('%s/%s.py' % (THERE, f), encoding='utf8').read(), H)
import bpy


def mesh_of(n):
    with bpy.data.libraries.load(HERE_ + '/../moon-hats.blend') as (x, y): y.meshes = [n]
    return y.meshes[0]


text = open(THERE + '/fit.py', encoding='utf8').read(); i = text.index("    json.dump("); j = text.index("    tree = lambda", i); H.update(HATS=['Hat_MoonBoot', 'Hat_TinfoilHat', 'Hat_FishBowl'], mesh_of=mesh_of, __name__='__main__')      # places.json is theirs and stays as it is
exec(compile(text[:i] + text[j:], 'fit', 'exec'), H)
