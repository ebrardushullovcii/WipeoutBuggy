"""Loads one of the nine other towers in any of its tiers. Used by band.py and coast.py. Reads the tower files, never writes them."""
import bpy, os, json, re
from mathutils import Vector
ART = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
SRC_ = open(ART + '/icons/source/towers.py', encoding='utf8').read(); NEWER = ('decoy', 'ramp', 'lighthouse', 'whirlpool', 'lifeguard')
exec(SRC_[SRC_.index("FILE="):SRC_.index("exec(open(HERE")]); exec(SRC_[SRC_.index("def cannon"):SRC_.index("TIERS=")])
KEYS = dict(Riptide='cannon', BrainFreeze='freezer', Gusto='gusto', Livewire='livewire', BigPhony='decoy', Gurgle='whirlpool', Kicker='ramp', Glare='lighthouse', Whistler='lifeguard')
def load(name, coll=None):
    k = KEYS[name]
    with bpy.data.libraries.load(ART + '/' + FILE[k] + '.blend') as (a, b): b.objects = [o for o in a.objects if '_LOD' not in o and '_Col_' not in o]
    obs = [o for o in b.objects if o.type in ('MESH', 'EMPTY')]
    for o in obs: (coll or bpy.context.scene.collection).objects.link(o); o.hide_viewport = False
    for o in b.objects:
        if o not in obs: bpy.data.objects.remove(o)
    T = {re.sub(r'\.\d+$', '', o.name): o for o in obs}; T['_z'] = T['GL_Crane'].location.z if 'GL_Crane' in T else 0; return T
def tier(name, T, a, b):
    "shows one tier. Returns the visible parts"
    k = KEYS[name]; on = RULE[k](a, b); vis = []
    if 'GF_Yaw' in T: T['GF_Yaw'].location.z = _J['yaw_z_tailwind2'] if b >= 2 else _J['yaw_z']
    if 'GL_Crane' in T: T['GL_Crane'].location.z = T['_z'] + LIFT[k](a, b)
    for n, o in T.items():
        if n != '_z' and o.type == 'MESH': o.hide_render = not on(n); vis += [n] * bool(on(n))
    bpy.context.view_layer.update(); return vis
