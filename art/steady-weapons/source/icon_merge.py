"""The icon of a merge: python icon_merge.py drive-in|fire-brigade -> icons/<name>.png, with the light and the seal of the other super weapons."""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__)); HOME = os.path.dirname(HERE)
SUPER = os.path.normpath(os.path.join(HOME, '..', 'super-weapons')); NAME = sys.argv[-1]
os.makedirs(HOME + '/work', exist_ok=True); sys.dont_write_bytecode = True


def run(script, *swaps):
    """A script of super-weapons that reads and writes in this folder instead."""
    code = open('%s/source/%s' % (SUPER, script), encoding='utf8').read()
    for a, b in swaps:
        assert a in code, a
        code = code.replace(a, b)
    exec(compile(code, script, 'exec'), globals())


def pose():
    """Where everything stands comes from drivein.py and brigade.py."""
    global az, el
    if NAME == 'drive-in':
        az, el = 24, 10
        return [still('Drive_Cart_Mesh', '', 1, I4), still('Drive_Crew_Mesh', 'Crew_Idle', 1, T((0, 0, .168)))]
    az, el = 22, 12
    with D.libraries.load(HOME + '/squirt-gun.blend') as (x, y): y.objects = [n for n in x.objects if n.split('_LOD')[0] in ('Drill_Fish', 'Drill_Fish_Mesh', 'Squirt_Water', 'Squirt_Water_Mesh')]
    for o in y.objects: S.collection.objects.link(o); o.hide_render = True; O[o.name.split('.')[0]] = o
    top = T((0, 0, .30)); bowl = top @ T((.172, .09, .215))
    return [still('Brigade_Engine_Mesh', '', 1, I4), still('Brigade_Gun_Mesh', 'Brigade_Idle', 1, top), still('Brigade_Flame_Mesh', 'Spark_Fire', 4, top @ T((-.172, .09, .205))),
            still('Squirt_Water_Mesh', 'Water_Level', 1, bowl @ T(s=.82)), still('Drill_Fish_Mesh', 'Chief_Idle', 1, bowl @ T((0, 0, .23), s=.82))]


sys.argv = ['icon.py', NAME]; __file__ = SUPER + '/source/icon.py'
swaps = [("SET=sys.argv[-1]", "ROOT=HOME;SET=NAME"), ("else:exec(open(D_+'/icon_%s.py'%SET.replace('-','_')+'').read())", "else:obs=pose()"),
         ("o=O[mesh];a=o.find_armature()\n for t in a.animation_data.nla_tracks:t.mute=t.name!=clip", "o=O[mesh];a=o.find_armature() or o\n for t in (a.animation_data.nla_tracks if a.animation_data else ()):t.mute=t.name!=clip")]
if not os.getenv('GPU'):
    swaps += [("p.compute_device_type='METAL' if sys.platform=='darwin' else 'OPTIX'", "p.compute_device_type='NONE'"), ("S.cycles.device='GPU'", "S.cycles.device='CPU'")]
run('icon.py', *swaps)
__file__ = SUPER + '/source/finish_icon.py'
run('finish_icon.py', ("R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))", "R=HOME"), ("{'pinball':", "{'drive-in':('popcorn-cannon','flip-flop-launcher'),'fire-brigade':('squirt-gun','fire-trail'),'pinball':"),
    ("R+'/../%s/icons/%s.png'", "SUPER+'/../%s/icons/%s.png'"), ("'last-weapons')", "'last-weapons','steady-weapons')"))
