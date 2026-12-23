"""Pictures on the coast map, from the finished files. Uses the map, light, crowd and plants of Speed Trap's stage.

python coast.py guilty|wrestling [percent] [samples]     -> ../work/coast-<name>.png
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
MOVES = os.path.dirname(HERE)
TRAP = os.path.normpath(MOVES + '/../merged-towers/speed-trap/source/stage.py')
SCENE, percent, samples = (sys.argv[1:] + ['guilty', '40', '8'][len(sys.argv) - 1:])[:3]
sys.dont_write_bytecode = True
sys.path.insert(0, HERE)
from rigs import WHO

script = open(TRAP, encoding='utf8').read()
start, rest = script.split("at, to, lens = CAMERAS[WHAT]\n")
finish = rest[rest.index("c = bpy.data.cameras.new('c')"):].replace("'%s/work/stage-%s.png' % (HOME, WHAT)", "'%s/work/coast-%s.png' % (MOVES, SCENE)")
__file__ = TRAP
sys.argv = ['stage.py', 'guilty', percent, samples]
if SCENE == 'wrestling': os.environ.setdefault('PAIR', '09')
exec(start)
OURS = []


def show(who, clip, t, x, y, turned, z=None, to=None):
    """A finished character in one moment of a clip. turned: 0 looks along the tower's front."""
    f, arm, _, mesh = WHO[who]
    for o in list(lab.collection.objects): lab.collection.objects.unlink(o)
    if '%d' in mesh: names = lambda n: n in (arm, mesh % 0)
    elif who in ('muscle', 'hunk'): names = lambda n: n == arm or n.startswith(mesh) and n.endswith('LOD0') and '_Cap_' not in n
    else: names = lambda n: n == arm or n.startswith(mesh) and '0' in n.split('_')[1][1:]
    o, a = bring(ART + '/' + f, names, (clip,))
    for k in ('guilty', 'carry-off', 'wrestling'): a.update(bring('%s/%s.blend' % (MOVES, k), lambda n: False, ('%s_%s' % (who, clip),))[1])
    rig = o[arm]
    rig.location, rig.rotation_euler = (0, 0, 0), (0, 0, 0)
    rig.animation_data_clear()
    rig.animation_data_create()
    rig.animation_data.action = a.get('%s_%s' % (who, clip)) or a[clip]
    rig.animation_data.action_slot = rig.animation_data.action.slots[0]
    parts = [q for q in o.values() if q.type == 'MESH']
    p = PLACE @ V((x, y, 0))
    p.z = height(p) if z is None else z
    M = to or Matrix.Translation(p) @ Matrix.Rotation(angle + radians(turned), 4, 'Z')
    for q, m in zip(parts, frozen(rig, parts, t + 1)): put(m, M @ q.matrix_world)
    OURS.append((M.translation.copy(), {'board-giant': 4.5, 'surf-van': 8, 'hunk': 3}.get(who, 1.9)))
    print('OUT', who, clip, t, flush=True)
    return M


def from_camera(ahead, right):
    d = (V(to) - V(at)).to_2d().normalized()
    return V(at).to_2d() + d * ahead + V((d.y, -d.x)) * right


clear = 0
if SCENE == 'guilty':
    at, to, lens = (-7.5, -29.5, 2.9), (-1.6, -4, 4.3), 25
    tower('SpeedTrap_Attack', 116)
    CAMERAS['guilty'] = (at, to, lens)
    crowd('Surfer_Guilty', 1)
    clear = 14
    for who, t, ahead, right, turned in (('kite-surfer', 27, 11.6, -4.7, 12), ('car-hunter', 27, 10.4, -1.9, -34), ('tower-breaker', 27, 9.6, .75, -14), ('small-surfer', 18, 9.9, 2.75, -22), ('crowd-carrier', 51, 10.8, 5.0, -24)):
        show(who, 'Guilty', t, *from_camera(ahead, right), turned)
if SCENE == 'wrestling':
    at, to, lens = (-15.5, -25.5, 3.4), (-1.2, -9.5, 5.4), 24
    old_towers()
    M = show('hunk', 'Hunk_Wrestle', 63, *from_camera(15.6, -5.0), 74)
    show('board-giant', 'Wrestled', 63, 0, 0, 0, to=M @ Matrix.Translation((0, -4.1, 0)) @ Matrix.Rotation(pi, 4, 'Z'))
    M = show('muscle', 'CarryRun_Carrier', 18, *from_camera(12.5, 4.6), -34)
    show('crowd-carrier', 'Carried', 18, 0, 0, 0, to=M)
eye_ = PLACE @ V(at)
for o in list(stage.objects):                                   # the crowd makes room
    p = o.matrix_world.translation
    if o.name.startswith('surfer-') and ((p - eye_).length < clear or any((p - q).length < far for q, far in OURS)): bpy.data.objects.remove(o)
exec(finish)
