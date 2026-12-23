"""Eight ways to ride one motorcycle. Every function takes t from 0 to 2 pi, two seconds, and returns the whole pose.

Turns are in degrees: X+ leans forward, Y+ leans to the driver's left, Z+ turns to the driver's left."""
from rig import *


def tuna(p, t):
    # Leans his whole weight back against the bars, holds, then gives a little line.
    pull = .5 + .5 * soft(sin(t), 1.6)
    late = .5 + .5 * soft(sin(t - .55), 1.6)
    buzz = sin(3 * t) + .3 * sin(6 * t + .4)
    lean = 17 - 36 * pull + 1.2 * buzz
    roll = 4 * sin(2 * t)
    human(p, dict(
        hip=(6 * sin(2 * t), 34 - 26 * pull, 0),
        pelvis=R('X', 6 - 16 * pull) @ R('Y', roll * .4), spine=R('X', lean * .8) @ R('Y', roll * .7), chest=R('X', lean) @ R('Y', roll),
        head=R('Z', 8 * sin(t + 1)) @ R('Y', -6 + 5 * sin(2 * t - .5)) @ R('X', 11 - 31 * late + 1.5 * buzz),
        knee=[(1.9, .35)] * 2, foot=[(24, 0)] * 2,
        elbow=[(1.4, .2, -.9 + .5 * pull)] * 2, wrist=[-14 - 8 * pull] * 2, arm=1.06,
        shoulder=[(0, -20 * pull, 6 * pull)] * 2))
    p.carry('hat', 'head', R('X', 1.5 - 1.5 * late) @ R('Y', 1.4 * sin(3 * t - .3)))
    p.carry('lure', 'hat', R('Y', 6 * sin(3 * t - .7)) @ R('Z', 9 * sin(t - 1)))
    p.carry('fluke', 'lure', R('Z', 26 * sin(6 * t - 1.1)) @ R('Y', 8 * sin(3 * t - 1.5)))
    p.carry('spoon', 'lure', R('Y', 20 * sin(3 * t - 1.1)) @ R('X', 22 * sin(t - 1.6)))
    p.carry('float', 'hat', R('Y', 9 * sin(3 * t - 1.1)) @ R('X', 18 * sin(t - 1.3)))
    face(p, t, [5.2], brow=(5 * pull, 9 * pull), tilt=4 * sin(t))


def coconut(p, t):
    # Four beats. Hips go one way, shoulders the other, one heel keeps time.
    beat = abs(cos(2 * t)) ** 1.5          # down on every beat
    sway = soft(sin(2 * t), 1.3)
    slow = sin(t)
    chest = R('Z', 15 * sway) @ R('Y', -13 * sway + 3 * slow) @ R('X', 5 + 9 * beat)
    human(p, dict(
        hip=(31 * sway, 0, 3 - 5 * beat),
        pelvis=R('Y', 15 * sway) @ R('X', 5), spine=R('Y', 1 * sway) @ R('X', 5 + 4 * beat), chest=chest,
        head=R('Z', 15 * slow) @ R('Y', 13 * sin(2 * t - .7)) @ R('X', -7 + 21 * beat),
        neck=chest.lerp(I, .25).to_quaternion().to_matrix(), nod=(6 * sway, -14 * beat, 12 - 11 * beat),
        shoulder=[(6, 0, -1 - 15 * sway), (6, 0, -1 + 15 * sway)], arm=1.2,
        elbow=[(1.7, .4, -.3 - .8 * sway), (1.7, .4, -.3 + .8 * sway)],
        wrist=[-6 - 12 * sway, -6 + 12 * sway],
        knee=[(.75 + .35 * sway, .55), (.75 - .35 * sway, .55)], foot=[(12, 0), (12, 17 * (1 - beat))]))
    p.carry('bob', 'head', R('X', 6 * sin(4 * t - 1.1)) @ R('Y', 6 * sin(2 * t - 1.3)))
    p.carry('hat', 'head', R('Y', 2.5 * sin(2 * t - .9)) @ R('X', 2 * sin(4 * t - .6)))
    p.carry('straw', 'hat', R('X', 9 * sin(4 * t - .9)) @ R('Y', 10 * sin(2 * t - 1.2)))
    p.carry('pick', 'hat', R('Y', 5 * sin(2 * t - 1.1)))
    p.carry('shade', 'pick', R('Y', 5 * sin(4 * t - 1.2)) @ R('X', 13 * sin(2 * t - 1)))
    for d, s in [(-1, '.R'), (1, '.L')]:
        p.carry('lock' + s, 'head', R('Y', d * 7 + 11 * sin(2 * t - 1.5)))
        p.carry('platter' + s, 'head', R('X', degrees(t) * d))
    face(p, t, brow=(3 + 7 * sway, 3 - 7 * sway), tilt=3 * slow)


def kevin(p, t):
    # Arms locked, shoulders at his ears, as far from the front wheel as the seat allows. Two frightened glances a loop.
    shake = .6 * sin(7 * t) + .4 * sin(9 * t + 1)
    other = .6 * sin(8 * t + 2) + .4 * sin(6 * t)
    left, right = pulse(t, 1.35, .62), pulse(t, 4.35, .5)
    look = 40 * left - 30 * right
    lean = 21 + 1.6 * shake
    human(p, dict(
        hip=(3 * other, 56, 3 + 3 * abs(shake)),
        pelvis=R('X', 6), spine=R('X', lean - 6) @ R('Y', 1.2 * other), chest=R('X', lean) @ R('Y', 1.6 * other) @ R('Z', look * .1),
        head=R('Z', look + 2 * other) @ R('Y', -4 * left + 3 * right) @ R('X', -3 - 3 * left + 1.8 * shake),
        nod=(2.5 * other, 30, -4 + 2 * shake),
        shoulder=[(-2, 4, 33 + 3 * shake), (-2, 4, 33 - 3 * shake)],
        elbow=[(1, .2, -.4)] * 2, wrist=[-3] * 2, arm=.98,
        knee=[(.05, .9)] * 2, foot=[(-9, 0)] * 2))
    flap = 11 + 9 * sin(6 * t - .4)
    p.carry('cowlick', 'head', R('Y', 9 * sin(3 * t - 1.1)) @ R('X', -20 + 9 * sin(6 * t - .6)))
    p.carry('note', 'head', R('X', flap * .35)); p.carry('curl', 'note', R('X', flap * 1.5 + 6 * sin(6 * t - 1.7)))
    p.carry('collar', 'chest'); p.carry('gear', 'chest')
    p.carry('tie', 'chest', R('X', -14 + 4 * sin(4 * t - .5)) @ R('Z', 7 * sin(3 * t)) @ M.Diagonal(V((.9, .8, .62))))
    # The badge flies beside him on its cord, like a very small kite.
    A, B = p.head['cord'], p.head['card']
    start = p.at('chest', V((-95, 20, 712)))
    end = p.at('chest', V((0, 0, 931))) + V((-500 + 14 * sin(2 * t), 190 + 24 * sin(3 * t - .4), 130 + 22 * sin(3 * t - 1.2)))
    way = end - start; rest = B - A
    q = frame(way, Z) @ M.Diagonal(V((way.length / rest.length, .8, .8))) @ frame(rest, X).transposed()
    p.out['cord'] = T(start) @ q.to_4x4() @ T(-A)
    p.put('card', end, R('Z', 11 * sin(3 * t - 1.9) - 4) @ R('Y', 17 + 11 * sin(3 * t - 1.4)) @ R('X', 9 * sin(6 * t)) * 1.75)
    p.put('cup', p.at('spine', V((0, 0, 545))), I * .15)   # no coffee on the bike: tucked away inside him
    face(p, t, [2.55, 3.0, 5.6], brow=(10 + 2 * shake, 10 - 2 * shake), tilt=-9, gaze=(16 * pulse(t, 1.1, .6) - 14 * pulse(t, 4.1, .5), 0), wide=1.07)


def lou(p, t):
    # On holiday. Turns to one side, points his whole chest at the view, then finds something better on the other.
    side = soft(sin(t), 1.5); eyes = soft(sin(t + .42), 2.6)
    turnover = cos(t) ** 2
    hop = abs(sin(2 * t)) ** 2
    human(p, dict(
        hip=(-6 * side, -8, 3 * hop),
        pelvis=R('X', 4) @ R('Y', 2 * side), spine=R('Z', 9 * side) @ R('Y', 7 * side) @ R('X', 3), chest=R('Z', 21 * side) @ R('Y', 13 * side) @ R('X', 4 + 3 * sin(2 * t)),
        head=R('Z', 52 * side) @ R('Y', 9 * side) @ R('X', -9 + 12 * turnover),
        nod=(0, 0, 5 * hop),
        elbow=[(1, .7, -1.2)] * 2, wrist=[-14] * 2,
        knee=[(.95, .5)] * 2, foot=[(17, 0)] * 2))
    p.carry('hat', 'head', R('Y', -5 * cos(t)) @ R('X', -7 + 3 * sin(3 * t - .8)))
    p.carry('map', 'hat', R('Z', -30 - 48 * side + 5 * sin(2 * t)) @ R('Y', 8 + 5 * sin(3 * t - .8)) * 1.24)
    p.carry('fold', 'map', R('Y', 9 * sin(3 * t - 1.7)) @ R('Z', 13 * sin(2 * t - .9)))
    swing = sin(t - .9)
    p.put('camera', p.at('chest', V((0, -174, 646))), R('Z', 13 * side) @ R('Y', 13 * swing) @ R('X', -7) * .79)
    p.carry('sling', 'chest', R('Y', 2 * swing))
    face(p, t, [.05, 3.2], brow=(9, 9), tilt=3 * side, gaze=(13 * (eyes - side * .6), 3))


def puddle(p, t):
    # Nose on the instruments, following a needle. Then the idea arrives and lifts him up straight.
    idea = smooth((pulse(t, 4.5, 1.3) - .08) * 1.2)
    read = 1 - idea
    needle = sin(4 * t)
    lean = 38 * read - 5 * idea + 1.4 * sin(3 * t)
    human(p, dict(
        hip=(3 * sin(2 * t), 40 * read - 4 * idea, 2),
        pelvis=R('X', 1 + 15 * read), spine=R('X', lean * .8), chest=R('X', lean) @ R('Y', 2 * sin(t)),
        head=R('Z', 6 * needle * read + 4 * idea) @ R('Y', 4 * sin(2 * t) * read - 5 * idea) @ R('X', 21 * read - 15 * idea),
        nod=(0, 6 * read, 8 * read + 12 * idea),
        shoulder=[(0, 0, 4 * read + 20 * idea)] * 2, arm=1.1,
        elbow=[(1.5, .5, -.6 + .7 * read)] * 2, wrist=[-9 + 5 * read] * 2,
        knee=[(.55 + .5 * read, .6 - .35 * read)] * 2, foot=[(5 + 6 * read, 0)] * 2))
    p.carry('seal', 'chest'); p.carry('gauge', 'chest', R('X', -7 * read), V((0, -9 * read, 14 * read)))
    p.carry('needle', 'gauge', R('Y', -14 + 44 * idea + 8 * sin(6 * t)))
    surge = sin(3 * t - .65) + .8 * idea
    p.carry('jet', 'head', R('Z', -27 + 3 * sin(2 * t)) @ R('Y', 3 * surge))
    p.carry('duck', 'jet', R('Z', 25 + 8 * sin(2 * t)) @ R('Y', -7 + 9 * sin(3 * t - 1.2)) * 1.12, Z * (4 * sin(3 * t - 1) + 8 * idea))
    for i in range(7):
        p.carry('drop%d' % i, 'jet', R('Y', 12 * sin(3 * t + i)), V((-13 * sin(3 * t + i * .7), 4 * cos(t + i), 22 * sin(3 * t + i) + 14 * idea)))
    face(p, t, [3.3], brow=(-2 * read + 14 * idea, -2 * read + 17 * idea), tilt=2, gaze=(9 * needle * read, -11 * read + 5 * idea), wide=1 + .05 * idea)


def floats(p, t):
    # A rising trot: up out of the saddle and down again, twice a loop, back straight and chin high.
    rise = .5 - .5 * cos(2 * t); late = .5 - .5 * cos(2 * t - .7)
    human(p, dict(
        hip=(0, 4 - 52 * rise, 118 * rise),
        pelvis=R('X', 2 + 7 * rise), spine=R('X', -4 + 8 * rise), chest=R('X', -7 + 9 * rise) @ R('Y', 2.5 * sin(t)) @ R('Z', 4 * sin(t)),
        head=R('Z', 9 * sin(t + .3)) @ R('Y', 2 * sin(t)) @ R('X', -13 + 7 * late),
        nod=(0, 6, 17 - 12 * (late - rise)),
        shoulder=[(4, 14, 0)] * 2,
        elbow=[(.5, .8, -1.2)] * 2, wrist=[-14 + 22 * rise] * 2,
        knee=[(.3, .6)] * 2, foot=[(3, 0)] * 2))
    p.carry('seal', 'chest'); p.carry('medal', 'chest', R('X', -5 * late))
    p.put('ring', p.at('spine', V((0, 0, 501))) + Z * (11 - 9 * rise + 16 * (late - rise)), R('X', 3 + 7 * (late - rise)) * .79)
    p.carry('plume', 'head', R('Y', -4 + 12 * (late - .5)) @ R('Z', -4 + 7 * sin(t)))
    p.carry('bird', 'plume', R('Y', 17 * sin(2 * t - 2.6)) @ R('Z', 10 * sin(t - .6)))
    p.carry('visor', 'head', R('X', -3 + 5 * sin(2 * t - 1.1)))
    for d, s in [(-1, '.R'), (1, '.L')]: p.carry('whisker' + s, 'head', R('Y', d * 7 * sin(2 * t - 1.3)))
    face(p, t, [4.6], brow=(6, 6), tilt=2, gaze=(3 * sin(t), -5))


def torque(p, t):
    # Chest down, tail up, elbows out. Throws her weight from side to side while her eyes stay on the road.
    side = soft(sin(t), 1.5); late = soft(sin(t - .5), 1.5)
    buzz = sin(4 * t) + .4 * sin(6 * t)
    human(p, dict(
        hip=(24 * side, 62, 10 + 1.5 * buzz),
        pelvis=R('Y', -5 * side) @ R('X', 30), spine=R('Y', 3 * side) @ R('X', 50), chest=R('Z', 9 * side) @ R('Y', 15 * side) @ R('X', 58 + 1.2 * buzz),
        neck=R('X', 24), head=R('Z', 5 * side) @ R('Y', 11 * late) @ R('X', -5 + 1.5 * buzz),
        nod=(-6 * side, 26, 14),
        shoulder=[(0, 0, 4)] * 2, arm=1.14,
        elbow=[(1.3, .5, .75 + .5 * side), (1.3, .5, .75 - .5 * side)], wrist=[16] * 2,
        knee=[(.5, .75)] * 2, foot=[(4, 0)] * 2))
    p.carry('roll', 'head', R('Y', 5 * sin(3 * t - .1)))
    p.carry('pony', 'roll', R('Z', -38 + 9 * sin(2 * t)) @ R('Y', 8 + 9 * sin(3 * t - .68)) * 1.26)
    p.carry('ribbon', 'roll', R('Z', -30 + 9 * sin(2 * t - .41)) @ R('Y', 12 + 7 * sin(3 * t - 1.4)) * 1.22)
    for d, s in [(-1, '.R'), (1, '.L')]: p.carry('curl' + s, 'head', R('Y', d * 6 * sin(3 * t - .8)))
    p.put('spanner', p.at('spine', V((191, 30, 512))), p.out['spine'].to_3x3() @ R('X', -20) @ R('Z', 88) * .59)   # through the belt loop
    p.put('spare', p.at('pelvis', V((-84, 143, 486))), p.out['pelvis'].to_3x3() @ R('Z', 158) * .82)   # on the back of the belt, clear of the thighs
    face(p, t, [3.9], brow=(-7, -7), tilt=-9, gaze=(5 * side, 2))


def pinchy(p, t):
    # Sideways is the only way a crab knows. The knees ripple from front to back and the eyes take turns looking behind.
    side = soft(sin(t), 1.3); hop = abs(sin(2 * t)) ** 1.6
    def put(k, pos, q=I, scale=1):
        S = M.Diagonal(V(scale)) if isinstance(scale, tuple) else I * scale
        a = p.head[k]; own = 'fit_' + k in p.head
        p.out[k] = T(pos) @ (q if own else q @ S).to_4x4() @ T(-a)
        if own: p.out['fit_' + k] = T(pos) @ (q @ S).to_4x4() @ T(-a)
    def point(k, pos): return p.at('fit_' + k if 'fit_' + k in p.head else k, pos)
    def part(k, a, b, r, ref=Y):
        v = p.tail[k] - p.head[k]
        def f(z, up): z = z.normalized(); x = up.cross(z).normalized(); return M((x, z.cross(x), z)).transposed()
        put(k, a, f(b - a, ref) @ f(v, Y).transposed(), (r, r, (b - a).length / v.length))
    put('root', Z * 0)
    C = V((66 * side, 24, 1326 + 34 * hop)); Q = R('Z', 6 * sin(t + .5)) @ R('Y', 16 * side) @ R('X', 5 + 5 * sin(2 * t - .4))
    put('pelvis', V((20 * side, 133, 953)), R('X', 10) @ R('Y', 9 * side), (.87, .87, 1.40))
    put('head', C, Q, (.85, .87, .9))
    start = point('head', V((-329, 33, 663)))
    for j in range(5):
        q = R('Z', [-4, -16, -32, -40, -52][j] + 12 * sin(t * 2 - .58 * j)) @ R('Y', [10, 18, 12, 6, 0][j] + 11 * sin(3 * t - .71 * j)) @ R('X', 10 * sin(2 * t - .9 * j))
        put('streamer%d' % j, start, q * .96); start = start - q @ X * (116 * .96)
    for d, s in [(-1, '.R'), (1, '.L')]:
        turn = pulse(t, 1.5 if d < 0 else 4.65, .8)   # this eye looks back
        shut = pulse(t, .1, .17) + pulse(t, 3.2, .17)
        base = point('head', p.head['stalk' + s]); k = .93
        pos = C + Q @ V((d * (146 + 26 * turn) * k - 26 * side, (-65 + 34 * turn) * k, 322 * k + 12 * sin(4 * t + .7 * d) - 24 * turn))
        part('stalk' + s, base, pos, k)
        look = R('Z', d * (5 + 128 * smooth(turn)) + 5 * side) @ R('Y', d * 6 * sin(2 * t)) @ R('X', 3)
        size = (k, k, k * (1 - .5 * shut))
        put('eye' + s, pos, look, size); put('iris' + s, pos, look @ R('Z', 2 * sin(t)), size)
        put('brow' + s, pos + look @ Z * (k * (106 + 9 * sin(2 * t + d) - 46 * shut)), look @ R('Y', d * (-12 + 6 * sin(2 * t))), k)
        for i in range(4):
            lift = sin(2 * t - i * 1.25 + (0 if d < 0 else pi))   # the ripple
            a = V((d * 103 + 20 * side, 73 + 40 * i, 1020 + 5 * i))
            b = V((d * (243 + 8 * i) + 16 * side, -107 + 81 * i, 965 + 8 * i + 34 * lift))
            c = V((d * (270 + 12 * i) + 4 * side, -116 + 56 * i, 772 + 10 * i + 9 * lift))
            e = V((d * (242 + 13 * i), -146 + 60 * i, 603))
            for name, u, v in (('merus', a, b), ('shin', b, c), ('toe', c, e)): part(name + str(i) + s, u, v, .72)
        q = M((Z, -X, -Y)).transposed(); wrist = GRIP(d) - q @ Z * (219 * .62)
        elbow = V((d * 367 + 26 * side, 26, 1066 + 12 * hop + d * 26 * side))
        a = point('head', p.head['arm' + s])
        part('arm' + s, a, elbow, .84); part('wrist' + s, elbow, wrist, .84, X)
        put('palm' + s, wrist, q, .62)
        for j, n in [(1, 'crusher'), (-1, 'nipper')]: put(n + s, point('palm' + s, p.head[n + s]), q @ R('Y', j), .62)


# Where each loop begins. The hold is the same moment, so it can start and stop the loop, and it shows who is riding.
START = dict(Tuna=1.7, Coconut=.85, Kevin=0, Lou=5.0, Puddle=2.2, Floats=0, Torque=1.3, Pinchy=1.6)
POSES = dict(Tuna=tuna, Coconut=coconut, Kevin=kevin, Lou=lou, Puddle=puddle, Floats=floats, Torque=torque, Pinchy=pinchy)


def poser(nick, rig):
    p = Pose(rig)
    def pose(t):
        p.out = {}; POSES[nick](p, t + START[nick])
        missing = [b.name for b in rig.pose.bones if b.name not in p.out]
        assert not missing, missing
        return p.out
    return pose
