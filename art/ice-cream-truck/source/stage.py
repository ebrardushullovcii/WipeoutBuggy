# Beach stage pictures, run by shots.py. Same set and light as the buggy's own pictures.
car = D.collections['HERO BUGGY']; car.hide_render = True; stage = D.objects['Shoreline • turntable']
RZ = lambda d: Matrix.Rotation(radians(d), 4, 'Z')


def degrees_(x, y): return math.degrees(math.atan2(-y, -x)) + 90         # turns a surfer at x, y towards the truck


def face(loc, k=1.35): stage.rotation_euler.z = math.atan2(loc[0], -loc[1]); stage.scale = (k, k, k)


if NAME == 'hero':
    truck(who='dj-coconut', steer=-16, number=37); L = (5.2, -8.3, 3.0); car.hide_render = True; camera(L, (.05, .1, 1.30), 57, 8, 7.8); face(L)
elif NAME == 'driver':
    # out of the driver's own eyes: over the hood and the cherry, at surfers who have heard the music
    truck(who=None, at=1.42); L = C + V((-.296, -.16, 1.60)); camera(L, (-.05, -7, .55), 21); stage.rotation_euler.z = pi; stage.scale = (1.6,) * 3
    o, acts = bring(ART + '/surfers/crowd/surfer-crowd.blend', lambda n: n.endswith('_LOD0') or not n.startswith('surfer-'), acts=('Run',)); arm = next(x for x in o if x.type == 'ARMATURE'); arm.animation_data_create(); arm.animation_data.use_nla = False; ac = next(x for x in acts if x.name.split('.')[0] == 'Run'); arm.animation_data.action = ac; arm.animation_data.action_slot = ac.slots[0]; P_ = {}
    for f in (1, 6, 11):
        S.frame_set(f)
        for x in o:
            if x.type == 'MESH' and '_LOD0' in x.name: x.hide_render = False; P_[x.name.split('-')[1].split('_')[0], f] = freeze([x], arm.matrix_world.inverted())
    D.batch_remove(o); keys = ('june', 'finn', 'coco', 'bo', 'luna', 'kip')
    for i, (x, y) in enumerate(((-.9, -5.6), (1.5, -5.4), (.3, -6.7), (-2.5, -6.5), (2.7, -6.9), (-1.2, -8.0), (1.4, -8.3), (3.9, -8.2), (-3.6, -8.4), (.1, -9.4))): put(P_[keys[i % 6], (1, 6, 11)[i % 3]], Matrix.Translation((x, y, 0)) @ RZ(degrees_(x, y)))
elif NAME == 'side': truck(); L = (12.0, 0, 2.2); camera(L, (0, .1, 1.35), 62, 8); face(L)
elif NAME == 'face': truck(who='sir-floats', at=None, steer=12); L = (-2.2, -6.2, 2.1); camera(L, (0, -1.2, 1.30), 52, 6, 4.8); face(L)
elif NAME == 'back': truck(who='lucky-lou', number=37); L = (0, 9.4, 4.7); camera(L, (0, .4, 1.32), 52, 8); face(L)
elif NAME == 'organ': truck(who='tina-torque', at=3.62, number=99); L = (-2.7, 6.2, 3.15); camera(L, (0, 1.95, 1.72), 52, 6, 4.9); face(L)
elif NAME.startswith('driver:'): truck(who=NAME[7:], frame=13, at=None, steer=-10); L = (-1.9, -4.6, 2.65); camera(L, (-.10, .42, 1.66), 60, 5, 4.9); face(L)
elif NAME.startswith('weapons'):
    truck(parts=['Speakers', 'WaveTaps', 'WhaleSignal', 'Mortar', 'Octopus', 'Rex'], at=None); L = (-5.0, 7.6, 4.8) if 'back' in NAME else (5.4, -8.2, 4.2); camera(L, (0, .1, 1.7), 47); face(L)
render()
