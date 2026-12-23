"""The Drop on the real map, for the pictures: python stage.py <view> [percent] [samples]. Writes work/<view>.png and changes no map file."""
from scene import *
import json, random

OUT = os.path.abspath(HERE + '/..'); LIFT, NOSE, SEAT, CHEST = .15, 5, V((.85, 0, 1.225)), V((-1.15, 0, 1.225)); HAS = {}
Rz = lambda a: Matrix.Rotation(a, 4, 'Z'); T = lambda *p: Matrix.Translation(V(p))


def kit(path):
    """Brings in everything from a file once, out of sight."""
    if path not in HAS:
        c = bpy.data.collections.new('kit'); bpy.context.scene.collection.children.link(c); c.hide_render = True
        with bpy.data.libraries.load(path) as (a, b): b.objects = list(a.objects); b.actions = list(a.actions)
        for o in b.objects: c.objects.link(o)
        HAS[path] = {o.name: o for o in b.objects}, {x.name: x for x in b.actions}
    return HAS[path]


BAKED = {}
def put(names, M, clip=None, frame=1, path=None):
    """Freezes models in one moment of a move and stands them at M."""
    path = path or OUT + '/the-drop.blend'; O, A = kit(path); s = bpy.context.scene; out = []
    key = (path, tuple(names), clip, frame)
    if key not in BAKED:
        for r in {O[n].parent for n in names if O[n].parent}:
            r.animation_data_create()
            for t in r.animation_data.nla_tracks: t.mute = True
            r.animation_data.action = A[clip]; r.animation_data.action_slot = A[clip].slots[0]
        s.frame_set(int(frame)); dg = bpy.context.evaluated_depsgraph_get(); BAKED[key] = []
        for n in names: BAKED[key].append(bpy.data.meshes.new_from_object(O[n].evaluated_get(dg), preserve_all_data_layers=True, depsgraph=dg))
    for me in BAKED[key]: o = bpy.data.objects.new(me.name, me); s.collection.objects.link(o); o.matrix_world = M; out.append(o)
    return out


J = json.load(open(OUT + '/the-drop.json')); P = [V((*p, 0)) for p in J['river']]; L = [0.]
for a, b in zip(P, P[1:] + P[:1]): L.append(L[-1] + (b - a).length)
def river(s, side=0):
    """Point and heading, s metres along the river, side metres to the left."""
    s %= L[-1]; i = next(k for k in range(len(P)) if L[k + 1] >= s); a, b = P[i], P[(i + 1) % len(P)]; d = (b - a).normalized(); h = atan2(d.y, d.x); return a.lerp(b, (s - L[i]) / (L[i + 1] - L[i])) + V((-d.y, d.x, 0)) * side, h


def crew(Z, k, s, clip='Rower_Row', frame=1, side=0, wave=True, chest=False, wf=1, level=FULL):
    p, h = river(s, side); g = ground(Z, p.x, p.y); swim = g < level - .2; M = T(p.x, p.y, level + LIFT if swim else g) @ Rz(h) @ Matrix.Rotation(radians(NOSE if swim else 0), 4, 'Y'); put(['Regatta boat %d afloat' % k], M)
    put(['Rower', 'Rower oars', 'Rower hat %d' % k], M @ Matrix.Translation(SEAT) @ Rz(-pi / 2), clip, frame)
    if wave and swim: put(['Boat wave ramp', 'Boat wave foam'], T(p.x, p.y, level) @ Rz(h) @ T(-2.1, 0, 0), 'Boat_Wave', wf)
    return M


def hide_fleet():
    for o in bpy.context.scene.objects:
        if o.name.startswith('Regatta boat') and 'afloat' not in o.name: o.hide_render = True


def signs():
    O = bpy.data.objects; m = {n: O[n].matrix_world.copy() for n in ('Sign • next drop', 'Regatta start', 'Regatta stand')}
    O['Sign • next drop'].hide_render = True; put(['Sign • next drop today'], m['Sign • next drop']); put(['Regatta start • now'], m['Regatta start']); put(['Regatta stand • today', 'Regatta flag • now'], m['Regatta stand'])


CROWD = ART + '/surfers/crowd-desert/surfer-desert.blend'
def surfer(who, x, y, z, deg, clip, frame, lod=1): put(['surfer-%s_LOD%d' % (who, lod)], T(x, y, z) @ Rz(radians(deg)), clip, frame, CROWD)


if __name__ == '__main__':
    view = sys.argv[1]; pct = int(sys.argv[2]) if len(sys.argv) > 2 else 40; spp = int(sys.argv[3]) if len(sys.argv) > 3 else 12
    s = open_map(); Z = heights(); hide_fleet(); r = random.Random(3); drop = bpy.data.objects['The Drip • drop']; names = ['bo', 'coco', 'finn', 'june', 'kip', 'luna']
    if view != 'landing': flood(Z); float_up(Z); signs()
    if view == 'chase':                                                 # the driver behind a boat, just before the start
        a = 424; p, h = river(a, -1.9); seat(s, Z, p.x, p.y, degrees(h) + 3, 1.3, FULL)
        crew(Z, 2, a + 15, 'Rower_Row', 12, 1.1, wf=9); crew(Z, 5, a + 62, 'Rower_Cheer', 12, 2.5, wf=20); crew(Z, 6, a + 98, 'Rower_Row', 30, -1, wf=20)
    if view == 'start':                                                 # from beside the arch
        for k, d, c, f, q in ((4, 6, 'Rower_Row', 14, 2.8), (3, -9, 'Rower_Cheer', 12, -2.6), (8, -44, 'Rower_Row', 30, -1.5)): crew(Z, k, 484 + d, c, f, q, wf=f)
        p, h = river(505, -7.5); q, _ = river(480, .6); look(s, (p.x, p.y, FULL + 3.1), (q.x, q.y, FULL + 3.4), 24)
    if view == 'slurp':
        drop.hide_render = True; x, y = drop.location.x, drop.location.y; k = J['slurp']; put(['Slurp water', 'Slurp foam'], T(x, y, FULL) @ Matrix.Diagonal((1, 1, (drop.location.z + 6.2 - FULL) / k['height'], 1)), 'Slurp_Loop', 9); seat(s, Z, 54, -118, 62, 4.2, FULL)
    if view == 'landing':
        x, y = drop.location.x, drop.location.y; drop.hide_render = True; n = V((ground(Z, x - 4, y) - ground(Z, x + 4, y), ground(Z, x, y - 4) - ground(Z, x, y + 4), 8.)); put(['Drop crown water'], T(x, y, ground(Z, x, y) + .3) @ n.to_track_quat('Z', 'Y').to_matrix().to_4x4(), 'Drop_Crown', 12); signs(); look(s, (90, -103, 6.8), (78, -81, 6.4), 25)
        for q in J['springs'][:6]: put(['Sand spring water', 'Sand spring sand'], T(q[0], q[1], ground(Z, *q)), 'Sand_Spring', r.randrange(1, 30))
    if view == 'crossing':                                              # a boat goes through the surfers on a road
        a = J['crossings'][0]['river']; p, h = river(a); d = V((cos(h), sin(h), 0)); n = V((-d.y, d.x, 0)); crew(Z, 7, a - 1, 'Rower_Cheer', 14, 0, wf=9)
        for i in range(9):
            q = p + d * r.uniform(3.2, 6.5) + n * (i - 4) * 1.35; up = r.uniform(.6, 3.2); surfer(names[i % 6], q.x, q.y, FULL + up, r.uniform(0, 360), 'Wipeout_' + 'ABC'[i % 3], r.randrange(8, 16))
        for i in range(16):
            q = p + n * (1 if i % 2 else -1) * r.uniform(7, 15) + d * r.uniform(-4, 9); g = ground(Z, q.x, q.y); surfer(names[i % 6], q.x, q.y, max(g, FULL - .75), degrees(atan2((p - q).y, (p - q).x)) + 90 + r.uniform(-20, 20), 'Cheer' if i % 3 else 'Idle', r.randrange(1, 40))
        c = p + d * 15 + n * 8.5; look(s, (c.x, c.y, FULL + 3.6), (p.x + d.x * 1.5, p.y + d.y * 1.5, FULL + 1.5), 27)
    shoot(s, view, pct, spp)
