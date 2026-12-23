# The loop is closed: black iron, butter, and surfers who sat down in the wrong place. The buggy leaves over the handle
# PLACE 1 230
PAN = ROOT_E + '/frying-pan.blend'
W = weapon('fire-trail'); surfers([('Surfer_HotFeet', f) for f in (1, 4, 7, 10)], big=(1, 15)); p, d, n = road(PL[0], PL[1])
# her own clip, on the mixed crowd
with D.libraries.load(ROOT_E + '/surfer-sizzle.blend') as (a_, b_): b_.actions = ['Surfer_Sizzle']
SZ = b_.actions[0]; c_, o_ = bring(ART + '/surfers/crowd/surfer-crowd.blend', lambda q: q.endswith('_LOD0') or 'LOD' not in q); arm = next(x for x in o_ if x.type == 'ARMATURE'); arm.animation_data_create(); HOP = {}
for i, f in enumerate((1, 6, 9, 12, 15, 18, 20, 23)):
    for q in arm.pose.bones: q.matrix_basis = I4.copy()
    arm.animation_data.action = SZ; arm.animation_data.action_slot = SZ.slots[0]; S.frame_set(f); arm.pose.bones['board'].scale = (.0001,) * 3; bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get()
    for l in LOOKS: HOP[i, l] = [D.meshes.new_from_object(next(x for x in o_ if x.name.startswith('surfer-%s_LOD0' % l)).evaluated_get(dg), depsgraph=dg)]
drop(c_)

RL = 8.2; RP = RL - 1.7; C = on(p + d * 6 - n * .2)                # radius of the drawn loop, and of the pan inside it
ha = yaw(d) + 58                                                  # where the handle points: over the place where the loop was closed
rim = [on(C + V((cos(tau * i / 16), sin(tau * i / 16), 0)) * RP) for i in range(16)]; C.z = max(q.z for q in rim + [on(C)]) - .10
G_ = sum((V(((q.x - C.x) * (q.z - C.z), (q.y - C.y) * (q.z - C.z), 0)) for q in rim), V((0, 0, 0))) / (8 * RP * RP); G_ *= .55; C.z = sum(q.z for q in rim) / 16 + .20
TL = Z.rotation_difference(V((-G_.x, -G_.y, 1)).normalized()).to_matrix().to_4x4()
PM = Matrix.Translation(C) @ TL @ T(r=(0, 0, ha))
put(evolved(PAN, 'Pan_Mesh', 'Pan_Size', round(1 + (RP - 4) / .5)), PM)
cam = on(p + d * 24.5 + n * 4.6, 7.0); inside = lambda x, y, z=.22: PM @ V((x, y, z))
def face(q, extra=0): return Matrix.Translation(q) @ T(r=(0, 0, yaw(cam - q) + extra))
back = (PM.inverted().to_3x3() @ (C - cam)); back.z = 0; back.normalize(); side = V((-back.y, back.x, 0))
put(evolved(PAN, 'Butter_Mesh', 'Butter_Rest', 9), face(inside(*(back * -.5 + side * 1.1).xy, .28), 10) @ T(s=1.05))
SP = [evolved(PAN, 'Sizzle_Mesh', 'Sizzle_Loop', f) for f in (3, 8, 13, 19)]
for i, (u, v) in enumerate(((-2.6, -2.4), (.3, -3.4), (2.9, -1.6), (-3.2, .4), (-1.2, 1.6), (1.4, 3.0), (3.2, 1.4), (-2.0, 3.0))): put(SP[i % 4], PM @ T((*(back * v + side * u).xy, .28), (0, 0, 70 * i), .9))
for i, (u, v) in enumerate(((-2.7, -1.0), (-.9, -2.9), (2.6, -2.9), (3.6, .2), (-3.5, 1.9), (-.9, .9), (-1.4, 3.6), (1.5, 2.4), (3.0, 3.0), (-3.9, -.2), (-2.0, -4.2), (-2.2, 2.6), (.4, 3.9), (4.1, -1.2))):
    put(HOP[(1, 3, 0, 4, 5, 2, 3, 7, 2, 0, 5, 1, 4, 6)[i], LOOKS[(0, 1, 2, 3, 4, 5, 1, 0, 3, 4, 5, 2, 3, 1)[i]]], face(inside(*(back * v + side * u).xy, .30), U(-28, 28)))
# the loop of fire around it, in the blue of level 5
TB = still([W['Trail_Blue']], None, 1, W['Trail']); rg = W['Flame_Rig']; FM = [still([W['Flame_Blue'], rg], 'Flame_Dance', f, rg) for f in (1, 5, 9, 14, 18, 22)]; N = 26
for i in range(N):
    a = tau * i / N; q = on(C + V((cos(a), sin(a), 0)) * (RL + .3), .03); put(TB, Matrix.Translation(q) @ tilt(q.x, q.y) @ T(r=(0, 0, degrees(a)), s=(.80, 1.06, 1)))
    if i % 2 == 0: q = on(C + V((cos(a), sin(a), 0)) * (RL + .9 + .3 * (i % 3)), .03); put(FM[i // 2 % 6], face(q, U(-18, 18)) @ T(s=.95 + .1 * (i % 3)))
# the buggy has just left over the handle
h = TL.to_3x3() @ V((sin(radians(ha)), -cos(radians(ha)), 0)); bp = C + d * 12.0 - n * 5.6; buggy(bp, yaw(d) + 16, -3, 2, [(piece(W['HotSauce'], 'Sauce_Slap', 6), spot(SPOTS_['HotSauce'][0]))], z=.05)
free = lambda q: (q - C).xy.length > RL + 2.6 and (q - bp).xy.length > 3.6
crowd(p - d * 13, -d, 60, 6.5, 11, keep=free, look=tuple(p), bigs=.07)
camera(cam, on(p + d * 9.0 - n * 2.5, .7), 24); render()
