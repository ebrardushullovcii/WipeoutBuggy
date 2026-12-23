"""Luggage racks: jetty planks in a bent chrome rail, tied on with rope. Each one is only shown while a weapon stands on it, so the swan stays a swan. Name -> top of the tray, half width and depth, and the points on the boat that hold it."""
from swan import *
TRAY = (.27, .25)
RACKS = {
    'Roof': ((0, 1.16, 2.33), TRAY, [(-.30, HOOP_Y, 2.245), (.30, HOOP_Y, 2.245)]),
    'Perch': ((0, 1.96, 2.02), TRAY, [(-.66, HOOP_Y, 2.06), (.66, HOOP_Y, 2.06), (-.785, HOOP_Y, 1.56), (.785, HOOP_Y, 1.56)]),
    'Seat': ((.30, .24, 1.02), (.24, .22), [(.14, .24, .92), (.46, .24, .92)]),
    'Nose': ((0, -2.86, .56), TRAY, [(-.34, -2.31, .655), (.34, -2.31, .655), (0, -2.37, .65)]),
    'Nose_L': ((-.74, -2.62, .56), TRAY, [(-.52, -2.22, .66), (-.86, -1.82, .67)]), 'Nose_R': ((.74, -2.62, .56), TRAY, [(.52, -2.22, .66), (.86, -1.82, .67)]),
    'Cheek_L': ((-.74, -1.36, 1.24), TRAY, [(-.60, -1.24, 1.10), (-.60, -1.50, 1.10), (-.86, -1.24, 1.02), (-.86, -1.50, 1.02)]), 'Cheek_R': ((.74, -1.36, 1.24), TRAY, [(.60, -1.24, 1.10), (.60, -1.50, 1.10), (.86, -1.24, 1.02), (.86, -1.50, 1.02)]),
    'Hip_L': ((-.98, 1.76, 1.24), TRAY, [(-.78, 1.62, 1.08), (-.78, 1.88, 1.08), (-.93, 1.70, .90)]), 'Hip_R': ((.98, 1.76, 1.24), TRAY, [(.78, 1.62, 1.08), (.78, 1.88, 1.08), (.93, 1.70, .90)]),
    'Stern_L': ((-.74, 2.60, .66), TRAY, [(-.56, 2.02, .72), (-.80, 1.92, .72), (-.66, 2.0, .86)]), 'Stern_R': ((.74, 2.60, .66), TRAY, [(.46, 2.02, .72), (.84, 1.92, .74), (.80, 1.95, .86)])}


def rack(n, body=None):
    """body: a BVH tree of the hull. The struts then end on it instead of at the rough points above."""
    c, (w, h), L = RACKS[n]; c = V(c); m = Mesh(); W_ = P['wood']
    for i in range(4): m.box(c + V((0, h * (-.75 + .5 * i), -.013)), (w - .008 * (i % 2), h * .225, .012), W_, .005)
    for x in (-w * .62, w * .62): m.box(c + V((x, 0, -.035)), (.022, h, .011), W_, .004)
    q = [V((x, y, .030)) + c for x, y in curve([(w, -h * .8), (w, h * .8), (w * .8, h), (-w * .8, h), (-w, h * .8), (-w, -h * .8), (-w * .8, -h), (w * .8, -h)], 3, True)]; m.tube(q, .013, P['chrome'], 7, closed=True, axis=Z)
    for x, y in ((w, h * .5), (w, -h * .5), (-w, h * .5), (-w, -h * .5)): m.tube([c + V((x, y, -.03)), c + V((x, y, .030))], .010, P['chrome'], 6)
    for i, a in enumerate(L):
        a = V(a); e = c + V((max(-w * .7, min(w * .7, a.x - c.x)), max(-h * .7, min(h * .7, a.y - c.y)), -.045))
        if body and n not in ('Roof', 'Perch') and not n.startswith('Nose'):
            t = body.find_nearest(a)[0]; a = t if t else a
        k = (a + e) / 2; k.z = min(e.z, a.z * .35 + e.z * .65) - (.03 if (V((a.x - e.x, a.y - e.y, 0))).length > .2 else 0); m.tube([a, a.lerp(k, .6), k.lerp(e, .5), e], .016, P['steel'], 7); m.ball(a, (.030, .030, .030), P['navy'], 8, 5)
    for s in (-1, 1): p = c + V((s * w, 0, .030)); m.tube([p + V((0, y, 0)) for y in (-.045, -.015, .015, .045)], .020, P['rope'], 8, axis=X)
    return m.build('Rack_' + n)
