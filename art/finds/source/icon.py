"""Stickers of the finds, in the same light and with the same outline as all other icons. blender -b -P icon.py -- golden-duck,gnorman     Then: python icon.py (outline, needs Pillow and NumPy)
Raw pictures go to ../work/icons, finished ones to ../icons."""
import os, sys
F_ = os.path.dirname(os.path.abspath(__file__)); RAW = os.path.join(os.path.dirname(F_), 'work', 'icons'); os.makedirs(RAW, exist_ok=True); NAMES = ('golden-duck', 'wheel-of-misfortune', 'king-of-the-sandcastle', 'leap-of-shame', 'car-shopping-cart', 'shopping-cart-wheel', 'tower-gnorman')
def finish():
    sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(F_)), 'icons', 'source')); import finish as f; from PIL import Image; o = os.path.join(os.path.dirname(F_), 'icons'); os.makedirs(o, exist_ok=True)
    for n in NAMES:
        if os.path.exists(RAW + '/%s.png' % n): f.finish(Image.open(RAW + '/%s.png' % n).convert('RGBA')).save(o + '/%s.png' % n, optimize=True); print(n)
def render(want):
    sys.path.insert(0, F_); import shots; from shots import bring, bpy, radians, V, Matrix, np, rx, rz; g = dict(__name__='x', __file__=os.path.join(os.path.dirname(os.path.dirname(F_)), 'icons', 'source', 'common.py')); src = open(g['__file__']).read()
    def only(o, names):
        import bmesh; ids = {i for i, n in enumerate(o['groups']) if n in names}; bm = bmesh.new(); bm.from_mesh(o.data); d = bm.verts.layers.deform.active; bmesh.ops.delete(bm, geom=[v for v in bm.verts if not (set(v[d].keys()) & ids)], context='VERTS'); bm.to_mesh(o.data); bm.free(); return o
    def bigger(o, names, k):
        # his face is what tells the wheel apart at 58 px
        ids = {i for i, n in enumerate(o['groups']) if n in names}; vs = [v for v in o.data.vertices if any(g.group in ids for g in v.groups)]; lo, hi = [V([f(v.co[a] for v in vs) for a in range(3)]) for f in (min, max)]; c = V(((lo.x + hi.x) / 2, hi.y, (lo.z + hi.z) / 2))
        for v in vs: v.co = c + (v.co - c) * k
    HEAD = ('Face', 'Jaw', 'Lid_L', 'Lid_R', 'Brow_L', 'Brow_R', 'Hat')
    for n in want:
        g = dict(__name__='x', __file__=g['__file__']); exec(src, g); g['begin'](); g['stage'](); obs = None; pad = 1.10; crop = None; az, el = 18, 9
        if n == 'golden-duck': obs = [bring('golden-duck', 'Duck', 'Idle', 0)]; az = 22
        if n == 'tower-gnorman': obs = [bring('gnorman', 'Gnorman', 'Idle', 0)]; az, el, pad, crop = 8, 4, 1.03, (.0, .36, 1, 1)
        if n == 'wheel-of-misfortune': obs = [only(bring('wheel-of-misfortune', 'Wheel', 'Curse', .06), ('Wheel',) + HEAD)]; bigger(obs[0], HEAD, 1.5); az, el = 12, 3          # without the glove, it only made the wheel smaller
        if n == 'king-of-the-sandcastle': obs = [bring('sandcastle', 'Tower', 'Sway', 0, (0, 0, 0), 0), bring('sandcastle', 'Small', None, 0, (-1.75, -.55, 0)), bring('sandcastle', 'Small', None, 0, (1.75, -.55, 0)), bring('sandcastle', 'Crown', 'Float', 0, (0, 0, 4.0), 10, .92)]; only(obs[0], ('Low', 'High')); el = 12
        if n == 'leap-of-shame': obs = [bring('leap-of-shame', 'Hoop_1', None, 0, (0, .6, 1.25), 0, .27), bring('leap-of-shame', 'Gull', 'Fly', .2, (0, -.1, .15), 0, 2.5, rot=(radians(14), 0, radians(14)))]; only(obs[0], ('Ring', 'Bulbs_A', 'Bulbs_B')); el = 6
        if n == 'car-shopping-cart': q = bring('shopping-cart', 'Cart'); obs = list(q.values()); az, el = 38, 14
        if n == 'shopping-cart-wheel': obs = [only(bring('shopping-cart', 'Lost_wheel'), ('Wheel',))]; az, el = 66, 6
        g['OUT'] = RAW; bpy.context.view_layer.update(); g['snap'](n, g['view'](az, el), g['points'](obs), pad, crop); print('RESULT icon', n, flush=True)
if __name__ == '__main__':
    if '--' in sys.argv: render(sys.argv[sys.argv.index('--') + 1].split(','))
    else: finish()
