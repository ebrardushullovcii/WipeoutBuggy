"""The icon: python icon.py -> work/icon-alien-abduction.png and icons/alien-abduction.png, with the light and the seal of the other super weapons."""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__)); HOME = os.path.dirname(HERE)
SUPER = os.path.normpath(os.path.join(HOME, '..', '..', 'super-weapons')); NAME = 'alien-abduction'
os.makedirs(HOME + '/work', exist_ok=True); sys.dont_write_bytecode = True


def run(script, *swaps):
    """A script of super-weapons that reads and writes in this folder instead."""
    code = open('%s/source/%s' % (SUPER, script), encoding='utf8').read()
    for a, b in swaps:
        assert a in code, a
        code = code.replace(a, b)
    exec(compile(code, script, 'exec'), globals())


def pose():
    """Close to her face, plate and nozzle: what still reads at 48 pixels. The funnel is left short on purpose."""
    global az, el
    az, el = 14, 4
    o = O['Mothership_Mesh']; m = still('Mothership_Mesh', 'Mothership_Loop', 37, I4)
    names = [g.name for g in o.vertex_groups]; low = {i for i, n in enumerate(names) if n.startswith(('wind', 'junk', 'ground', 'catch', 'chain'))}
    import bmesh
    b = bmesh.new(); b.from_mesh(m.data); w = b.verts.layers.deform.active
    bmesh.ops.delete(b, geom=[v for v, q in zip(b.verts, o.data.vertices) if any(g.group in low and g.weight > .5 for g in q.groups)], context='VERTS')
    b.to_mesh(m.data); b.free()
    return [m]


sys.argv = ['icon.py', NAME]; __file__ = SUPER + '/source/icon.py'
swaps = [("SET=sys.argv[-1]", "ROOT=HOME;SET=NAME"), ("else:exec(open(D_+'/icon_%s.py'%SET.replace('-','_')+'').read())", "else:obs=pose()")]
if not os.getenv('GPU'):
    swaps += [("p.compute_device_type='METAL' if sys.platform=='darwin' else 'OPTIX'", "p.compute_device_type='NONE'"), ("S.cycles.device='GPU'", "S.cycles.device='CPU'")]
run('icon.py', *swaps)
__file__ = SUPER + '/source/finish_icon.py'
run('finish_icon.py', ("R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))", "R=HOME"), ("{'pinball':", "{'alien-abduction':('ufo','black-hole-drain'),'pinball':"),
    ("R+'/../%s/icons/%s.png'", "SUPER+'/../%s/icons/%s.png'"))
