"""Four towers in the middle of the crowds, on the beat. Run by stage.py. VIEW=driver takes the game's own camera, 6.6 m back and 2.9 m up."""
WS = HOME + '/wall-of-sound.blend'
MW = AR + '/more-weapons/loud-speakers.blend'
DRIVER = os.getenv('VIEW') == 'driver'


def piece(f, mesh, clip=None, frame=1):
    """still(), for pieces that hang on a part with a place of its own"""
    me = still(f, mesh, clip, frame); o = lib(f)[mesh]; top = o
    if me.name.startswith('put '): return me
    while top.parent: top = top.parent
    a_ = o.find_armature()
    if a_:
        for t_ in a_.animation_data.nla_tracks: t_.mute = t_.name != clip
    else:
        for q_ in (o, *([o.parent] if o.parent else [])):
            if q_.animation_data:
                for t_ in q_.animation_data.nla_tracks: t_.mute = t_.name != clip
    LAB.frame_set(frame); dg = LAB.view_layers[0].depsgraph; w = lambda x: x.evaluated_get(dg).matrix_world
    me.transform((w(top).inverted() @ w(o)) @ (top.matrix_world.inverted() @ o.matrix_world).inverted()); me.name = 'put ' + me.name
    return me

if DRIVER: stretch(3, 430, back=6.6, side=0, up=2.9, look=(12, 0, 2.1))
else: stretch(3, 430, back=9.4, side=2.8, up=5.6, look=(12, .2, 2.7))
SPOT = CM @ Matrix.Translation((.89, -.10, 2.0))
for n in ('Speakers_Box', 'Speakers_Front', 'Speakers_Cone', 'Speakers_Knob', 'Speakers_Bass', 'Speakers_RoofArms'): place(piece(MW, n, 'Speakers_Beat', 7), SPOT)
look('kip', 'Run', 1)
for file in ('surfer-hop', 'breaker-hop'):
    with D.libraries.load(HOME + '/%s.blend' % file) as (x, y): y.actions = x.actions
    for a_ in y.actions: _ac[a_.name.split('.')[0]] = a_
q = random.Random(5)
FRAME = 9                                                # just after the hit: cones out, everybody on the way up
TOWERS = [(9.0, -5.0, 'A', FRAME, 12), (11.5, 5.4, 'B', FRAME + 24, -14), (23, -5.4, 'B', FRAME, 10), (26, 4.2, 'A', FRAME + 24, -10)]
HERO, HOLES, BASE, taken = [], [], [], []
# the ground in front of each tower stays free in the picture
for m, s_, kind, f, yaw in TOWERS:
    p = road(m, s_)[0]
    place(still(WS, 'SpeakerTower_%s_Mesh' % kind, 'Tower_%s_Beat' % kind, f), facing(p, CAM, yaw=yaw))
    HERO += [(p + Z * h, 1.5) for h in (1.2, 3.2, 5.2)]; BASE.append(p); HOLES.append((m, s_, 6.6 if m < 20 else 6.0))
    n, tries = 0, 0
    while n < (17 if m < 20 else 13) and tries < 900:    # those near it are in the air
        tries += 1
        w, r_ = q.uniform(0, tau), q.uniform(3.0, 6.2)
        g = on(p.x + cos(w) * r_, p.y + sin(w) * r_)
        if any((g - t).length < 1.15 for t in taken) or hides(g + Z, HERO, .1) or (g - CM.translation).length < 3.4 or (g - CAM).length < 6: continue
        if any((V((g.x, g.y, 0)) - V((h.x, h.y, 0))).length < 2.9 for h in BASE): continue
        taken.append(g); n += 1; d = p - g
        M = Matrix.Translation(g) @ Matrix.Rotation(math.atan2(CAM.y - g.y, CAM.x - g.x) + pi / 2 + q.uniform(-.9, .9), 4, 'Z')
        if n == 6: place(still(HOME + '/breaker-hop.blend', 'Knuckles', 'Breaker_BeatHop', 10), M)
        else: kid(M, 'Surfer_BeatHop', q.choice((7, 9, 11, 13, 16)))
crowd(110, HOLES, HERO, near=8, far=66)
shots([('wall-of-sound-driver' if DRIVER else 'wall-of-sound', CAM, TGT, 22.2 if DRIVER else 26, -.32)])
