"""Pictures on the coast map, from the finished files only: python coast.py action|seat|keynote|on-air    env: PCT SPP CAM="x,y,z;x,y,z;lens" """
import os, sys, random
W = sys.argv[-1]; exec(compile(open(os.path.dirname(os.path.abspath(__file__)) + '/finished.py').read(), 'finished.py', 'exec'))
bpy.ops.wm.open_mainfile(filepath=ART + '/map-coast/map-coast.blend'); s = bpy.context.scene; actor = bpy.data.collections.new('Actors'); s.collection.children.link(actor); g = bpy.data.objects['Sunbreak • ground']; gi = g.matrix_world.inverted()
def ground(x, y): ok, p, n, _ = g.ray_cast(gi @ V((x, y, 300)), V((0, 0, -1))); return (g.matrix_world @ p).z
for o in bpy.data.objects:                                 # only this picture's own cars and people
    if any(c.name.startswith('08') for c in o.users_collection): o.hide_render = True
SQ, K = {'action': ('31', 270), 'seat': ('31', 75), 'keynote': ('31', 270), 'on-air': ('31', 270)}[W]; spot = lambda q: bpy.data.objects['TowerSquare_' + q].matrix_world.translation
a = radians(K); F = V((sin(a), -cos(a), 0)); S = V((cos(a), sin(a), 0)); q = spot(SQ); base = V((q.x, q.y, ground(q.x, q.y) + .02)); at = lambda x, y, z=0: base + S * x - F * y + Z * z           # F: the way he looks, S: his left
turn = lambda z: Matrix.Rotation(z, 4, 'Z')
def stand(p, z): return Matrix.Translation((p.x, p.y, ground(p.x, p.y))) @ turn(z)
with bpy.data.libraries.load(ART + '/hero-buggy/buggy.blend') as (q_, b): b.collections = ['HERO BUGGY']
def buggy(M, tape=True):
    c = bpy.data.objects.new('Buggy', None); actor.objects.link(c); c.instance_type = 'COLLECTION'; c.instance_collection = CAR; c.matrix_world = M
    if tape: extra(actor, 'X_Cassette', M @ Matrix.Translation(ROOF))
CAR = b.collections[0]; ROOF = V((0, -.32, 2.215))
def camera(p, t, lens):
    if os.getenv('CAM'): p, t, lens = (eval('(%s)' % q) for q in os.getenv('CAM').split(';')); p, t = at(*p), at(*t)
    c = bpy.data.cameras.new('c'); o = bpy.data.objects.new('c', c); actor.objects.link(o); o.location = p; o.rotation_euler = (V(t) - V(p)).to_track_quat('-Z', 'Y').to_euler(); c.lens = lens; c.clip_end = 3000; s.camera = o
def surfers(spots, seed=8):
    R = random.Random(seed)
    with bpy.data.libraries.load(ART + '/surfers/surfer.blend') as (x, y): y.objects = x.objects
    L = [o for o in y.objects if o.type in ('MESH', 'ARMATURE', 'EMPTY')]; [actor.objects.link(o) for o in L]; poses = []
    for f in (1, 5, 9, 13, 17): s.frame_set(f); poses.append([still(o) for o in L if o.type == 'MESH'])
    for o in y.objects: o.hide_render = True
    s.frame_set(1)
    for x, y_, z in spots:
        c = at(x + R.uniform(-.5, .5), y_ + R.uniform(-.5, .5)); M = stand(c, z + R.uniform(-.3, .3)) @ Matrix.Rotation(radians(R.uniform(-6, 8)), 4, 'X') @ Matrix.Scale(R.uniform(.94, 1.07), 4)
        for me in R.choice(poses): o = bpy.data.objects.new('Surfer', me); actor.objects.link(o); o.matrix_world = M
def look_at(O, yaw):
    "his upper body turns to somebody"
    O['MV_Torso'].rotation_quaternion = Euler((0, 0, radians(yaw))).to_quaternion() @ O['MV_Torso'].rotation_quaternion
size = (1600, 1000); here = stand(base, a); side = spot('30'); beside = stand(side, a)
if W == 'action':                                          # YOU! Kicker has just got her sweatband, and the tape for the road is on its way to the car
    O = speaker(actor, here, 3, 2, 'point', .46, 'Kicker'); look_at(O, -38); neighbour(actor, 'Kicker', beside, 0, 2)
    M = stand(at(-3.2, -17.5), a + radians(-62)); buggy(M); surfers([(6.5 + 2.0 * (i % 6), -16 - 2.3 * (i // 6), a + pi / 2 + .4) for i in range(24)]); camera(at(2, -34, 6), at(-7, 0, 8.6), 25)
if W == 'seat':                                            # the game's own camera: 6.6 m behind, 2.9 m up, 78 degrees wide. The cassette is in the air
    speaker(actor, here, 0, 0, 'tape_throw', .66, 'Whistler'); neighbour(actor, 'Whistler', beside, 0, 0); c = at(0, -36); z = ground(c.x, c.y); M = Matrix.Translation((c.x, c.y, z)) @ turn(a + pi); buggy(M, False)
    extra(actor, 'X_Cassette', Matrix.Translation(at(-2.7, -30.5, 0) + Z * (z + 3.75 - base.z)) @ turn(a + .35) @ Matrix.Rotation(radians(24), 4, 'Y') @ Matrix.Rotation(radians(-14), 4, 'X')); e = at(0, -42.6); q = at(0, -27); size = (1600, 900); camera((e.x, e.y, max(z + 2.9, ground(e.x, e.y) + 1.7)), (q.x, q.y, z + 2.3), 22.2)
if W == 'keynote':                                         # Maximum Volume: eight seconds in which everybody hits twice as hard
    speaker(actor, here, 6, 2, 'keynote', 2.4, 'Riptide'); neighbour(actor, 'Riptide', beside, 0, 3); M = stand(at(-6.5, -13.5), a + radians(-62)); buggy(M); surfers([(5 + 2.0 * (i % 5), -11.5 - 2.3 * (i // 5), a + pi / 2 + .4) for i in range(15)]); camera(at(1, -34, 8), at(-5.6, 0, 9.6), 21.5)
if W == 'on-air':
    speaker(actor, here, 2, 6, 'on_air', 1.2, 'Livewire'); neighbour(actor, 'Livewire', beside, 0, 0); M = stand(at(-6.5, -13.5), a + radians(-118)); buggy(M); camera(at(0, -33, 6), at(-5.6, 0, 9), 22)
cycles(s, 12, 3); s.cycles.use_adaptive_sampling = False; s.world.mist_settings.start = 40; s.world.mist_settings.depth = 500; s.render.resolution_x, s.render.resolution_y = size; s.render.resolution_percentage = int(os.getenv('PCT', '50'))
os.makedirs(SRC + '/work', exist_ok=True); s.render.filepath = SRC + '/work/' + W + os.getenv('TAG', '') + '.png'; bpy.ops.render.render(write_still=True); print('OUT', W)
