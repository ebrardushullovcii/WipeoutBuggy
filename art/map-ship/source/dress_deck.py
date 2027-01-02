# Paint on the deck. Runs inside dress.py. Everything here lies flat and follows the ground.
p = layer()
for i, q in enumerate(roads):                                             # ---- the running track: three lanes. Running is not allowed
    q = q[np.hypot(q[:, 0], q[:, 1]) > 26][::2]
    for side in (-7.5, 7.5): p.line(q, .5, white, side=side)
    for side in (-8.3, 8.3): p.line(q, 1.1, '7a4526', side=side)       # a wooden strip where the paint ends
    for side in (-2.6, 2.6): p.line(q, .2, 'ffd9c9', dash=(5, 4), side=side)
    s_ = np.r_[0, np.cumsum(np.linalg.norm(np.diff(q[:, :2], axis=0), axis=1))]; L = s_[-1]
    def on_road(m_): j = int(np.searchsorted(s_, m_)); t = q[min(j + 3, len(q) - 1)] - q[max(j - 3, 0)]; return q[j, 0], q[j, 1], atan2(t[1], t[0])
    for m_, text, size in ((.30, 'NO RUNNING', 3.), (.52, ('SLOW', 'NO SPLASHING', 'EXIT IS BEHIND YOU', 'NO SURFING')[i], 3.), (.76, 'TANK %d M' % (round((1 - .76) * L / 10) * 10 + 20), 3.)):
        x, y, a = on_road(L * m_); p.words(text, x, y, a + pi / 2 if m_ < .7 else a - pi / 2, size, white, most=13.6)
    x, y, a = on_road(26); p.words('GANGWAY %d' % (i + 1), x, y, a - pi / 2, 2.6, white, most=13.6)
    for m_ in (.12, .41, .64, .9):                                        # arrows for the surfers, who are easily lost
        x, y, a = on_road(L * m_); c, s1 = cos(a), sin(a); P = lambda u, v: (x + u * c - v * s1, y + u * s1 + v * c)
        for f_ in (-1, 1): p.poly([P(2.4, 0), P(-.6, 2.8 * f_), P(-2.2, 2.8 * f_), P(.8, 0)], white, 1)
for j, (x, sd) in enumerate(d.gangways):                                   # black and yellow edges, so nobody drives past the gangway
    e = d.gang_edge(x)
    for f_ in (-1, 1):
        for y in np.arange(e + 1, d.gang_y(x, .4), 2.): p.box(x + f_ * 11.2, sd * (y + .5), 1.2, 1., 0, gold if int((y - e) / 2) % 2 else navy); p.box(x + f_ * 11.2, sd * (y + 1.5), 1.2, 1., 0, gold if int((y - e) / 2) % 2 else navy)
# ---- round the tank: a compass that isn't quite sure
p.ring(0, 0, 24.4, 26.5, teal, 1, n=96)
p.ring(0, 0, 17.1, 17.8, navy, 2, n=96)                                     # the star's points stand on a ring of their own and reach for the outer one
for i in range(16):
    t = pi / 2 - tau * i / 16; r, w = (24.3, 2.9) if i % 4 == 0 else (22.6, 2.1) if i % 2 == 0 else (20.2, 1.); c, s1 = cos(t), sin(t)
    for f_ in (-1, 1): p.poly([(17.6 * c, 17.6 * s1), (r * c, r * s1), (17.6 * c - f_ * w * s1, 17.6 * s1 + f_ * w * c)], navy if f_ > 0 else coral if i % 4 == 0 else gold if i % 2 == 0 else teal, 1)
for t, a_ in (('BOW', 0), ('PORT', 90), ('STERN', 180), ('OTHER PORT', 270)): p.words(t, 27.9 * cos(radians(a_)), 27.9 * sin(radians(a_)), radians(a_ - 90), 1.5, navy, most=9)
# ---- pools
x, y, a, b, _ = d.pool
for t, u in (('NO DIVING', 90), ('0.8 M DEEP', 270)): p.words(t, x, y + (b + 3.9) * sin(radians(u)), 0 if u == 90 else pi, 2.0, navy)
x, y, a, b, h = d.dry_pool
for f_ in (-1, 0, 1): p.box(x, y + f_ * 5.2, 40 - 9 * abs(f_), .5, 0, '2f7fb5')
p.words('POOL CLOSED', x, y + 2.6, 0, 3.4, navy, most=36); p.words('TOO WET', x, y - 2.6, 0, 3.4, coral, most=30)
x, y, w, h = d.high_dive                                                  # the high dive: a white and blue board
for i in range(24): p.box(x, y - 23.5 + i, w - .4, 1.02, 0, (white, '7cc7ea', '2f9fd0')[i // 2 % 3])
p.words('NO', x, y - 7, 0, 3.6, coral, layer=2); p.words('JUMPING', x, y - 11.6, 0, 3.0, coral, layer=2, most=13.5); p.box(x, y - .7, w - .6, 1.1, 0, coral, 1)
for q in (d.pool, d.dry_pool):                                          # a crisp edge: coping stones at the water, a blue line where the boards begin
    p.ring(q[0], q[1], q[2] - .1, q[2] + .8, [white, white, 'cfeeee', 'cfeeee'], 1, n=96, b=(q[3] + .3) / (q[2] + .3)); p.ring(q[0], q[1], q[2] + 5.7, q[2] + 6.3, teal, 1, n=96, b=(q[3] + 6) / (q[2] + 6))
# ---- helipad: the H stands for HELP
x, y, r, h = d.helipad; p.ring(x, y, r - 1.6, r - .8, white); p.words('H', x - 4.0, y + .4, 0, 8.2, white, 1); p.words('ELP', x + 4.0, y - 2.1, 0, 3.2, gold, 1, most=7.6)
# ---- sun decks: a towel keeps your place, for ever
for i, (x, y, w, l, h) in enumerate(d.sundecks):
    c0, c1 = ((coral, white), (teal, white), ('3f7fd0', gold), (pink, white))[i % 4]; long_ = max(w, l); tu = 0 if w >= l else pi / 2; W, Lg = max(w, l), min(w, l); c, s1 = cos(tu), sin(tu); m_ = 13
    for j in range(m_): u = (-W / 2 + W * (j + .5) / m_) * .96; p.box(x + u * c, y + u * s1, W / m_ * .96 + .02, Lg * .92, tu, c0 if j % 2 == 0 else c1)
    t = tu if tu == 0 else -pi / 2; p.box(x, y, 21, 5.4, tu, navy, 1); p.words('RESERVED', x - .0 + 1.05 * sin(t) * -1, y + 1.05 * cos(t), t, 2.3, white, 2, most=18); p.words('SINCE 5 AM', x + 1.35 * sin(t), y - 1.35 * cos(t), t, 1.5, gold, 2, most=16)
# ---- the Wedding Cake: its icing and sprinkles are drawn by the game, see deck_ground.hlsl. They used to be made here and took 2817 dice.
# Throwing those away keeps the towels and loungers that come next where they are.
rng.getrandbits(32 * 2817); cx, cy, big = d.cake[0][:3]
p.words('HAPPY NOT SINKING', cx - big / 2 - 7.2, cy, -pi / 2, 3.2, coral, 1, most=56)
# ---- signs in the open
for text, x, y, size, most, c in (('PLEASE DO NOT IRON', 64, -84, 5., 40, navy), ('YOU ARE HERE', 230, 30, 3.6, 26, navy), ('LOST? SO ARE WE', -160, 96, 3.6, 30, navy), ('DECK 7 OF 1', 150, 62, 3.6, 26, navy), ('RAMPS ARE LIFEBOATS', -10, 112, 3., 26, navy), ('SHORTCUT TO THE SEA', 280, -40, 2.8, 24, navy), ('NO CARS', -210, -60, 4.2, 22, coral)):
    t = from_tank(x, y); at = spot(x, y, min(most, k.width(text, size)), size + 1, t)
    if at: p.words(text, *at, from_tank(*at) if text != 'PLEASE DO NOT IRON' else t, size, c, most=most)
# ---- every tower group is a place on board, with its name on the deck
for i, q in enumerate(plan['groups']):
    x, y = q['x'], q['y']; reach_ = max(hypot(a, b) for a, b in q['corners']) + 2.4; best = None
    for t in np.arange(0, tau, tau / 24):
        a, b = x + reach_ * cos(t), y + reach_ * sin(t); w_ = from_tank(a, b); ends = [(a + u * cos(w_), b + u * sin(w_)) for u in (-6, 0, 6)]
        if all(clear(*e, -1.2) for e in ends) and not any(hypot(a - e, b - f) < r_ + 6 for e, f, r_ in taken) and (best is None or hypot(a, b) < best[0]): best = (hypot(a, b), a, b, w_)
    if best: p.words(q['name'].upper(), *best[1:], 1.9, 'fff6df', most=13.); taken.append((*best[1:3], 6))
    C = q['corners']; t = radians(q['deg']); R = lambda a, b: (x + a * cos(t) - b * sin(t), y + a * sin(t) + b * cos(t)); C = [R(*c) for c in C]; o_ = np.mean(C, 0)
    for a, b in zip(C, C[1:] + C[:1]): a, b = (np.array(v_) + (np.array(v_) - o_) / np.linalg.norm(np.array(v_) - o_) * .5 for v_ in (a, b)); p.line(np.linspace(a, b, 8), .3, '35c9c4')
for x, y in singles:
    for a, b, w, l in ((0, 4.7, 9.7, .3), (0, -4.7, 9.7, .3), (4.7, 0, .3, 9.7), (-4.7, 0, .3, 9.7)): p.box(x + a, y + b, w, l, 0, gold)
inner = np.array([q for q in d.outline(3.)]); nrm = np.array([line_out(V((*q, 0))) for q in inner]); q_ = inner - nrm * 9.5; q_ = np.r_[q_, q_[:1]]          # two thin lines along the rail, all the way round
for a, b in zip(q_, q_[1:]):
    if byroad.query(a)[0] > 9 and byroad.query(b)[0] > 9 and clear(*(a + b) / 2, -2.6, 8.) and np.linalg.norm(b - a) < 5: p.line(np.linspace(a, b, 4), .45, teal); u_ = (b - a) / np.linalg.norm(b - a); v_ = np.array([-u_[1], u_[0]]); v_ = v_ if v_ @ a < 0 else -v_; p.line(np.linspace(a + v_ * .8, b + v_ * .8, 4), .18, white)
# ---- games: shuffleboard, hopscotch, a chessboard, and towels wherever there's room
at = spot(-30, -106, 7, 24, .9)
if at:
    t = .9; c, s1 = cos(t), sin(t); P = lambda u, v: (at[0] + u * c - v * s1, at[1] + u * s1 + v * c)
    for u in (-2.9, 2.9): p.line([P(u, v) for v in np.linspace(-11, 11, 12)], .2, white)
    for f_ in (-1, 1): p.poly([P(0, f_ * 3.5), P(-2.9, f_ * 11), P(2.9, f_ * 11)], '2f9fd0'); p.words('10', *P(0, f_ * 6.5), t + (0 if f_ > 0 else pi), 1.1, white); p.words('10 OFF', *P(0, f_ * 9.8), t + (0 if f_ > 0 else pi), 1.1, white); p.ring(*P(1.2 * f_, f_ * 1.6), 0, .5, coral if f_ > 0 else navy, 1, n=14)
at = spot(38, 118, 17, 17, .3)
if at:
    t = .3; c, s1 = cos(t), sin(t); P = lambda u, v: (at[0] + u * c - v * s1, at[1] + u * s1 + v * c); p.box(*at, 17., 17., t, '5a3218')
    for i in range(8):
        for j in range(8): p.box(*P(-7 + 2 * i, -7 + 2 * j), 2., 2., t, cream if (i + j) % 2 else teal, 1)
at = spot(-120, 96, 3.4, 15, 1.2)
if at:
    t = 1.2; c, s1 = cos(t), sin(t); P = lambda u, v: (at[0] + u * c - v * s1, at[1] + u * s1 + v * c)
    for i, (n_, u, v) in enumerate((('1', 0, -6.6), ('2', 0, -4.8), ('3', -.9, -3.), ('4', .9, -3.), ('5', 0, -1.2), ('6', -.9, .6), ('7', .9, .6), ('SEA', 0, 2.6))): p.box(*P(u, v), 1.6 if n_ != 'SEA' else 3.4, 1.6, t, [coral, gold, aqua, pink][i % 4]); p.words(n_, *P(u, v), t, 1., navy, 1)
towels = 0
for i in range(46):
    x, y, t = rng.uniform(-235, 285), rng.uniform(-138, 138), rng.uniform(0, pi); at = spot(x, y, 4, 7, t, 7, 1.) if clear(x, y, 1) else None
    if not at: continue
    c0, c1 = rng.choice([(coral, white), (teal, white), (gold, white), ('3f7fd0', white), (pink, white), (teal, gold)]); c, s1 = cos(t), sin(t); towels += 1
    for j in range(7): v = -2.7 + .9 * j; p.box(at[0] - v * s1, at[1] + v * c, 3.2, .9, t, c0 if j % 2 == 0 else c1)
# ---- the net and the launcher
for sd in (1, -1):
    for x, t_ in ((-60, 'KEEP OFF THE TRAMPOLINE'), (92, 'NOT A SWIMMING POOL')): p.words(t_, x, sd * (d.half_width(x) + 12.5), 0 if sd > 0 else pi, 3., coral, most=52, kind=1 / 3)
x, y, r_, z = plan['bottle']; p.ring(x, y, 5., 6.2, [coral, white], n=24); p.words('PARK HERE', x, y - 8.6, 0, 1.7, navy); x, y = plan['catch']; p.ring(x, y, 6.2, 7.4, [coral, white], 0, n=32); p.ring(x, y, 9., 10.2, [coral, white], 0, n=40)
x, y = plan['gate']; p.words('WELCOME', x + 27, y, -pi / 2, 4.4, white, most=24)
p.save('Deck paint', deco); print('PAINT', len(p.f), 'faces,', towels, 'towels', flush=True)
