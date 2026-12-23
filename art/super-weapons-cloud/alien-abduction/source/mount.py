"""The phone on the car with the other weapons: python mount.py check | picture [percent] [samples] -> work/mount-alien-abduction-back.png

check: does it touch the other weapons' parts or the driver at any frame? The rings of the call may pass through anything and are left out.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__)); HOME = os.path.dirname(HERE)
SUPER = os.path.normpath(os.path.join(HOME, '..', '..', 'super-weapons', 'source'))
mode, percent, samples = (sys.argv[1:] + ['check', '100', '32'][len(sys.argv) - 1:])[:3]
sys.argv = ['x', '--', mode, 'alien-abduction', percent, samples, 'work']; sys.dont_write_bytecode = True
if mode == 'picture': os.environ['ARMS'] = '1'      # its two brackets pass under the car, through the shark bucket's hitch like those of the UFO
__file__ = SUPER + '/mount.py'
code = open(__file__, encoding='utf8').read()


def trim():
    import bmesh
    o = bpy.data.objects['MumPhone_Mesh']; light = {g.index for g in o.vertex_groups if g.name.startswith('ring')}
    b = bmesh.new(); b.from_mesh(o.data); w = b.verts.layers.deform.active
    bmesh.ops.delete(b, geom=[v for v in b.verts if any(k in light and x > .5 for k, x in v[w].items())], context='VERTS')
    b.to_mesh(o.data); b.free()


def swap(a, b):
    global code
    assert a in code, a
    code = code.replace(a, b)


swap("ART=os.path.dirname(ROOT);", "ART=os.path.dirname(ROOT);ROOT=HOME;")
swap("else:exec(open(D_+'/mount_%s.py'%SET.replace('-','_')).read())", "else:OUT_=();PART='MumPhone';SPOT=(0,2.37,.50);CLIPS={'MumPhone_Idle':49,'MumPhone_Call':37};SHOW=12")
swap("if MODE=='check':", "trim()\nif MODE=='check':")
if not os.getenv('GPU'):
    swap("p.compute_device_type='METAL' if sys.platform=='darwin' else 'OPTIX'", "p.compute_device_type='NONE'"); swap("S.cycles.device='GPU'", "S.cycles.device='CPU'")
# a second look, closer and from behind, because that is where the phone is
swap("('front',(4.3,-7.4,4.2),(0,-.1,1.5))", "('close',(-1.9,6.4,2.3),(0,1.5,1.12))")
exec(code)
