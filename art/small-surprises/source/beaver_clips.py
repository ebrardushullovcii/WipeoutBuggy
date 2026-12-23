"""Safety Inspection, the beaver's half: his checklist, his whistle and two clips on his own skeleton. python beaver_clips.py
Made with the wildlife's tools. Frame 1 is the first, unlike the wildlife's own clips, which start at 0."""
from derby import *
import beaver as B_
FILE = os.path.join(HOME, 'safety-inspection', 'beaver-inspector.blend'); HL, HR = V((.215, -.36, .600)), V((-.215, -.36, .600))


def flat(f, text, at, size, right, up, color, bone, wide=9):
    """Words from the game's font, lying in a plane."""
    if f.lod > 1: return
    P, F_, w = digits(text); k = min(size, wide / w); a = len(f.p); n = V(right).cross(V(up)); [f.v(V(at) + V(right) * p.x * k + V(up) * p.y * k, paint(color), bone, .2) for p in P]; f.f += [tuple(a + i for i in q) for q in F_]
def checklist(f):
    """He reads one side. The queue reads the other."""
    c = HL + V((.015, -.055, .235)); b = 'hand.L'; box(f, c, (.205, .016, .265), 'a5714a', b, .015); box(f, c + V((0, .021, -.015)), (.175, .006, .225), 'fffaf0', b, .004); box(f, c + V((0, -.021, -.015)), (.175, .006, .225), 'ffc21f', b, .004); box(f, c + V((0, .012, .245)), (.075, .030, .032), STEEL, b, .012, shine=.9)
    R_, U = V((-1, 0, 0)), Z; y = .0285
    for i, ok in enumerate((0, 1, 1, 0)):
        z = .13 - .095 * i; box(f, c + V((-.045, y - .001, z - .015)), (.095, .003, .013), NAVY, b, 0, upto=1)
        q = c + V((.115, y, z - .015)); col = '3da34d' if ok else 'e2402f'
        for m, l, t in (((-.018, -.008), .020, 45), ((.012, .006), .036, -50)) if ok else (((0, 0), .036, 45), ((0, 0), .036, -45)): box(f, q + V((-m[0], 0, m[1])), (l, .004, .011), col, b, 0, M.Rotation(radians(t), 3, 'Y'), 1)
    y = -.0285; flat(f, 'NO', c + V((0, y, .115)), .105, X, Z, 'c81f1c', b, .30); flat(f, 'HELMET?', c + V((0, y, .005)), .09, X, Z, NAVY, b, .31); flat(f, 'NEXT!', c + V((0, y, -.135)), .105, X, Z, NAVY, b, .30)
def whistle(f):
    """Orange, with a cord round his paw."""
    b = 'hand.R'; c = HR + V((.045, -.045, .105)); f.tube([c + V((-.034, 0, 0)), c + V((.034, 0, 0))], .056, 'ff7a22', b, 14, 1, Z, 3, .6, caps=(2, 2)); box(f, c + V((0, .062, .030)), (.030, .066, .022), 'ff7a22', b, .008, shine=.6); box(f, c + V((0, .020, .056)), (.020, .016, .006), '23252d', b, 0, upto=1)
    f.tube([c + V((-.036, 0, 0)), c + V((.036, 0, 0))], .030, CREAM, b, 10, 1, Z, 1, .4, caps=(2, 2)); f.tube([c + V((0, -.05, -.02)), c + V((.03, -.08, -.10)), c + V((-.05, -.03, -.17)), c + V((-.09, .04, -.10))], .009, TEAL, b, 5, 8, X, 1)


def clips(r):
    def lids(p, d): p['lid.L'] = dict(r=(d, 0, 0)); p['lid.R'] = dict(r=(d, 0, 0))
    def stand(p, hop=0, tap=0):
        for n, s in (('L', 1), ('R', -1)): r.pin(p, 'foot.' + n, V(B_.BONES['foot.' + n][0]) + V((0, 0, hop + (.03 * tap if s < 0 else 0))), ((-16 * tap if s < 0 else 0), 0, 6 * s))
        p['log'] = dict(s=.001, t=(0, .4, -.2))      # lunch can wait
    def hands(p, left, lt, right, rt): r.leg(p, 'arm.L', 'fore.L', 'hand.L', left, lt, V((1.4, .3, -.8))); r.leg(p, 'arm.R', 'fore.R', 'hand.R', right, rt, V((-1.4, .3, -.6)))
    def point(t, i):
        """Points at somebody in the queue, looks at the list, shakes his head, points at the next one."""
        a = keys(i, (0, 0), (5, 1), (24, 1), (32, 0), (46, 0), (51, 1), (66, 1), (72, 0)); who = keys(i, (0, 0), (6, -4), (26, -4), (34, 0), (46, 0), (52, -34), (66, -34), (72, 0)); jab = .06 * sum(pulse(i, k, k + 5) for k in (6, 12, 52, 58)); no = 13 * sin(i * .95) * pulse(i, 32, 46); p = {}; b = wave(t, 2)
        p['body'] = dict(r=(3 + 5 * a, 0, who * .25), s=(1 + .008 * b, 1 + .008 * b, 1 - .006 * b)); p['chest'] = dict(r=(2 + 3 * a, 0, who * .35)); p['head'] = dict(r=(12 * (1 - a) - 6 * a, 0, who * .5 + no + 10 * (1 - a))); p['jaw'] = dict(r=(4 + 20 * sum(pulse(i, k, k + 5) for k in (6, 12, 52, 58)), 0, 0)); p['hat'] = dict(r=(3 * a, 0, no * .3)); lids(p, mix(4, -30, a)); [p.__setitem__('eye.' + n, dict(r=(18 * (1 - a), 0, 14 * (1 - a)))) for n in 'LR']
        p['tail1'] = dict(r=(4, 0, 9 * wave(t, 2))); p['tail2'] = dict(r=(10 * max(0, wave(t, 6)), 0, 4 * wave(t, 2, -.1))); stand(p, 0, max(0, wave(t, 6)) * (1 - a)); w = radians(who); rest = V((-.10, -.44, .66)); far = V((-.26 + .60 * sin(w), -.66 * cos(w) - .08 - jab, .95 + jab * .5))
        hands(p, V((.20, -.40, .66)) + V((.10, .03, -.05)) * a, (-24 + 14 * a, 0, -8 + 30 * a), rest.lerp(far, a), (mix(20, 78, a), 0, mix(30, who, a))); return p
    def whistle_(t, i):
        """A deep breath, then three blasts on frames 17, 28 and 39. The hat doesn't take it well."""
        hits = (16, 27, 38); blow = sum(keys(i, (h - 2, 0), (h, 1), (h + 6, .8), (h + 9, 0)) for h in hits); air = keys(i, (3, 0), (13, 1), (16, .2), (48, 0)); near = keys(i, (2, 0), (10, 1), (50, 1), (58, 0)); shake = sin(i * 2.4) * blow; p = {}
        p['body'] = dict(r=(3 - 9 * air + 9 * blow, 0, 2 * shake), t=(0, 0, .05 * blow), s=(1 + .07 * air - .03 * blow, 1 + .07 * air - .03 * blow, 1 + .03 * air + .02 * blow)); p['chest'] = dict(r=(2 - 8 * air + 6 * blow, 0, 0)); p['head'] = dict(r=(12 * (1 - near) - 12 * air - 4 * blow, 2 * shake, 10 * (1 - near) + 3 * shake), s=(1 + .06 * blow, 1 + .05 * blow, 1 - .02 * blow)); p['jaw'] = dict(r=(4 + 6 * near, 0, 0)); p['hat'] = dict(t=(0, 0, .16 * sum(pulse(i, h, h + 9) for h in hits)), r=(0, 6 * shake, 8 * shake)); lids(p, mix(4, -40, near) + 90 * blow * .6)
        p['tail1'] = dict(r=(4 + 26 * blow, 0, 0)); p['tail2'] = dict(r=(18 * blow, 0, 6 * shake)); [p.__setitem__('eye.' + n, dict(r=(18 * (1 - near), 0, 14 * (1 - near)))) for n in 'LR']; stand(p, .05 * blow); D, _ = r.solve(p); mouth = D['head'] @ V((0, -.365, .985)); hold = V((.045, -.045 + .128, .105 + .030)); q = Euler((radians(-6), 0, radians(-4)), 'XYZ').to_quaternion(); hands(p, V((.20, -.40, .66)) + V((.06, .02, -.08)) * near, (-24, 0, -8 + 20 * near), V((-.10, -.44, .66)).lerp(mouth - q @ hold, near), (mix(20, -6, near), 0, mix(30, -4, near))); k = smooth(0, 3, i) * smooth(60, 57, i); return r.blend(point(0, 0), p, k) if k < 1 else p
    r.clip('Beaver_Whistle', 60, whistle_, 'Three blasts'); r.clip('Beaver_Point', 72, point, 'Inspects the queue', loop=True)


if __name__ == '__main__':
    s = start('Safety Inspection'); rig = Rig('Beaver', B_.BONES, s); mat = material(); levels(s, rig, mat, 'Checklist', checklist, dict(depth=.2)); levels(s, rig, mat, 'Whistle', whistle, dict(depth=.2)); clips(rig); a = rig.o; a.animation_data.action = None
    for act in sorted(bpy.data.actions, key=lambda q: q.name):
        n = act.frame_range[1] - act.frame_range[0]
        for _, fc in curves(act):
            for c in fc:
                for k in c.keyframe_points: k.co[0] += 1; k.handle_left[0] += 1; k.handle_right[0] += 1
                c.update()
        act.use_frame_range = True; act.frame_start, act.frame_end = 1, n + 1; tr = a.animation_data.nla_tracks.new(); tr.name = act.name; st = tr.strips.new(act.name, 1, act); st.action_slot = act.slots[0]; tr.mute = True; print('RESULT clip', act.name, st.frame_start, st.frame_end)
    for o in bpy.data.objects:
        if o.type == 'MESH' and not o.name.endswith('LOD0'): o.hide_render = True
    for f_ in list(bpy.data.fonts): bpy.data.fonts.remove(f_)
    bpy.data.orphans_purge(do_recursive=True); s.frame_start, s.frame_end = 1, 73; s.frame_set(1); bpy.context.preferences.filepaths.save_version = 0; os.makedirs(os.path.dirname(FILE), exist_ok=True); bpy.ops.wm.save_as_mainfile(filepath=FILE, compress=True); print('RESULT saved', round(os.path.getsize(FILE) / 1e6, 2), 'MB', {o.name: o['triangles'] for o in bpy.data.objects if 'triangles' in o})
