"""Builds nanas-handbag.blend or grandpas-nap.blend with the full and two lighter meshes, plus the three .glb files.

python package.py nanas-handbag
python package.py grandpas-nap      The lighter meshes, the save without private paths and the export are the ones of super-weapons/source/package.py.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
SET = sys.argv[-1]
exec(open(HERE + '/kit.py', encoding='utf8').read())
exec(open(HERE + {'nanas-handbag': '/handbag.py', 'grandpas-nap': '/grandpa.py'}[SET], encoding='utf8').read())

KEEP = ('eyes_R', 'eyes_L', 'lid_R', 'lid_L', 'brow_R', 'brow_L', 'mouth')      # these keep more of their points
if SET == 'nanas-handbag':
    LODS = {name + '_Stuff': (.40, .16) for name in FLY} | {name + '_Mesh': (.34, .12) for name in FLY} | {'Teeth_Mesh': (.36, .13)}
else:
    LODS = {'Grandpa_Mesh': (.32, .11), 'Grandpa_Chair': (.50, .24), 'Grandpa_Parasol': (.55, .30), 'Grandpa_Paper': (.50, .25), 'Grandpa_Zzz': (.60, .30), 'Grandpa_Shout': (.50, .25), 'Grandpa_Grumble': (.45, .25)}


def small_bits(o, n):
    """Loose bits below this size are left out of lighter version n."""
    if 'Stuff' in o.name: return (.03, .09)[n - 1]
    if o.name in ('Grandpa_Mesh', 'HandbagBig_Mesh'): return (.09, .16)[n - 1]
    if 'Parasol' in o.name: return .05
    return max(o.dimensions) * (.028 if n == 1 else .06) if 'Shout' not in o.name else .05


def signature(o, bm, g):
    """The bolt on the big bag is what you see from the car, so it is never thinned."""
    return o.name == 'HandbagBig_Mesh' and any(o.data.materials[f.material_index].name.endswith('Glow') for v in g for f in v.link_faces)


begin()
if SET == 'nanas-handbag':
    collection('01 Nanas Handbag')
    for i, shape in enumerate((BIG, SMALL, PURSE)): bag(shape).location = ((0, 5, 8.2)[i], 0, 0)
    teeth().location = (10.4, 0, 0)
else:
    collection('01 Grandpas Nap')
    grandpa()
s = bpy.context.scene
s.frame_start, s.frame_end = 1, 96 if SET == 'grandpas-nap' else 48
s.frame_set(1)
steps = open(os.path.join(SUPER, 'package.py'), encoding='utf8').read()


def swap(text, a, b):
    assert a in text, a
    return text.replace(a, b)


steps = steps[steps.index('DEL=list'):]
steps = swap(steps, "LODS=globals().get('LODS',{})", '')
steps = swap(steps, "[max(o.dimensions)*(.028 if n==1 else .075)][0]", 'small_bits(o,n)')
steps = swap(steps, "('eye','eyemad','dropit','walkies','news2')", "('eye','shout','quiet','sign','tag','paper')")
steps = swap(steps, "os.path.join(ROOT,'source','tidy.py')", "os.path.join(SUPER,'tidy.py')")
steps = swap(steps, 'art=painted(bm,g,uv,own)', 'art=painted(bm,g,uv,own) or signature(o,bm,g)')
exec(steps)
