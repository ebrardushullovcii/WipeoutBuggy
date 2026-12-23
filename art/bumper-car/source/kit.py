"""The modelling kit of the monster truck, working in this folder. Without a graphics card everything runs on the processor. Set GPU=1 to use one."""
import os
_HERE = os.path.dirname(os.path.abspath(__file__)); _KIT = os.path.join(os.path.dirname(os.path.dirname(_HERE)), 'monster-truck', 'source', 'kit.py')
exec(compile(open(_KIT, encoding='utf8').read(), _KIT, 'exec'))          # __file__ is still this one, so ROOT is art/bumper-car
_card = gpu


def gpu(s, samples):
    if os.environ.get('GPU'): return _card(s, samples)
    s.render.engine = 'CYCLES'; s.cycles.device = 'CPU'; s.cycles.samples = samples; s.cycles.use_denoising = False; s.cycles.denoiser = 'OPENIMAGEDENOISE'


def borrow_slivers(act, px, thin=1.7):
    """Faces thinner than a pixel or two never get paint of their own, so they borrow it from the neighbour across their longest edge, right along that edge. The kit's own way takes one spot for the whole face, and that tears a drawing on a long thin triangle."""
    n = left = 0
    for o in act:
        bm = bmesh.new(); bm.from_mesh(o.data); uv = bm.loops.layers.uv.verify(); bm.faces.ensure_lookup_table(); todo = {}; into = {}
        for f in bm.faces:
            p = [l[uv].uv * px for l in f.loops]; a = abs(sum(p[i - 1].x * p[i].y - p[i].x * p[i - 1].y for i in range(len(p)))) / 2; e = max((p[i] - p[i - 1]).length for i in range(len(p)))
            if e < 1e-6 or a / e < thin: todo[f] = 0
        for _ in range(12):
            done = []
            for f in todo:
                best = max(((e.calc_length(), i, e, g) for i, e in enumerate(f.edges) for g in e.link_faces if g is not f and g not in todo and g.material_index == f.material_index), default=None)
                if best: done.append((f, best[2], best[3]))
            for f, e, g in done:
                at = {l.vert: l[uv].uv.copy() for l in g.loops}; p, q = e.verts; a, b = at[p], at[q]; d = into.get(g)
                if d is None: c = sum(at.values(), a * 0) / len(at); w = (b - a).orthogonal(); d = w.normalized() if w.length > 1e-9 else c - a; d = -d if d.dot(c - a) < 0 else d; k = 1.2
                else: k = .1          # the neighbour borrows too, and is already inside
                s = q.co - p.co; L = max(s.length_squared, 1e-12)
                for l in f.loops:
                    t = 0 if l.vert is p else 1 if l.vert is q else min(1, max(0, (l.vert.co - p.co).dot(s) / L)); l[uv].uv = a.lerp(b, t) + d * ((k if l.vert in (p, q) else k - .8) / px)
                into[f] = d
            for f, *_q in done: del todo[f]
            n += len(done)
            if not done: break
        left += len(todo); bm.to_mesh(o.data); bm.free()
    print('RESULT slivers that borrow paint', n, 'without a neighbour', left, flush=True)
