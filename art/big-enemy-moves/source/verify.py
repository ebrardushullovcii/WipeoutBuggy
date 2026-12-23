"""Checks the exported GLB files and the clips on the finished characters. Run export.py first.

python verify.py <skeleton ...>      all of them without a name. They can run side by side
"""
import glob
import json
import sys

sys.path.insert(0, __import__('os').path.dirname(__import__('os').path.abspath(__file__)))
from rigs import *
import globe
import guilty
import samples
import wrestling

J = json.load(open(HOME + '/moves.json'))
FILE = {**{w: ['guilty'] for w in guilty.MOVES}, 'crowd-carrier': ['guilty', 'carry-off'], 'muscle': ['carry-off'], **{w: ['wrestling'] for w in wrestling.BOSS}}
NEW = ['snow-globe', 'car-wash', 'free-samples']
for w in [*guilty.MOVES, *wrestling.BOSS]: FILE[w] = FILE[w] + NEW
FILE['SurferTongue'] = ['free-samples']
OTHERS = {w: sorted(glob.glob(ART + '/more-enemies-*/%s-*.blend' % w)) for w in ('tower-breaker', 'crowd-carrier', 'kite-surfer', 'small-surfer', 'car-hunter')}
FEET = {'tower-breaker': ['foot.L', 'foot.R'], 'car-hunter': ['foot.L', 'foot.R'], 'small-surfer': ['leg.L', 'leg.R'], 'crowd-carrier': ['feet_A', 'feet_B'], 'board-giant': ['foot_L', 'foot_R'], 'muscle': ['foot.L', 'foot.R']}
bad = 0


def check(ok, who, text):
    global bad
    bad += not ok
    print('OUT', 'ok  ' if ok else 'FAIL', who, text, flush=True)


def pose(arm, action, frame):
    d = arm.animation_data or arm.animation_data_create()
    d.use_nla = False
    d.action = action
    d.action_slot = action.slots[0]
    bpy.context.scene.frame_set(frame)
    return {q.name: q.matrix.copy() for q in arm.pose.bones}


def differ(a, b):
    """The largest shift of a bone, in metres, measured at its start and one bone's axes further."""
    return max((a[n] @ V(p) - b[n] @ V(p)).length for n in a for p in ((0, 0, 0), (.5, 0, 0), (0, .5, 0), (0, 0, .5)))


def one(who):
    fresh()
    r = Rig(who)
    frames = {**J['guilty']['frames'], **J['carry']['frames'], **J['wrestling']['frames'], **{k: n for f in NEW for k, n in J[f]['frames'].items()}}
    if who == 'SurferTongue': frames = {'Tongue_%s_%s' % (k, w): n for k, n in J['free-samples']['frames'].items() for w in guilty.MOVES}
    clips = {}
    for f in FILE[who]:
        with bpy.data.libraries.load('%s/%s.blend' % (HOME, f)) as (src, dst): dst.actions = [a for a in src.actions if a.startswith(who + '_')]
        mine = {a.name[len(who) + 1:]: a for a in dst.actions}
        before = set(bpy.data.objects), set(bpy.data.actions)
        bpy.ops.import_scene.gltf(filepath='%s/%s-%s.glb' % (HOME, f, who))
        arm = next(o for o in bpy.data.objects if o not in before[0] and o.type == 'ARMATURE')
        glb = {a.name.split('_' + arm.name)[0].split('.')[0]: a for a in bpy.data.actions if a not in before[1]}
        check(set(glb) == set(mine), who, '%s: %s arrive in the GLB' % (f, ', '.join(sorted(mine))))
        check({b.name for b in arm.data.bones} >= {b.name for b in r.arm.data.bones}, who, '%s: %d bones in the GLB' % (f, len(arm.data.bones)))
        far = 0
        for n in mine:
            a, b = mine[n].frame_range
            c = glb[n].frame_range[0]
            check(int(b - a) == frames[n] == round(glb[n].frame_range[1] - c), who, '%s has %d frames' % (n, frames[n]))
            for t in (0, frames[n] // 3, frames[n] // 2, frames[n]):
                # the importer turns bones its own way, so only the starts of the bones can be compared
                x, y = pose(r.arm, mine[n], int(a) + t), None
                y = pose(arm, glb[n], round(c) + t)
                far = max(far, max(((arm.matrix_world @ y[k]).translation - x[k].translation).length for k in x))
        check(far < .003, who, '%s: GLB and .blend at most %.1f mm apart' % (f, far * 1000))
        clips.update(mine)
        for o in [o for o in bpy.data.objects if o not in before[0]]: bpy.data.objects.remove(o)
    P = lambda n, t: pose(r.arm, clips[n], t + 1)
    first = pose(r.arm, r.actions[WHO[who][2]], 1)
    if 'Guilty' in clips:
        check(differ(P('Guilty', 0), P('Guilty', 96)) < .001, who, 'Guilty closes')
        check(differ(P('Caught', 20), P('Guilty', 0)) < .001, who, 'Caught ends where Guilty starts')
        check(differ(P('Caught', 0), first) < .001, who, 'Caught starts on the first frame of ' + WHO[who][2])
    if 'Carried' in clips:
        check(differ(P('Carried', 0), P('Carried', 72)) < .001 and differ(P('Flying', 0), P('Flying', 26)) < .001, who, 'Carried and Flying close')
        check(differ(P('Grabbed', 48), P('Carried', 0)) < .001 and differ(P('Tossed', 0), P('Carried', 0)) < .001, who, 'Grabbed, Carried and Tossed fit together')
        q = shift(J['carry']['release_point'])
        a, b = P('Tossed', 24), P('Flying', 0)
        check(differ(a, {n: (q @ m if r.PAR[n] else m) for n, m in b.items()}) < .01, who, 'Flying takes over at the release point')
    if 'CarryRun_Carrier' in clips:
        check(differ(P('CarryRun_Carrier', 0), P('CarryRun_Carrier', 72)) < .001, who, 'CarryRun_Carrier closes')
        check(differ(P('Grab_Carrier', 48), P('CarryRun_Carrier', 0)) < .001 and differ(P('Toss_Carrier', 0), P('CarryRun_Carrier', 0)) < .001, who, 'the three clips fit together')
        check(differ(P('Grab_Carrier', 0), first) < .001 and differ(P('Toss_Carrier', 96), pose(r.arm, r.actions['Muscle_Toss'], 97)) < .001, who, 'starts in Stand and ends like Toss')
    if 'Wrestled' in clips:
        check(differ(P('Wrestled', 0), first) < .001 and differ(P('Wrestled', 150), first) < .02, who, 'starts and ends on the first frame of ' + WHO[who][2])
        check(differ(P('Wrestled', 18), P('Wrestled', 108)) < .005, who, 'frames 18 to 108 can repeat')
    ENDS = {'Shaken': 24, 'Trapped': 60, 'Souvenir': 120, 'Scrubbed': 32, 'Wash': 64, 'Lick': 30, 'LickStuck': 120}
    for n, t in ENDS.items():
        if n in clips: check(differ(P(n, 0), P(n, t)) < .001, who, n + ' closes')
    if 'Refuse' in clips: check(differ(P('Refuse', 0), first) < .001 and differ(P('Refuse', 89), first) < .001, who, 'Refuse starts and ends on the first frame of ' + WHO[who][2])
    if 'Lick' in clips:
        check(differ(P('Lick', 0), P('LickStuck', 0)) < .001 and differ(P('LickStuck', 49), P('LickFree', 0)) < .001 and differ(P('LickFree', 25), first) < .001, who, 'Lick, LickStuck and LickFree fit together, and then ' + WHO[who][2])
    if 'Trapped' in clips:                                           # does he fit into his globe?
        k, out, low = globe.SCALE[who], -9, 9
        for t in range(0, 60, 3):
            P('Trapped', t)
            q = r.points()
            out, low = max(out, max((p - globe.CENTRE * k).length for p in q) - globe.GLASS * k), min(low, min(p.z for p in q) - globe.FLOOR * k)
        check(out < 0 and low > -.12, who, 'Trapped stays %.2f m inside the glass, lowest point %.2f m from the floor' % (-out, low))
        far = 0
        for t in range(0, 24, 3):
            P('Shaken', t)
            q = r.points()
            far = max(far, max(p.length for p in q))
        print('OUT      ', who, 'Shaken reaches %.1f m from its origin' % far)
    if who == 'SurferTongue':
        for w in guilty.MOVES:
            check(differ(P('Tongue_Lick_' + w, 0), P('Tongue_LickStuck_' + w, 0)) < .001 and differ(P('Tongue_LickStuck_' + w, 49), P('Tongue_LickFree_' + w, 0)) < .001, who, 'the clips for the %s fit together' % w)
            ice = samples.WHERE[w][2]
            check(max((P('Tongue_LickStuck_' + w, t)['tip'].translation - V(ice)).length for t in range(0, 121, 10)) < .03, who, 'the tip stays on the ice for the ' + w)
    # sudden jumps from one frame to the next
    for n, a in clips.items():
        last, most, when = None, 0, 0
        for t in range(frames[n] + 1):
            now = {k: m.translation.copy() for k, m in P(n, t).items()}
            if last:
                d = max((now[k] - last[k]).length for k in now)
                if d > most: most, when = d, t
            last = now
        size = max(r.T[k].length for k in r.T)
        check(most < (.45 if n == 'Caught' or who == 'SurferTongue' else .3) * size, who, '%s: fastest joint moves %.2f m in one frame, at %d' % (n, most, when))
    if who in FEET:
        for n in clips:
            if n in ('Grabbed', 'Carried', 'Tossed', 'Flying', 'Shaken'): continue
            z = []
            for t in range(0, frames[n] + 1, 4): P(n, t); z.append(r.low(FEET[who]))
            check(min(z) > -.10, who, '%s: lowest foot from %.2f to %.2f m above the sand' % (n, min(z), max(z)))
    # the desert's and the dam's versions
    for f in OTHERS.get(who, ()):
        with bpy.data.libraries.load(f) as (src, dst): dst.armatures = src.armatures[:]
        a = dst.armatures[0]
        same = {b.name for b in a.bones} == set(r.B0) and max((a.bones[n].matrix_local.translation - m.translation).length + (a.bones[n].matrix_local.to_quaternion().rotation_difference(m.to_quaternion()).angle % tau) % 6.28 for n, m in r.B0.items()) < .01
        check(same, who, 'same skeleton in ' + os.path.basename(f))


if __name__ == '__main__':
    for w in sys.argv[1:] or FILE: one(w)
    print('OUT', 'ALL GOOD' if not bad else '%d PROBLEMS' % bad)
    sys.exit(bad > 0)
