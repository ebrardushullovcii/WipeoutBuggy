"""Quick look. python look.py    env: SHOW="0,0;3,0" (Big Talk, Audiobook) VIEW="azimuth,height,distance,look-at z[,x,y];..." LENS PX SPP NAME POSE=move:time CAR=x,y,z,turn GAP ASPECT ONLY=names HIDE=names"""
exec(compile(open(__import__('os').path.dirname(__import__('os').path.abspath(__file__)) + '/build.py').read(), 'build.py', 'exec'))
import tiers
s = bpy.context.scene; E = os.environ.get
def put(a, b, loc=O, turn=0, pose=None, sheet='Nobody', only=None):
    m = {}
    for n in only or tiers.visible(a, b):
        if n.startswith('MV_Sheet_') and n != 'MV_Sheet_' + sheet: continue
        c = P[n].copy(); bpy.context.scene.collection.objects.link(c); m[n] = c; c.hide_render = False
    for n, c in m.items():
        q = P[n].parent
        if q and q.name in m: c.parent = m[q.name]
        elif q: c.location = V(P[n]['pivot'])
    for n in tiers.LIFTED:
        if n in m: m[n].location.z += tiers.lift(a, b)
    if 'MV_Stage' in m: m['MV_Stage'].location = loc; m['MV_Stage'].rotation_euler.z = radians(turn)
    if pose: moves.apply(m, *pose)
    return m
def simple(spp):
    s.render.engine = 'CYCLES'; s.cycles.device = 'CPU'; s.cycles.samples = spp; s.cycles.use_denoising = True; s.cycles.denoiser = 'OPENIMAGEDENOISE'; s.cycles.max_bounces = 4; s.view_settings.view_transform = 'AgX'; s.view_settings.look = 'AgX - Medium High Contrast'
if __name__ == '__main__':
    if os.path.exists(HERE + '/moves.py'): import moves; moves.setup(globals())
    for o in P.values(): o.hide_render = True
    simple(int(E('SPP', '12'))); w = bpy.data.worlds.new('w'); s.world = w; w.use_nodes = True; q = w.node_tree.nodes.get('Background') or w.node_tree.nodes.new('ShaderNodeBackground'); q.inputs[0].default_value = (.60, .78, 1, 1); q.inputs[1].default_value = .75
    for r, e, c in (((44, 0, -32), 3.6, (1, .94, .84)), ((60, 0, 60), 1.0, (.8, .9, 1))): l = bpy.data.lights.new('L', 'SUN'); l.energy = e; l.color = c; l.angle = .1; o = bpy.data.objects.new('L', l); s.collection.objects.link(o); o.rotation_euler = [radians(x) for x in r]
    me = bpy.data.meshes.new('g'); me.from_pydata([(-200, -200, 0), (200, -200, 0), (200, 200, 0), (-200, 200, 0)], [], [(0, 1, 2, 3)]); g = bpy.data.objects.new('g', me); s.collection.objects.link(g); m_ = bpy.data.materials.new('sand'); m_.use_nodes = True; m_.node_tree.nodes['Principled BSDF'].inputs[0].default_value = (.72, .56, .36, 1); me.materials.append(m_)
    L = [tuple(map(int, t.split(','))) for t in E('SHOW', '0,0').split(';')]; gap = float(E('GAP', '19')); MV = [(q.split(':')[0], float(q.split(':')[1])) for q in E('POSE').split(';')] if E('POSE') else [None]
    if len(L) == 1: L *= len(MV)
    if len(MV) == 1: MV *= len(L)
    if E('ONLY'): put(0, 0, only=E('ONLY').split(','))
    else:
        for i, (a, b) in enumerate(L):
            m = put(a, b, X * (i - (len(L) - 1) / 2) * gap, float(E('TURN', '0')), MV[i], E('SHEET', 'Nobody'))
            for n in E('HIDE', '').split(','):
                if n in m: m[n].hide_render = True
    if E('CAR'):
        with bpy.data.libraries.load(D + '/../hero-buggy/buggy.blend') as (a, b): b.collections = ['HERO BUGGY']
        s.collection.children.link(b.collections[0]); r = bpy.data.objects.new('Car', None); s.collection.objects.link(r)
        for o in b.collections[0].objects:
            if not o.parent: o.parent = r
        cx, cy, cz, ct = map(float, E('CAR').split(',')); r.location = (cx, cy, cz); r.rotation_euler.z = radians(ct)
    cam = bpy.data.cameras.new('c'); co = bpy.data.objects.new('c', cam); s.collection.objects.link(co); s.camera = co; cam.lens = float(E('LENS', '50')); cam.clip_end = 900; px = int(E('PX', '800')); s.render.resolution_x = int(px * float(E('ASPECT', '1'))); s.render.resolution_y = px; os.makedirs(HERE + '/work', exist_ok=True)
    for k, v in enumerate(E('VIEW', '-28,6,34,8').split(';')):
        v = list(map(float, v.split(','))) + [0, 0]; az, h, di, tz, tx, ty = v[:6]; t = V((tx, ty, tz)); co.location = (tx + di * sin(radians(az)), ty - di * cos(radians(az)), h); co.rotation_euler = (t - co.location).to_track_quat('-Z', 'Y').to_euler()
        s.render.filepath = HERE + '/work/' + E('NAME', 'look') + (str(k) if k else '') + '.png'; bpy.ops.render.render(write_still=True)
