# The small things. Runs inside dress.py. What's called "Drum • ..." stands on its own foot and flies away when the car hits it, as on the other maps.
kindly = {}
def thing(name, make, x, y, turn=0., dz=0.):
    at = (x, y, ht(x, y) + dz)
    if name in kindly: return again(kindly[name], 'Drum • ' + name, deco, at, turn)
    b = Batch(); make(b); kindly[name] = look('Drum • ' + name, b, k.enamel, deco, at, turn)
free = lambda x, y, r: clear(x, y, r - 1.2) and not any(hypot(x - a, y - c) < q * .8 + r for a, c, q in taken)
def beside_pool(q, reach):                                                # a ring of sun loungers and parasols round the pool, open where the road passes
    x, y, a, b = q[:4]; n = 22
    for i in range(n):
        t = tau * (i + .5) / n; u, v = x + (a + reach) * cos(t), y + (b + reach) * sin(t); g = atan2((v - y) / b ** 2, (u - x) / a ** 2)
        if byroad.query((u, v))[0] < 15 or edge(u, v) > -10 or any(hypot(u - e, v - f) < r_ + 1.5 for e, f, r_ in keepers) or any(max(abs(u - e), abs(v - f)) < 8 for e, f in singles) or any(float(g_.outside(np.array(u), np.array(v))) < 3.5 for g_ in d.groups): continue
        if i % 3 == 1: c_ = [coral, teal, gold][i // 3 % 3]; thing('Parasol %s' % 'abc'[i // 3 % 3], lambda b_: k.parasol(b_, c_), u, v)
        else: c_ = [aqua, pink][i % 2]; thing('Lounger %s' % 'ab'[i % 2], lambda b_: k.lounger(b_, c_), u, v, g + rng.uniform(-.12, .12))
beside_pool(d.pool, 7.6)
for i, (x, y) in enumerate([(-206, 96), (-60, 118), (196, 70), (196, -66), (272, 30), (272, -30), (-226, -84), (150, 124)]):          # inflatable palms
    for r in range(0, 30, 2):
        q = next(((x + r * cos(t), y + r * sin(t)) for t in np.arange(0, tau, .5) if free(x + r * cos(t), y + r * sin(t), 5)), None)
        if q: thing('Blown palm', k.blown_palm, *q, rng.uniform(0, tau)); taken.append((*q, 3)); break
def by_group(name, items):
    """Things that belong to a tower group stand on its far side from the road."""
    g_ = next((q for q in plan['groups'] if q['name'] == name), None)
    if not g_: return
    for w, make, tag in items:
        done = False
        for r in np.arange(13, 30, 1.5):
            for t in np.arange(0, tau, tau / 20):
                x, y = g_['x'] + r * cos(t), g_['y'] + r * sin(t)
                if free(x, y, w): thing(tag, make, x, y, t + pi / 2); taken.append((x, y, w)); done = True; break
            if done: break
by_group('Buffet', [(4, lambda b: k.buffet(b), 'Buffet')] * 3); by_group("Captain's table", [(3, k.champagne_tower, 'Champagne')]); by_group('Ballroom', [(3, k.champagne_tower, 'Champagne')])
cx, cy = d.cake[0][:2]
for r in (5.6, 20.6):
    for a, c in ((1, 1), (-1, 1), (-1, -1), (1, -1)): thing('Strawberry', k.strawberry, cx + a * r, cy + c * r, rng.uniform(0, tau))
x, y, a, b_, _ = d.dry_pool
for t, name, lines in ((40, 'Sign wet', ('POOL', 'IS WET')), (140, 'Sign wet', None), (220, 'Sign floor', ('FLOOR', 'IS LAVA')), (320, 'Sign floor', None)):
    u, v = x + (a + 8.5) * cos(radians(t)), y + (b_ + 8.5) * sin(radians(t))
    if byroad.query((u, v))[0] > 11 and not any(max(abs(u - e), abs(v - f)) < 7 for e, f in singles): thing(name, lambda q: k.wet_sign(q, lines or ('POOL', 'IS WET')), u, v, radians(t) + pi / 2)
# ---- pedal boats beside the gangways, tied up and out of the way
b = Batch(); k.duck_boat(b); duck = None
for x, sd in d.gangways:
    e = d.gang_edge(x)
    for f_, u in ((-1, 34), (-1, 41), (1, 35), (1, 43)):
        at = (x + f_ * rng.uniform(19, 22), sd * (e + u), -.1); t = sd * pi / 2 + rng.uniform(-.4, .4)
        if duck is None: duck = look('Duck boat', b, k.enamel, deco, at, t)
        else: again(duck, 'Duck boat', deco, at, t)
# ---- flower boxes with the coast's plants, low enough to drive through
def planter(b, long=4.6):
    b.box((0, 0, .2), (long, 1.3, .48), white, 0, .05); b.box((0, 0, .43), (long + .14, 1.44, .1), teal, 0, .03); b.box((0, 0, .47), (long - .3, 1.0, .06), '6b4226', 0, .01)
names = {}
for family in ('Heliconia', 'Agave', 'Myrtle', 'Poppy'):
    with data.libraries.load(str(ROOT / '..' / 'plants' / (family + '.blend'))) as (a_, b_): b_.meshes = [n for n in a_.meshes if n.endswith('_LOD0')]
    names[family] = [q for q in b_.meshes if q]
b = Batch(); planter(b); box = None; boxes = []
def flowers(x, y, t, sort):
    global box
    z = ht(x, y)
    if box is None: box = look('Flower box', b, k.enamel, deco, (x, y, z), t)
    else: again(box, 'Flower box', deco, (x, y, z), t)
    for u in (-1.6, -.55, .5, 1.55): me = rng.choice(names[sort if abs(u) > 1 else 'Poppy' if sort != 'Agave' else 'Agave']); o = data.objects.new(me.name, me); deco.objects.link(o); o.location = (x + u * cos(t), y + u * sin(t), z + .42); o.rotation_euler.z = rng.uniform(0, tau); o.scale = (rng.uniform(.8, 1.1),) * 3; o['solid'] = 0
    boxes.append((x, y))
for i, q in enumerate(plan['groups']):                                   # two at every tower group
    n_ = 0
    for r in np.arange(9, 24, 1.):
        for t in np.arange(.3 * i, .3 * i + tau, tau / 16):
            x, y = q['x'] + r * cos(t), q['y'] + r * sin(t)
            if n_ < 2 and free(x, y, 2.6): flowers(x, y, t + pi / 2, ['Heliconia', 'Agave', 'Myrtle'][i % 3]); taken.append((x, y, 7)); n_ += 1
for i in range(16):                                                      # and a ring round the funnel's yard
    t = tau * i / 16; x, y = d.funnel[0] + 33 * cos(t), d.funnel[1] + 33 * sin(t)
    if clear(x, y, -1.) and not any(hypot(x - e, y - f) < 8 for e, f in boxes): flowers(x, y, t + pi / 2, ['Heliconia', 'Myrtle'][i % 2])
# ================================================================ one mesh instead of a hundred: the frames of all tower squares lie still, so they can be one piece
for start in ('Berth', 'Foundation'):
    pass
flat = [o for o in data.objects if o.type == 'MESH' and o.name.startswith(('Berth', 'Foundation'))]; v_, f_, c_ = [], [], []
for o in flat:
    # The wooden inset lies so close to its frame that they'd flicker in the game, so it's lifted a little
    n = len(v_); me = o.data; up = V((0, 0, .04 if me.name.startswith('Berth inset') else 0)); v_ += [tuple(o.matrix_world @ q.co + up) for q in me.vertices]; f_ += [tuple(i + n for i in q.vertices) for q in me.polygons]; a = np.empty(len(me.vertices) * 4, 'f'); me.color_attributes['Dye'].data.foreach_get('color', a); c_.append(a)
me = data.meshes.new('Tower squares'); me.from_pydata(v_, [], f_); me.materials.append(k.enamel); at = me.color_attributes.new(name='Dye', type='BYTE_COLOR', domain='POINT'); at.data.foreach_set('color', np.concatenate(c_)); o = data.objects.new('Tower squares', me); solid_.objects.link(o); o['solid'] = 0
for o in flat: data.objects.remove(o)
print('THINGS', {n: sum(o.data == q.data for o in data.objects) for n, q in kindly.items()}, len(boxes), 'flower boxes', flush=True)
