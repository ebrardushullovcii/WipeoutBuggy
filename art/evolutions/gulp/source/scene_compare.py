"""Level 5 on the left, Gulp on the right, both with a neck out. Run by stage.py."""
GU = HOME + '/gulp.blend'; FL = AR + '/more-weapons/inflatable-flamingo.blend'
stretch(3, 430, back=6.6, side=.2, up=4.4, look=(7, 0, 1.5))
look('kip', 'Run', 1)
with D.libraries.load(HOME + '/surfer-gulped.blend') as (x, y): y.actions = ['Surfer_Gulped']
for a in y.actions: _ac[a.name.split('.')[0]] = a
car.location = road(1.2, -2.0)[0] + Z * .02; bpy.context.view_layer.update(); LEFT = car.matrix_world.copy()
other = buggy(road(1.2, 2.0)[0] + Z * .02, car.rotation_euler.z); bpy.context.view_layer.update(); RIGHT = other.matrix_world.copy()
ROOF = Matrix.Translation((0, .28, 2.18)) @ Matrix.Rotation(pi, 4, 'Z'); GUEST = Matrix((X, -Z, Y)).transposed().to_4x4()
[place(still(FL, n, 'Flamingo_Idle', 1), LEFT @ ROOF) for n in ('Flamingo_Mesh', 'Flamingo_Head_1', 'Flamingo_Head_2', 'Flamingo_Head_3')]
place(still(GU, 'Gulp_Mesh', 'Gulp_Idle_5', 1), RIGHT @ ROOF); [place(still(GU, 'Gulp_Head_%d' % i, 'Gulp_Idle_5', 1), RIGHT @ ROOF) for i in (2, 3)]


def aim(car_, file, empty_, m, s_):
    a = (car_ @ ROOF @ lib(file)[empty_].matrix_local).translation; v = road(m, s_)[0] - a; return Matrix.Translation(a) @ Matrix.Rotation(math.atan2(v.y, v.x) + pi / 2, 4, 'Z')


HOLES = []; HERO = []
M = aim(LEFT, FL, 'Neck_Spot_1', 6.2, -7.6); place(still(FL, 'PeckNeck_Mesh', 'Neck_Peck', 5), M)
M = aim(RIGHT, GU, 'Gulp_Spot_1', 6.2, 7.6); place(still(GU, 'GulpNeck_Mesh', 'GulpNeck_Swallow', 11), M)
B_, h = bone_at(GU, 'GulpNeck_Rig', 'GulpNeck_Swallow', 11, 'gulp'); G_ = M @ B_ @ Matrix.Translation(h) @ GUEST; kid(G_ @ Matrix.Scale(.92, 4), 'Surfer_Gulped', 4)
for m, s_ in ((1, -2.5), (1, 2.5), (4, -5), (4, 5), (6, -8), (6, 8)): HOLES.append((m, s_, 3))
crowd(90, HOLES, HERO, near=11, far=62)
views('compare', lens=27)
