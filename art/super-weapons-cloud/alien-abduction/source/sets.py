"""Does the phone fit on the car, and do any six weapons still fit with it? Runs the place solver of more-weapons with this phone added.

python sets.py            Writes only into work/sweeps of this folder, never into places.json.
"""
import os
import sys

D_ = os.path.dirname(os.path.abspath(__file__))
SUPER = os.path.join(D_, '..', '..', '..', 'super-weapons', 'source')
MORE_ = os.path.join(D_, '..', '..', '..', 'more-weapons', 'source')
__file__ = os.path.join(MORE_, 'places.py')
code = open(__file__, encoding='utf8').read()
sys.path.insert(0, MORE_); sys.argv = ['x', '--']; sys.dont_write_bytecode = True
i = code.index('exec(open(os.path.dirname'); k = code.index('from mathutils.bvhtree')
code = code[:i] + "exec(open(MORE_+'/kit.py').read());ROOT=os.path.dirname(D_)\n" + code[k:]

# the super weapons that are not in the shared list yet, as in super-weapons/source/sets.py, and this phone
text = open(os.path.join(SUPER, 'sets.py'), encoding='utf8').read()
exec(text[text.index('NEW={'):text.index('a="exec')])
NEW['MumPhone'] = (dict(weapon='Alien abduction', root='MumPhone', step=2, replaces=('Arcade', 'Tub'), spots=[
    ((0, 2.37, .50), 0, 'Rear bumper'), ((-1.45, -.02, .42), 90, 'Right running board'), ((0, -2.30, .60), 180, 'Front bumper')]),
    'super-weapons-cloud/alien-abduction/alien-abduction.blend')


def trim(n):
    """The rings of the call are light and may pass through anything, and so may the hat while it flies."""
    if n != 'MumPhone': return
    import bmesh
    o = bpy.data.objects['MumPhone_Mesh']; light = {g.index for g in o.vertex_groups if g.name.startswith('ring')}
    b = bmesh.new(); b.from_mesh(o.data); w = b.verts.layers.deform.active
    gone = [v for v in b.verts if any(k in light and x > .5 for k, x in v[w].items())]
    print('OUT rings left out', len(gone)); bmesh.ops.delete(b, geom=gone, context='VERTS'); b.to_mesh(o.data); b.free()


a = "exec(open(SRC+'/place_list.py').read())"; assert a in code
code = code.replace(a, a + "\nfor n_,(p_,f_) in NEW.items():\n if n_ not in PARTS:PARTS[n_]=p_;FILES[f_]=[n_]\n")
code = code.replace('ART=os.path.dirname(ROOT)', "ART=os.path.normpath(D_+'/../../..')")
a = "  r=bpy.data.objects[P['root']];"; assert a in code
code = code.replace(a, "  trim(n);r=bpy.data.objects[P['root']];").replace("print('RESULT", "print('OUT")
exec(code[:code.index("json.dump({'note'")])
