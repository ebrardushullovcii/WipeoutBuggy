"""Pictures and film. blender -b -P shots.py -- lineup|driver|top|film [percent] [samples] [first frame] [last frame]
Borrows the beach stage, coast map helpers and buggy from ../../bosses/source without changing them."""
import sys, os
HERE = os.path.dirname(os.path.abspath(__file__)); BOSS = os.path.abspath(os.path.join(HERE, '../../../bosses/source')); a_ = sys.argv[sys.argv.index('--') + 1:]; NAME = a_[0]; PCT_ = int(a_[1]) if len(a_) > 1 else 40; SPP_ = int(a_[2]) if len(a_) > 2 else 12
sys.path.insert(0, HERE); import stage as st; sys.path.remove(HERE); sys.path.insert(0, BOSS)
sys.argv = sys.argv[:sys.argv.index('--') + 1] + ['lineup' if NAME == 'lineup' else 'crowd', str(PCT_), str(SPP_), 'work']
t = open(os.path.join(BOSS, 'shots.py'), encoding='utf8').read(); t = t[:t.index("exec(open(os.path.join(ROOT, 'source', 'scenes.py'))")].replace("COAST = NAME in ('van', 'giant')", "COAST = NAME != 'lineup'").replace('import anim\n', 'import anim\nROOT = st.ROOT; gpu = st.gpu\n', 1).replace("sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))\n", '', 1)
MAP = os.path.join(os.path.dirname(HERE), 'work', 'map.blend')      # a frozen copy, so the map can change while a film renders
if os.path.exists(MAP): t = t.replace("ART + ('/map-coast/map-coast.blend' if COAST else '/hero-buggy/buggy.blend')", "(%r if COAST else ART + '/hero-buggy/buggy.blend')" % MAP)
exec(compile(t, 'boss shots', 'exec')); NAME = a_[0]; arm, O = st.load(); [setattr(o, 'hide_viewport', True) for o in O.values()]; LOOKS = st.LOOKS; FULL = PCT_ >= 100; DEST = st.ROOT + ('/renders/' if FULL else '/work/')
CACHE = {}
def frozen(look, lod, clip, f):
    k = (look, lod, clip, f)
    if k not in CACHE: CACHE[k] = st.skinned(arm, O[look, lod], clip, f)
    return CACHE[k]
def final(path, loc, tgt, lens, size, exposure=None):
    st.aim(loc, tgt, lens); st.gpu(S, SPP_)
    if exposure is not None: S.view_settings.exposure = exposure
    w, h = size; st.shoot(path, (w * PCT_ // 100, h * PCT_ // 100))
def lod_for(d): return 0 if d < 12 else 1 if d < 30 else 2 if d < 60 else 3


if NAME == 'lineup':
    D.collections['HERO BUGGY'].hide_render = True
    for i, (k, f, turn) in enumerate(zip(('june', 'finn', 'coco', 'kip', 'bo', 'luna'), (12, 1, 30, 1, 44, 20), (.1, .06, .02, -.02, -.06, -.1))): st.put(frozen(k, 0, 'Idle', f), ((i - 2.5) * 1.78 - .15, .25 * abs(i - 2.5) - .4, 0), turn)
    final(DEST + 'lineup.png', (0, -15.5, 1.75), (.12, 0, 1.12), 49.5, (1600, 620), -.2)
else:
    r = random.Random(11); K, I0 = 1, 251; q = line(K); p, ang, d, n = at(K, I0); prune(p, 110); go = face_(ang); N = 108; spots = []
    for i in range(N):      # a loose stream, denser in the middle of the road
        for _ in range(80):
            u, v = r.gauss(0, 2.5), r.uniform(0, 44)
            if abs(u) < 5.2 and all((u - a) ** 2 + ((v - b) * .8) ** 2 > 1.25 ** 2 for a, b, *_ in spots): break
        spots.append((u, v, r.uniform(0, 18), r.uniform(-.12, .12)))
    spots.sort(key=lambda s: s[1]); who = []      # each new surfer skips the looks of the 4 nearest ones already there, then takes the rarest left
    for i, (u, v, *_) in enumerate(spots):
        near = sorted(range(i), key=lambda j: (spots[j][0] - u) ** 2 + (spots[j][1] - v) ** 2)[:4]; left = [k for k in LOOKS if k not in {who[j] for j in near}]; r.shuffle(left); who.append(min(left, key=who.count))
    def road(s):            # s metres back along the road from p
        c, left = p.copy(), s; j = I0
        while left > 0 and j > 1:
            e = (q[j] - q[j - 1]); e.z = 0; L = e.length
            if L >= left: x = q[j] - e * (left / L); break
            left -= L; j -= 1; x = q[j]
        else: x = q[I0] + d * -s
        f = (q[min(j + 6, len(q) - 1)] - q[max(j - 6, 0)]); f.z = 0; f.normalize(); return x, f
    def place(i, shift): u, v, ph, tw = spots[i]; x, f = road(v - shift) if v - shift > 0 else (p + d * (shift - v), d); side = V((f.y, -f.x, 0)); w = x + side * u; return on(w.x, w.y), math.atan2(f.y, f.x) + pi / 2 + tw
    if NAME in ('driver', 'chase', 'top'):
        j, a2, d2, n2 = at(K, I0 + 15, .2); tg = road(16)[0] - j; tg.z = 0; tg.normalize(); a2 = math.atan2(-tg.y, -tg.x); car = buggy(j, face_(a2 + pi)); back = on(*(j - tg * 1.6).xy); fr = on(*(j + tg * 1.6).xy); pitch = -math.atan2(fr.z - back.z, 3.2); car.rotation_euler = (Matrix.Rotation(face_(a2 + pi), 3, 'Z') @ Matrix.Rotation(pitch, 3, 'X')).to_euler(); bpy.context.view_layer.update()
        nana = [o for o in _car[0].objects if o.name.startswith('Nana seated')]; pts = [v.co for o in nana for v in o.data.vertices]; top = max(c.z for c in pts); head = [c for c in pts if c.z > top - .42]; eye = V((0, sum(c.y for c in head) / len(head), top - .16)); [o.__setattr__('hide_render', NAME == 'driver') for o in nana]; print('EYE', eye, top, len(nana), flush=True)
        cam = car.matrix_world @ (eye if NAME == 'driver' else V((.5, 7.4, 3.7))); look = on(*road(16)[0].xy, 1.0 if NAME == 'driver' else -.3)
        for i in range(N): w, g = place(i, 0); D_ = (w - cam).length; st.put(frozen(who[i], lod_for(D_) if NAME != 'top' else 2, 'Run', 1 + int(spots[i][2]) % 18), w, g)
        if NAME == 'driver': final(DEST + 'driver.png', cam, look, 21, (1600, 900))
        elif NAME == 'chase': final(DEST + 'chase.png', cam, look, 27, (1600, 900))
        else: c = p - d * 20; final(DEST + 'top.png', on(c.x, c.y, 62), c + V((0, .01, 0)), 40, (1600, 1000))
    if NAME in ('plate', 'film'):      # low camera, the stream runs at it and past it. The still island is rendered once as the plate
        cam0 = p + d * 7.5; eye = on(cam0.x, cam0.y, 1.35); st.aim(eye, on(*(p - d * 9).xy, 1.55), 26); size = (1280 * PCT_ // 100, 720 * PCT_ // 100); OUT_ = st.ROOT + '/work/film'; os.makedirs(OUT_, exist_ok=True); st.gpu(S, SPP_)
        if NAME == 'plate': st.shoot(st.ROOT + '/work/plate.png', size)
    if NAME == 'film':
        F0, F1 = int(a_[3]), int(a_[4]); line_ = [road(s_)[0].xy for s_ in range(0, 52, 3)] + [(p + d * s_).xy for s_ in (3, 6, 9)]; keep = {G} | set(O.values()) | {arm}; bpy.context.view_layer.update()
        for o in S.objects:      # things beside the road hide the crowd behind them, everything else is only on the plate
            if o.type == 'MESH' and o not in keep and not o.name.startswith('S') or o.type == 'EMPTY':
                if min((o.matrix_world.translation.xy - l_).length for l_ in line_) < 9 and max(o.dimensions) < 30: o.is_holdout = True; keep.add(o)
        gone = [o for o in D.objects if o.type in ('MESH', 'EMPTY', 'CURVE', 'FONT') and o not in keep]; D.batch_remove(gone); G.is_shadow_catcher = True; print('KEPT', len(keep), 'REMOVED', len(gone), flush=True)
        S.render.film_transparent = True; S.render.use_persistent_data = True; S.render.image_settings.color_mode = 'RGBA'; obs = [st.put(frozen(who[i], 2, 'Run', 1), (0, 0, 0)) for i in range(N)]
        for t_ in range(F0, F1 + 1):
            if os.path.exists(OUT_ + '/%04d.png' % t_): continue      # carry on where an earlier try stopped
            shift = 4 * t_ / 30 - 5
            for i, o in enumerate(obs):
                w, g = place(i, shift); o.location = w; o.rotation_euler = (0, 0, g); o.data = frozen(who[i], min(2, lod_for((w - eye).length)), 'Run', 1 + int(spots[i][2] + t_) % 18); o.hide_render = (w - eye).dot(d) > -.6
            st.shoot(OUT_ + '/%04d.png' % t_, size)
