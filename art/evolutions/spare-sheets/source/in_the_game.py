# The ghost car has scared a few surfers. Each of them got a sheet like the ghost's, and now they do the scaring
# PLACE 2 262
W = weapon('ghost-cars')
surfers([('Surfer_Spooked', f) for f in (1, 8, 11, 20, 25)] + [('Surfer_Dropped', f) for f in (1, 7)], big=(1, 15))
breakers([('Breaker_CantSeeMe', 3), ('Breaker_CantSeeMe', 22)])
_, mine = bring(HOME + '/spare-sheets.blend', lambda n: '_LOD' not in n and n not in ('Key', 'Rim', 'Fill'))
_.hide_render = True
SP = {o.name.split('.')[0]: o for o in mine}
with D.libraries.load(HOME + '/spare-sheets.blend') as (a, b): b.materials = [n for n in a.materials if n.startswith('M_SpareSheets')]
CLOTH = {m.name.split('.')[0].split('_')[-1]: m for m in b.materials}


def under_the_sheet(clips):
    """the crowd's surfers in the clips that go with the sheet"""
    c, o = bring(ART + '/surfers/crowd/surfer-crowd.blend', lambda n: 'LOD' not in n or n.endswith('_LOD0'))
    arm = next(x for x in o if x.type == 'ARMATURE')
    with D.libraries.load(HOME + '/surfer-spare.blend') as (a, b): b.actions = list(a.actions)
    acts = {x.name.split('.')[0]: x for x in b.actions}
    r = {}
    if not arm.animation_data: arm.animation_data_create()
    for look, k, f in clips:
        x = next(x for x in o if x.name.startswith('surfer-%s_LOD0' % look))
        x.hide_render = x.hide_viewport = False
        x.hide_set(False)
        for q in arm.pose.bones: q.matrix_basis = I4.copy()
        arm.animation_data.action = acts[k]
        arm.animation_data.action_slot = acts[k].slots[0]
        S.frame_set(f)
        arm.pose.bones['board'].scale = (.0001,) * 3
        bpy.context.view_layer.update()
        r[look, k, f] = D.meshes.new_from_object(x.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    drop(c)
    return r


p, d, n = road(PL[0], PL[1])
cam = on(p + d * 9.4 - n * .2, 3.1)
bp = p + d * 3.6 - n * 2.5
ba = yaw(-d) + 10
IR = piece(W['IroningBoard'], 'Ironing_Loop', 34) + piece(SP['SheetStack'], 'Ironing_Loop', 34)
BM = buggy(bp, ba, 0, -2, [(IR, spot(SPOTS_['IroningBoard'][0]))])
# the big ghost, as at level 5
with D.libraries.load(ART + '/hero-buggy/buggy.blend') as (a, b): b.objects = [x for x in a.objects if x.startswith('Wheel_')]
for x in b.objects: ACT.objects.link(x)
bpy.context.view_layer.update()
WH = [(x.data, x.matrix_world.copy()) for x in b.objects]
for x in b.objects: x.hide_render = True
G = p - d * 7.4 + n * .2
GM = Matrix.Translation(on(G, .10)) @ tilt(G.x, G.y) @ T(r=(0, 0, yaw(d) + 16))
put(piece(W['Ghost_Buggy'], 'Ghost_Boo', 6), GM)
for m, L in WH: put([m], GM @ L)
# the new ones: place, turn from the camera, look, clip, frame, sheet
NEW = [(p + d * 3.6 + n * 1.6, -38, 'luna', 'Spare_Boo', 7, 'Roses'),
       (p + d * .4 + n * .3, 62, 'finn', 'Spare_Run', 4, 'Picnic'),
       (p - d * 1.9 - n * 2.6, 40, 'coco', 'Spare_Run', 10, 'White'),
       (p + d * .5 - n * .95, -8, 'june', 'Spare_Catch', 9, 'White')]
SURFER = under_the_sheet([g[2:5] for g in NEW])
for q, a_, look, k, f, cloth in NEW:
    q = on(q)
    M = Matrix.Translation(q) @ T(r=(0, 0, yaw(cam - q) + a_))
    ms = piece(SP['SpareGhost'], k, f)
    for m in ms:
        for i, s in enumerate(m.materials):
            if s.name.startswith('M_SpareSheets_White'): m.materials[i] = CLOTH[cloth]
    put(ms + [SURFER[look, k, f]], M)
# what the last one left behind
q = on(p + d * 4.2 - n * .1)
put(piece(SP['FlipFlops']), Matrix.Translation(q) @ T(r=(0, 0, yaw(cam - q) - 20)))
q = on(NEW[0][0], 2.72)
put([m for m in piece(W['Boo'], 'Boo_Pop', 5) if 'Word' in m.name], Matrix.Translation(q - n * .1 + d * .2) @ T(r=(0, 0, yaw(cam - q)), s=.36))
free = lambda q: (q - G).xy.length > 3.2 and (q - bp).xy.length > 3.2
for q, k, f, r in ((p + d * 3.0 + n * 3.7, 'Surfer_Spooked', 11, 25), (p + d * 2.2 + n * 5.0, 'Surfer_Spooked', 1, 30), (p - d * 3.2 + n * 1.2, 'Surfer_Spooked', 25, -15),
                   (p + d * 1.2 - n * 6.4, 'Surfer_Spooked', 20, 20), (p - d * 4.6 + n * 3.6, 'Surfer_Spooked', 8, 10)):
    q = on(q)
    put(ACTS[k, f], Matrix.Translation(q) @ T(r=(0, 0, yaw(cam - q) + r)))
q = on(p + d * .2 + n * 7.0)
put(ACTS['Breaker_CantSeeMe', 22], Matrix.Translation(q) @ T(r=(0, 0, yaw(cam - q) + 15)))
crowd(p - d * 11, -d, 40, 8, 13, keep=free, look=tuple(p), bigs=.07)
camera(cam, on(p + d * .8 + n * .1, 1.35), 25)
render()
