"""Builds angry-goat.blend with the full and two lighter meshes, plus the three .glb files: python package.py

The lighter meshes, the save without private paths and the export are the ones of super-weapons/source/package.py.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
SET = 'angry-goat'
__file__ = os.path.join(HERE, 'kit.py')
for part in ('kit', 'moves', 'goat'): exec(open(os.path.join(HERE, part + '.py'), encoding='utf8').read())

KEEP = ('eye_R', 'eye_L', 'lids', 'brow_R', 'brow_L')      # these keep more of their points
LODS = {'Goat_Mesh': (.33, .112), 'Goat_Towel': (.33, .13), 'Goat_Thread': (.40, .12), 'Goat_Star_Mesh': (.999, .60)}


def small_bits(o, n):
    """Loose bits below this size are left out of lighter version n."""
    return {'Goat_Mesh': (.05, .13)}.get(o.name, (0, 0))[n - 1]


begin()
collection('01 Angry goat')
goat()
star_piece().location = (3.2, 0, 1.6)
s = bpy.context.scene
s.frame_start, s.frame_end = 1, 48
s.frame_set(1)
steps = open(os.path.join(SUPER, 'package.py'), encoding='utf8').read()


def swap(text, a, b):
    assert a in text, a
    return text.replace(a, b)


steps = steps[steps.index('DEL=list'):]
steps = swap(steps, "LODS=globals().get('LODS',{})", '')
steps = swap(steps, "[max(o.dimensions)*(.028 if n==1 else .075)][0]", 'small_bits(o,n)')
steps = swap(steps, 'me=o.data.copy();ob=', 'me=plain(o,n);ob=')
steps = swap(steps, "('eye','eyemad','dropit','walkies','news2')", "('eye',)")
steps = swap(steps, 'art=painted(bm,g,uv,own)', 'art=n==1 and painted(bm,g,uv,own)')
steps = swap(steps, "os.path.join(ROOT,'source','tidy.py')", "os.path.join(SUPER,'tidy.py')")
exec(steps)
