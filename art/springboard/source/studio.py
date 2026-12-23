"""Large pictures of the springboard and the aim marks on a plain background: python studio.py [name ...] [px] -> work/studio-<name>.png

SPP sets the samples. Floor, light and camera are those of road-items/source/studio.py.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
_text = open(os.path.join(HERE, '..', '..', 'road-items', 'source', 'studio.py'), encoding='utf8').read()
_a, _b, _c = _text.index('def studio():'), _text.index('# ---- end of helpers'), _text.index('    target = V(target); floor = studio()')
exec(open(os.path.join(HERE, 'kit.py'), encoding='utf8').read())
exec(_text[_a:_b])
_shoot = _text[_c:].replace('s.render.resolution_x = s.render.resolution_y = PX', 's.render.resolution_x, s.render.resolution_y = PX, int(PX * TALL)')
LOD = ''
WANT = [a for a in sys.argv[1:] if not a.isdigit()]
PX = next((int(a) for a in sys.argv[1:] if a.isdigit()), 1600)

# name: clip, frame, small Grandpa on it, azimuth, height, target (None: middle of the piece), size of the view in metres (None: all of it)
VIEWS = {
    'held': ('Board_Hold', 1, True, -118, 14, None, None),
    'held-empty': ('Board_Hold', 1, False, -118, 16, None, None),
    'folded': ('Board_Out', 1, False, -62, 12, None, None),
    'fling': ('Board_Fling', 4, False, -62, 8, None, None),
    'spring': ('Board_Hold', 1, False, -72, 8, (-.30, .30, .10), .95),
    'top': ('Board_Out', 8, False, 180, 86, None, None),
    'duck': ('Board_Out', 8, False, 180, 78, (-.36, 1.22, .86), .66),
}


def bring(path, skip=()):
    with bpy.data.libraries.load(path) as (x, y): y.objects = [n for n in x.objects if n not in ('Key', 'Rim', 'Fill')]
    for o in y.objects: bpy.context.scene.collection.objects.link(o)
    return {o.name.split('.')[0]: o for o in y.objects}


def freeze(o, M):
    """A still copy, so another clip can be set up in the same scene."""
    dg = bpy.context.evaluated_depsgraph_get()
    m = bpy.data.meshes.new_from_object(o.evaluated_get(dg), preserve_all_data_layers=True, depsgraph=dg)
    n = bpy.data.objects.new('still', m); bpy.context.scene.collection.objects.link(n); n.matrix_world = M @ o.matrix_world; STILL.append(n)


def play(O, rig, clip_, f):
    for t in O[rig].animation_data.nla_tracks: t.mute = t.name != clip_
    bpy.context.scene.frame_set(f); bpy.context.view_layer.update()


def springboard_at(clip_, f, where=V((0, 0, 0)), lod='', bars='Springboard_Bars', item=False):
    B_ = O_['board']
    play(B_, 'Springboard_Rig', clip_, f)
    r = B_['Springboard']; M = Matrix.Translation(where) @ r.matrix_world.inverted()
    freeze(B_['Springboard' + (lod or '_Mesh')], M); freeze(B_[bars + lod], M @ Matrix.Diagonal((.45, 1, 1, 1)) if bars == 'Springboard_Bars' else M)
    if item:
        seat = M @ B_['Item_Spot'].matrix_world
        G_ = O_['gran']; play(G_, 'Grandpa_Rig', 'Grandpa_Sleep', 38)
        for n in ('Grandpa_Mesh', 'Grandpa_Chair', 'Grandpa_Parasol', 'Grandpa_Paper'): freeze(G_[n], seat @ Matrix.Scale(.25, 4) @ G_['Grandpa'].matrix_world.inverted())


def aim_set():
    """Both kinds of ring in a small size, the marks, the floats and the column."""
    A_ = O_['aim']
    def put(n, M): freeze(A_[n], M @ A_[n].matrix_world.inverted())
    for x, good, mark in ((-1.9, 'Aim_Float', 'Aim_Mark'), (1.9, 'Aim_Float_No', 'Aim_Mark_No')):
        for i in range(18):
            a = tau * i / 18
            put('Aim_Float_White' if i % 3 == 0 else good, Matrix.Translation((x + 1.62 * cos(a), 1.62 * sin(a), .17)) @ Matrix.Rotation(a, 4, 'Z'))
        put(mark, Matrix.Translation((x, 0, .1)))
    for i in range(5): put('Aim_Float_White' if i == 2 else 'Aim_Float', Matrix.Translation((-1.9 + .1 * i, -.2 * i, 1.1 + .62 * i)) @ Matrix.Rotation(radians(-70 + 6 * i), 4, 'X'))


for name in WANT or [*VIEWS, 'aim', 'lods', 'clips']:
    bpy.ops.wm.read_factory_settings(use_empty=True); s = bpy.context.scene; s.render.fps = 30
    STILL, O_ = [], {'board': bring(ROOT + '/springboard.blend'), 'aim': bring(ROOT + '/aim.blend')}
    if name == 'held': O_['gran'] = bring(ART + '/road-items/grandpas-nap.blend')
    TALL = {'aim': .66, 'lods': .42, 'clips': .62}.get(name, 1)
    if name == 'aim': aim_set(); az, el, target, view = 0, 26, None, None
    elif name == 'lods':
        for i, l in enumerate(('', '_LOD1', '_LOD2')): springboard_at('Board_Hold', 1, V((0, 0, 0)) + V((1.6 * (1 - i), 0, 0)), l)
        az, el, target, view = 158, 14, None, None
    elif name == 'clips':
        for i, (c, f) in enumerate((('Board_Out', 1), ('Board_Out', 4), ('Board_Out', 8), ('Board_Hold', 1), ('Board_Fling', 3), ('Board_Fling', 4))): springboard_at(c, f, V((0, 2.15 * (2 - i % 3), 1.55 * (1 - i // 3))))
        az, el, target, view = -90, 4, None, None
    else:
        c, f, item, az, el, target, view = VIEWS[name]
        springboard_at(c, f, item=item)
    for d in O_.values():
        for o in d.values(): o.hide_render = True
    v = P(az, el); q = (-v).to_track_quat('-Z', 'Y').to_matrix()
    pts = [o.matrix_world @ p.co for o in STILL for p in o.data.vertices]
    if target is None:
        right, up = q @ X, q @ Y
        a, b_ = [p.dot(right) for p in pts], [p.dot(up) for p in pts]; middle = sum(pts, V((0, 0, 0))) / len(pts)
        target = middle + right * ((min(a) + max(a)) / 2 - middle.dot(right)) + up * ((min(b_) + max(b_)) / 2 - middle.dot(up)); view = max(max(a) - min(a), max(b_) - min(b_)) * (1.22 if name == 'top' else 1.08)
    exec('if True:\n' + _shoot)
