# The whole show as a film: arrival, a dignified walk, BOO-HOO and the burst. Run by shot.py, frames into work/film, see README. STEP=2 is 15 pictures a second
GU = ROOT_ + '/grown-up.blend'; GA = AR + '/super-weapons/ghost-army.blend'; SW = ROOT_ + '/surfer-swaddled.blend'; STEP = int(os.getenv('STEP', '2')); ONLY = [int(a) for a in os.getenv('ONLY', '').split(',') if a]
stretch(3, 450, back=13.0, side=3.2, up=7.6, look=(16, .5, 5.0)); q = random.Random(4); PARTS_ = [('GrownUp_Appear', 36), ('GrownUp_March', 36), ('GrownUp_BooHoo', 54), ('GrownUp_Burst', 40)]; TOTAL = sum(n for _, n in PARTS_); HIT = 36 + 36 + 13
p = road(27, .8)[0]; d = CAM - p; d.z = 0; M = lay(p, Matrix.Rotation(radians(9), 3, 'Z') @ d, 5); ahead = -(M.to_3x3() @ V((0, 1, 0)))
night = place(still(GA, 'NightShift_Mesh', 'NightShift_Rock', 1), CM @ Matrix.Translation((0, .30, 2.18)) @ Matrix.Rotation(pi, 4, 'Z')); body = [(n, place(still(GU, n, 'GrownUp_March', 1), M)) for n in ('Quilt', 'Faces', 'GrownUp_Prams')]
spot = p + n2 * 12.8 + Z * -1.4 + (CAM - p).normalized() * 2; import bmesh; _w = {}
def word(f):
    if f not in _w:
        me = still(GA, 'BooHoo_Mesh', 'BooHoo_Pop', f).copy(); bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.delete(bm, geom=[v for v in bm.verts if v.co.z < 5], context='VERTS'); bm.to_mesh(me); bm.free(); _w[f] = me
    return _w[f]
words = place(word(6), facing(spot, CAM) @ Matrix.Scale(1.35, 4))
# the crowd really runs, and whoever is near him at the BOO becomes a baby
kids = []; used = []
for _ in range(4000):
    if len(kids) >= 85: break
    m = 14 + 44 * q.random(); s_ = q.uniform(-1, 1) * (6.4 + .16 * m)
    if any(math.hypot(m - a, s_ - b) < 1.5 for a, b in used): continue
    used.append((m, s_)); w, an = road(m, s_); kids.append(dict(m=m, s=s_, l=deal(w, q), ph=q.randrange(12) * 2, v=q.uniform(2.2, 3.0), wrap=q.randrange(6) + 1, lie=q.random() < .3, yaw=q.uniform(-.5, .5), late=q.randrange(10)))
for k in kids: k['o'] = place(look(k['l'], 'Run', 1, 1), Matrix()); k['x'] = place(still(SW, 'Extra_Swaddle_%d_LOD1' % k['wrap'], 'Surfer_SwaddleHop', 1), Matrix())
def at_frame(f):        # f counts from 0
    t = f
    for name_, n in PARTS_:
        if t < n or name_ == 'GrownUp_Burst': break
        t -= n
    for n_, o in body: o.data = still(GU, n_, name_, t + 1)
    crying = name_ in ('GrownUp_BooHoo', 'GrownUp_Burst'); night.data = still(GA, 'NightShift_Mesh', *(('NightShift_Panic', 1 + t % 18) if crying else ('NightShift_Rock', 1 + f % 72))); words.data = word(1 + int(t * 21 / 54)) if name_ == 'GrownUp_BooHoo' else word(1)
    for k in kids:
        run = min(f, HIT + k['late']) if k.get('hit') else f; m = k['m'] - k['v'] * run / 30; w, an = road(m, k['s']); h = face_(an) + k['yaw'] * .4
        if k.get('hit') is None and f >= HIT: k['hit'] = (w - p).length < 21; run = min(run, HIT + k['late'])
        near = (w - CAM).length
        if k.get('hit') and f >= HIT + k['late']:
            g = f - HIT - k['late']; c = 'Surfer_SwaddleRock' if k['lie'] else 'Surfer_SwaddleHop'; fr = 1 + (g + k['ph']) % (36 if k['lie'] else 16); fr -= (fr - 1) % 2; X_ = Matrix.Translation(w + Z * 1.6 * max(0, math.sin(min(1, g / 14) * pi))) @ Matrix.Rotation(h + k['yaw'] + (1.4 if k['lie'] else 0) + (1 - min(1, g / 14)) * 2 * pi, 4, 'Z')
            k['o'].data = look(k['l'], c, fr, 0 if near < 20 else 1, False); k['x'].data = still(SW, 'Extra_Swaddle_%d' % k['wrap'] + ('' if near < 24 else '_LOD1'), c, fr); k['o'].matrix_world = k['x'].matrix_world = X_; k['x'].hide_render = False
        else: k['o'].data = look(k['l'], 'Run', 1 + (f - f % 2 + k['ph']) % 24, 0 if near < 16 else 1 if near < 36 else 2); k['o'].matrix_world = Matrix.Translation(w) @ Matrix.Rotation(h, 4, 'Z'); k['x'].hide_render = True
gpu(S, SP); S.cycles.use_denoising = True; S.cycles.denoiser = 'OPENIMAGEDENOISE'; S.cycles.max_bounces = 3; S.cycles.use_adaptive_sampling = True; S.render.use_persistent_data = True; S.render.resolution_x, S.render.resolution_y, S.render.resolution_percentage = 1600, 900, PC; S.render.image_settings.file_format = 'JPEG'; S.render.image_settings.quality = 93
c = D.objects.new('Film', D.cameras.new('Film')); S.collection.objects.link(c); c.location = CAM; c.rotation_euler = (TGT - CAM).to_track_quat('-Z', 'Y').to_euler(); c.data.lens = 24; c.data.clip_end = 1600; S.camera = c; S.view_settings.exposure = -.32; OUT_ = ROOT_ + '/work/film'; os.makedirs(OUT_, exist_ok=True)
for i, f in enumerate(range(0, TOTAL, STEP)):
    at_frame(f)
    if ONLY and i not in ONLY: continue
    S.render.filepath = OUT_ + '/%03d.jpg' % i; render(); print('OUT frame', i, '%.0f s' % (time.time() - T0), flush=True)
