# Pictures on the real coast map, run by shots.py. Staging helpers follow more-weapons/source/shot.py.
GR = D.objects['Sunbreak • ground']; k, i = COAST[NAME]; RZ = lambda d: Matrix.Rotation(radians(d), 4, 'Z'); RX = lambda d: Matrix.Rotation(radians(d), 4, 'X'); RY = lambda d: Matrix.Rotation(radians(d), 4, 'Y')


def height(x, y): ok, p, n, f = GR.ray_cast(V((x, y, 90)), V((0, 0, -1))); return p.z if ok else 0
def on(p, dz=0): return V((p[0], p[1], height(p[0], p[1]) + dz))
def tilt(x, y, e=1.4): n = V((height(x - e, y) - height(x + e, y), height(x, y - e) - height(x, y + e), 2 * e)).normalized(); return Z.rotation_difference(n).to_matrix().to_4x4()
def yaw(d): return degrees(atan2(d.y, d.x)) + 90


from math import degrees, atan2
q = [p.co.to_3d() for p in D.objects['SurferPath_0%d' % k].data.splines[0].points]; p0 = q[i]; d = q[min(i + 4, len(q) - 1)] - q[max(i - 4, 0)]; d.z = 0; d.normalize(); n = V((d.y, -d.x, 0))


def actors(path, clips):
    out = []; o, acts = bring(path, lambda s: True, acts=[c for c, _ in clips if c]); arm = next(x for x in o if x.type == 'ARMATURE'); skin = [x for x in o if x.type == 'MESH' and (x.parent == arm or x.find_armature() == arm)] or [x for x in o if x.type == 'MESH']
    for c, f in clips:
        if c:
            ac = next(x for x in acts if x.name.split('.')[0].split(' | ')[0] == c); arm.animation_data.use_nla = False; arm.animation_data.action = ac; arm.animation_data.action_slot = ac.slots[0]
        S.frame_set(f); out.append(freeze(skin, arm.matrix_world.inverted() if c else Matrix()))
    D.batch_remove(o); return out


def crowd(centre, count, wide, long, look, keep, sets, gap=.95):
    pl = []
    for _ in range(count * 14):
        if len(pl) >= count: break
        c = V(centre) + n * U(-1, 1) * wide + d * U(0, 1) * long
        if not keep(c) or any((c - o).xy.length < gap for o in pl): continue
        pl.append(c); s = ran.choice(sets(c)); a = V(look) - c if look else d; put(s, Matrix.Translation(on(c)) @ RZ(yaw(a) + U(-16, 16)))


def cull():
    bpy.context.view_layer.update(); M = S.camera.matrix_world.inverted(); w = 18 / S.camera.data.lens * 1.25; g = []
    for o in D.objects:
        if o.type != 'MESH' or o.hide_render or ACT in o.users_collection or o.name not in S.objects: continue
        c = M @ (sum((o.matrix_world @ V(b) for b in o.bound_box), V()) / 8); r = max(o.dimensions) * .75
        if r < 20 and (c.z > r + 6 or abs(c.x) > w * max(0, -c.z) + r + 5): g.append(o)
    D.batch_remove(g)


KID = ART + '/surfers/surfer.blend'; REACT = ART + '/more-weapons/surfer-actions.blend'
walk = actors(KID, [('', f) for f in (1, 5, 9, 13, 17)])
if NAME == 'chase':
    # the game camera: behind and above, racing at the crowd. The crowd walks along +d, so the truck drives along -d
    M = Matrix.Translation(on(p0)) @ tilt(p0.x, p0.y) @ RZ(yaw(-d)); truck(M, 'nana-nitro', 10, steer=-7, rear=2, lift=(-.04, .06, .05, -.05))
    crowd(p0 - d * 30, 85, 7.5, 20, None, lambda c: True, lambda c: walk)
    camera(on(p0 + d * 9.8, 5.4), p0 - d * 4.2 + Z * 1.1, 32)
if NAME == 'air':
    # nose up, wheels hanging, the weight floating off the bed, HEADS UP on show
    H_ = 3.0; h = yaw(-d); g = on(p0); M = Matrix.Translation(g + Z * H_) @ RZ(h + 14) @ RX(-26) @ RY(8)
    before = set(ACT.objects); truck(M, 'captain-crumbs', 13, lift=(-DN, -DN + .05, -DN, -DN + .04), steer=14, rear=-6, ten=.16, flaps=48, spin=9)
    mine = D.collections.new('only the truck'); [mine.objects.link(o) for o in set(ACT.objects) - before]
    scared = actors(REACT, [('Surfer_Loud', f) for f in (9, 15)] + [('Surfer_HotFeet', f) for f in (4, 9, 14)])
    cam = on(p0 - d * 9.2 - n * 1.5, 1.35); camera(cam, g + Z * (H_ + .75) - d * .4, 26)
    far = lambda c: abs((c - cam).dot(n)) > .55 + .16 * (c - cam).length or (c - cam).length > 6
    crowd(p0 - d * 7.0, 16, 5.6, 5.0, tuple(cam), lambda c: (c - cam).length > 2.7 and far(c), lambda c: scared, 1.05)           # running our way
    crowd(p0 - d * 3.0, 58, 8.0, 20, tuple(g), lambda c: True, lambda c: scared if (c - g).xy.length < 6.5 else scared[:2] + walk, .98)
    l = D.lights.new('bounce', 'AREA'); l.energy = 900; l.size = 5; l.color = (1, .86, .68); o = D.objects.new('bounce', l); ACT.objects.link(o); o.light_linking.receiver_collection = mine; o.location = g - d * 3.2 + Z * .3; o.rotation_euler = (g + Z * 4 - o.location).to_track_quat('-Z', 'Y').to_euler()
cull()
render()
