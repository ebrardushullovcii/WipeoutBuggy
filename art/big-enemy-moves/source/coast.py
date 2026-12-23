"""Pictures on the coast map, from the finished files. Uses the map, light, crowd and plants of the towers' own stage.py.

python coast.py guilty|wrestling|snow-globe|car-wash|free-samples [percent] [samples]     -> ../work/coast-<name>.png
"""
import json
import os
import sys
from math import degrees

HERE = os.path.dirname(os.path.abspath(__file__))
MOVES = os.path.dirname(HERE)
SCENE, percent, samples = (sys.argv[1:] + ['guilty', '40', '8'][len(sys.argv) - 1:])[:3]
TOWER, PICTURE = {'car-wash': ('car-wash', 'sweep'), 'free-samples': ('free-samples', 'stuck')}.get(SCENE, ('speed-trap', 'guilty'))      # whose stage, and which of its pictures
STAGE = os.path.normpath('%s/../merged-towers/%s/source/stage.py' % (MOVES, TOWER))
sys.dont_write_bytecode = True
sys.path.insert(0, HERE)
from rigs import WHO, shift, turn

script = open(STAGE, encoding='utf8').read()
start, rest = script.split("at, to, lens = CAMERAS[WHAT]\n")
finish = rest[rest.index("c = bpy.data.cameras.new('c')"):].replace("'%s/work/stage-%s.png' % (HOME, WHAT)", "'%s/work/coast-%s.png' % (MOVES, SCENE)")
__file__ = STAGE
sys.argv = ['stage.py', PICTURE, percent, samples]
if SCENE != 'guilty': os.environ.setdefault('PAIR', '09')
exec(start)
theirs = globals().get('show')                                   # the stage's own way to show its tower
OURS = []
J = json.load(open(MOVES + '/moves.json'))
THINGS = {}


def thing(name):
    """SurferGlobe, SurferFoam, SampleCone ... from the towers' finished files"""
    if name not in THINGS: THINGS[name] = bring('%s/merged-towers/%s.blend' % (ART, {'Surfe': 'snow-globe/snow-globe', 'Sampl': 'free-samples/free-samples'}[name[:5]] if name != 'SurferFoam' else 'car-wash/surfer-scrubbed'), lambda n: n == name)[0][name].data
    return THINGS[name]


def show(who, clip, t, x, y, turned, z=None, to=None, wears=(), how=None):
    """A finished character in one moment of a clip. turned: 0 looks along the tower's front. wears hangs on a bone, with the numbers from moves.json."""
    f, arm, _, mesh = WHO[who]
    for o in list(lab.collection.objects): lab.collection.objects.unlink(o)
    if '%d' in mesh: names = lambda n: n in (arm, mesh % 0)
    elif who in ('muscle', 'hunk'): names = lambda n: n == arm or n.startswith(mesh) and n.endswith('LOD0') and '_Cap_' not in n
    else: names = lambda n: n == arm or n.startswith(mesh) and '0' in n.split('_')[1][1:]
    o, a = bring(ART + '/' + f, names, (clip,))
    for k in ('guilty', 'carry-off', 'wrestling', 'snow-globe', 'car-wash', 'free-samples'): a.update(bring('%s/%s.blend' % (MOVES, k), lambda n: False, ('%s_%s' % (who, clip),))[1])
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
    if how:
        now = rig.evaluated_get(lab.view_layers[0].depsgraph).pose.bones[how['bone']].matrix @ rig.data.bones[how['bone']].matrix_local.inverted()
        for n in wears: put(thing(n), M @ now @ shift(how['at']) @ turn(*how['turn']).to_4x4() @ Matrix.Scale(how['scale'], 4)).name = 'ours'
    OURS.append((M.translation.copy(), {'board-giant': 4.5, 'surf-van': 8, 'hunk': 3, 'shark-rider': 7, 'surfer-king': 9}.get(who, 1.9 if SCENE in ('guilty', 'wrestling') else 2.7)))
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
if SCENE == 'snow-globe':
    at, to, lens = (-10.5, -32.5, 3.7), (-1.0, -3, 6.9), 21
    o, _ = bring(ART + '/merged-towers/snow-globe/snow-globe.blend', lambda n: n in ('SnowGlobe', 'SnowGlobe_Mesh', 'SnowGlobe_Glass'))
    rig = o['SnowGlobe']
    for t in rig.animation_data.nla_tracks: t.mute = t.name != 'SnowGlobe_Attack'
    for m in frozen(rig, [q for q in o.values() if q.type == 'MESH'], 97): put(m, PLACE)
    riders = rig.evaluated_get(lab.view_layers[0].depsgraph).pose.bones
    riders = [riders['rider_%d' % (i + 1)].matrix.copy() for i in range(10)]
    for i, who, t in ((0, 'tower-breaker', 4), (3, 'small-surfer', 9), (5, 'car-hunter', 0), (7, 'small-surfer', 2)):
        l, q, k = riders[i].decompose()
        show(who, 'Shaken', t, 0, 0, 0, to=PLACE @ Matrix.LocRotScale(l, q, None))
    o, a = bring(ART + '/surfers/crowd/surfer-crowd.blend', lambda n: n == 'surfer-crowd' or n.endswith('_LOD1'))
    rig = o['surfer-crowd']
    for t in rig.animation_data.nla_tracks: t.mute = True
    rig.animation_data.action = bring(ART + '/merged-towers/snow-globe/surfer-shaken.blend', lambda n: False, ('Surfer_Trapped',))[1]['Surfer_Trapped']
    rig.animation_data.action_slot = rig.animation_data.action.slots[0]
    small = frozen(rig, [o['surfer-%s_LOD1' % l] for l in LOOKS], 22)
    for i, (ahead, right) in enumerate(((18.5, -11.5), (19.5, -3.5), (17, 1.8), (20.5, 6.8), (24, -8), (23.5, .5), (18.8, 11.5), (27, 5))):      # the surfers around them
        p = PLACE @ V((*from_camera(ahead, right), 0)); p.z = height(p)
        m = Matrix.Translation(p) @ Matrix.Rotation(angle + radians(-30 + 23 * (i % 4)), 4, 'Z')
        for q in (small[i % 6], thing('SurferGlobe'), thing('SurferGlobe_Glass')): put(q, m).name = 'ours'
    for who, t, ahead, right, turned in (('kite-surfer', 26, 14.5, -6.6, 8), ('car-hunter', 12, 12.2, -2.3, -26), ('small-surfer', 41, 10.4, .25, -18), ('tower-breaker', 26, 11.6, 2.7, -22), ('crowd-carrier', 13, 13.6, 7.4, -36)):
        M = show(who, 'Trapped', t, *from_camera(ahead, right), turned)
        for n in ('SurferGlobe', 'SurferGlobe_Glass'): put(thing(n), M @ Matrix.Scale(J[SCENE]['globe_scale'][who], 4))
    show('board-giant', 'Souvenir', 92, *from_camera(24.5, 13.5), -34, wears=('SurferGlobe', 'SurferGlobe_Glass'), how=J[SCENE]['souvenir_globe']['board-giant'])
if SCENE == 'car-wash':
    (p, _), (q, _), out_ = along(BRUSH - 3.5), along(BRUSH - 9.5), PLACE.to_3x3() @ V((0, -1, 0))
    at, to, lens = tuple(PLACE.inverted() @ (p + out_ * 13.5 + V((0, 0, 3.0)))), tuple(PLACE.inverted() @ (q.lerp(spot, .20) + V((0, 0, 4.4)))), 20
    exec(rest[rest.index("elif WHAT == 'sweep':") + 2:rest.index("elif WHAT == 'seat':")].replace('show(', 'theirs('))
    for who, t, behind, side in (('small-surfer', 5, 7.6, -4.3), ('tower-breaker', 6, 9.6, -2.0), ('kite-surfer', 5, 10.0, 3.0), ('crowd-carrier', 6, 13.2, 1.4), ('car-hunter', 5, 12.6, -3.6)):
        p, d = along(BRUSH - behind)
        q = PLACE.inverted() @ (p + V((-d.y, d.x, 0)) * side)
        show(who, 'Scrubbed', t, q.x, q.y, degrees(atan2(d.y, d.x) + pi / 2 - angle) - 30, wears=('SurferFoam',), how=J[SCENE]['foam'][who])
if SCENE == 'free-samples':
    at, to, lens = (5.5, -31, 3.7), (-2.4, -4, 8.4), 21
    camera = PLACE @ V(at)
    tower(*CLIPS['stuck'])
    licking()
    for who, clip, t, ahead, right, side in (('tower-breaker', 'LickStuck', 45, 11.0, -1.0, -62), ('crowd-carrier', 'LickStuck', 45, 15.5, -7.8, -58), ('car-hunter', 'LickStuck', 45, 14.6, 6.0, 66), ('kite-surfer', 'LickStuck', 45, 18.5, 1.0, 60), ('small-surfer', 'LickStuck', 45, 9.6, 2.7, 74)):
        c = V((*from_camera(ahead, right), 0))
        far = J[SCENE]['stands_from'][who]['sample_cone']
        a = radians(side)
        q = c + V((sin(a), cos(a), 0)) * far
        M = show(who, clip, t, q.x, q.y, -side)
        o, _ = bring(ART + '/merged-towers/free-samples/surfer-lick.blend', lambda n: n.startswith('SurferTongue'))
        _, act = bring(MOVES + '/free-samples.blend', lambda n: False, ('SurferTongue_Tongue_%s_%s' % (clip, who),))
        rig = o['SurferTongue']
        rig.location = (0, 0, 0)
        rig.animation_data_clear(); rig.animation_data_create()
        rig.animation_data.action = next(iter(act.values()))
        rig.animation_data.action_slot = rig.animation_data.action.slots[0]
        put(frozen(rig, [q for q in o.values() if q.type == 'MESH'], t + 1)[0], M).name = 'ours'
        for n in ('SampleCone', 'SampleIce'): put(thing(n), M @ Matrix.Translation((0, -far, 0))).name = 'ours'
        OURS.append(((M @ V((0, -far, 0))), 2.6))
    show('board-giant', 'Refuse', 27, *from_camera(26, -14.5), 10)
eye_ = PLACE @ V(at)
for o in list(stage.objects):                                   # the crowd makes room
    p = o.matrix_world.translation
    if o.name.startswith(('surfer-', 'SurferFoam', 'SurferTongue', 'SampleCone', 'SampleIce')) and ((p - eye_).length < clear or any((p - q).length < far for q, far in OURS)): bpy.data.objects.remove(o)
exec(finish)
