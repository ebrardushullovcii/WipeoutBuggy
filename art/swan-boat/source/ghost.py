"""The swan's ghost: a bed sheet over a neck this long is a giant sock puppet. It keeps the crown on.
python3 ghost.py drape      drops the sheet on the swan, -> work/drape_swan.blend
python3 ghost.py            builds the ghost and its lighter versions, -> ../swan-boat-ghost.blend and three .glb files
Cloth, skeleton, clips, eyes and washing instructions come from ../../more-ghost-cars and ../../last-weapons. They are only read."""
import os, sys
MINE = os.path.dirname(os.path.abspath(__file__)); MORE = os.path.join(os.path.dirname(os.path.dirname(MINE)), 'more-ghost-cars', 'source'); start = MORE + '/start.py'; here_ = __file__; __file__ = start
exec(compile(open(start, encoding='utf8').read(), start, 'exec')); __file__ = here_; HOME = os.path.dirname(MINE); WORK = HOME + '/work'; os.makedirs(WORK, exist_ok=True)
CARS = {'swan': dict(file='swan-boat/swan-boat.blend', coll='SWAN BOAT', skip=('Crown', 'Sign', 'Rope', 'Rack', 'Wheel', 'Caliper', 'Lid', 'Pedals'), limit=400, grow=.04, hem=.60, kx=.62, ky=.70, dy=-.55, mesh=.075, frames=80)}
# the neck under the cloth: height, middle and how tight the sheet lies around it. The beak pushes the front out, so a sock puppet has its snout
NECK_ = [(1.30, -1.55, .60, 0.), (1.55, -1.69, .46, .75), (1.85, -1.70, .335, .95), (2.15, -1.60, .315, .97), (2.40, -1.66, .37, .92), (2.62, -1.72, .42, .85), (2.95, -1.68, .36, .5), (3.3, -1.66, .3, 0.)]


def drape():
    script = open(LAST + '/source/drape.py', encoding='utf8').read(); L = script.split('\n')
    for a, b in ((L[1] + '\n', ''), (L[2], "CAR='swan';S=begin();C=CARS[CAR]"), ('q.bending_stiffness=.12;', "q.bending_stiffness=.12;q.shrink_min=-C.get('grow',0);"), ('cx,cy=(lo.x+hi.x)/2,(lo.y+hi.y)/2;', "cx,cy=(lo.x+hi.x)/2,(lo.y+hi.y)/2+C.get('dy',0);")): assert script.count(a) == 1, a; script = script.replace(a, b)
    ns = dict(globals(), ARGS=['swan']); exec(compile(LAST_CARS + script, 'drape.py', 'exec'), ns)


LAST_CARS = "\n".join(l for l in open(LAST + '/source/cars.py', encoding='utf8').read().split('\n') if not l.startswith('CARS=')) + '\n'


def sock(me):
    """Pulls the tent under the head tight around the neck, and keeps its folds as pleats."""
    row = lambda z: next((tuple(p + (q - p) * (z - a[0]) / (b[0] - a[0]) for p, q in zip(a[1:], b[1:])) for a, b in zip(NECK_, NECK_[1:]) if a[0] <= z <= b[0]), None)
    for v in me.vertices:
        r = row(v.co.z)
        if not r: continue
        cy, tight, w = r; d = V((v.co.x, v.co.y - cy)); l = d.length; a = atan2(d.x, -d.y); front = max(0, cos(a)) ** 6; snout = .62 * front * smoothstep(2.24, 2.40, v.co.z) * (1 - smoothstep(2.46, 2.64, v.co.z)); goal = tight + snout + .030 * sin(9 * a + 1.5 * v.co.z) * smoothstep(1.4, 1.8, v.co.z) * (1 - smoothstep(2.2, 2.5, v.co.z)) + .04 * tanh_((l - tight) / .5)
        if l > goal * .98 or v.co.z > 1.8: k = 1 + (goal / max(l, 1e-3) - 1) * w; v.co.x *= k; v.co.y = cy + d.y * k


tanh_ = lambda x: 2 / (1 + exp(-2 * x)) - 1


def crown(c, b):
    """The crown stays on top, over the sheet. There are limits."""
    p, right, up, normal = c.place(V((0, -1.60, 9)), -Z, .10, up=(0, 1, 0)); a = V((.17, .10, 1)).normalized(); u = a.cross(Y).normalized(); w = u.cross(a); o = p - a * .02; n = 40; tri = lambda i: 1 - abs((i * 5 / n) % 1 - .5) * 2; k = 1.35
    ring = lambda r, z: [o + (u * cos(tau * i / n) + w * sin(tau * i / n)) * r(tri(i)) * k + a * z(tri(i)) * k for i in range(n)]
    out = [ring(lambda t: .130, lambda t: -.02), ring(lambda t: .136, lambda t: .035), ring(lambda t: .142 + .016 * t, lambda t: .058 + .05 * t ** 1.2), ring(lambda t: .146 + .034 * t, lambda t: .076 + .10 * t ** 1.25)]
    for flip in (0, 1):
        G = [[b.vt(q if not flip else q - ((q - o) - a * (q - o).dot(a)).normalized() * .02) for q in r] for r in out]
        for r in range(3):
            for i in range(n): f = [G[r][i], G[r][(i + 1) % n], G[r + 1][(i + 1) % n], G[r + 1][i]]; b.fc(f[::-1] if flip else f, 'gold', [(i / n, r / 4), ((i + 1) / n, r / 4), ((i + 1) / n, (r + 1) / 4), (i / n, (r + 1) / 4)])
    for z, r in ((-.012, .138), (.040, .142)): b.tube([o + (u * cos(tau * i / 24) + w * sin(tau * i / 24)) * r * k + a * z * k for i in range(24)], .018, 'gold', 6, up=a, closed=True)
    for j in range(5): t = tau * (j + .5) / 5; b.ball(o + ((u * cos(t) + w * sin(t)) * .178 + a * .191) * k, .040, 'gold', 9, 6); t = tau * j / 5; b.ball(o + ((u * cos(t) + w * sin(t)) * .142 + a * .014) * k, .027, 'red', 7, 5)
    # and a mouth, sewn on: this is a sock puppet after all
    m = c.place(V((0, -20, 2.375)), Y, .06, up=Z); c.stiff = 9; c.blot(b, m, oval(0, -.02, .165, .070, 18), .030, 'xblack', 3); c.blot(b, m, oval(.02, -.045, .09, .036, 10), .044, 'tongue', 2)


def build_all():
    g = globals(); exec(compile(open(MORE + '/ghosts.py', encoding='utf8').read().replace('GC = GC3', 'GC = GC3; GC_ = GC'), 'ghosts.py', 'exec'), g)
    GC3.clear(); GC3['swan'] = dict(eye=(.185, 2.735, .110, .135), hem=.66, tag=(0, .95, .46), puff=.5, stiff=.05); NAMES['swan'] = 'SwanBoat'; OWN.clear(); OWN['swan'] = ('GhostCrown_', crown); INSPECT.clear(); INSPECT['Ghost_SwanBoat'] = (0, 0, 0); build.__defaults__ = (('swan',),)
    p = WORK + '/drape_swan.blend'; raw = WORK + '/fallen_swan.blend'
    if not os.path.exists(raw): os.rename(p, raw)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    with bpy.data.libraries.load(raw) as (a, b): b.objects = a.objects
    sock(b.objects[0].data); bpy.data.libraries.write(p, {b.objects[0]}, fake_user=True)
    t = open(MORE + '/package.py', encoding='utf8').read(); i = t.index("exec(compile(open(os.path"); j = t.index("exec(compile(open(LAST + '/source/lighter.py'"); t = t[:i] + t[j:]
    for a, b in (("NAME = 'more-ghost-cars'", "NAME = 'swan-boat-ghost'"), ("('GhostPaws', 'GhostStains', 'GhostPrice')", "('GhostCrown',)"), ("'//../last-weapons/source/maps/'", "'//../last-weapons/source/maps/'")): assert t.count(a) == 1, a; t = t.replace(a, b)
    exec(compile(t, 'package.py', 'exec'), g)


if __name__ == '__main__': drape() if 'drape' in ARGS else build_all()
