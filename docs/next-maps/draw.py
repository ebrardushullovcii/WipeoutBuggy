"""Draws the plan of a map from layout.py. Not run by itself."""
import os
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap as Ramp, LightSource
from matplotlib.patches import Rectangle, Ellipse, Polygon, FancyArrowPatch, Circle
from matplotlib.patheffects import withStroke
import layout as L

HERE = os.path.dirname(os.path.abspath(__file__))
INK, CREAM = '#17324a', '#fff8e6'
LOOK = dict(Ship=['#b98a55', '#dcb27a', '#f6dcae'], Corn=['#4c6b3a', '#8b9a45', '#c9b75a'], Airport=['#5f8f86', '#9cc7b4', '#dfeedd'], Ski=['#9fc4e6', '#dcebf8', '#ffffff'], Moon=['#c98f35', '#f0c765', '#fff0b8'])
BACK = dict(Ship='#2fa9c4', Corn='#5a4a7a', Airport='#f2b9a6', Ski='#6ba7da', Moon='#0f1330')


def text(ax, x, y, s, size=11, color=INK, **k):
    ax.text(x, y, s, fontsize=size, color=color, ha=k.pop('ha', 'center'), va='center', weight='bold', path_effects=[withStroke(linewidth=3.2, foreground=k.pop('halo', 'white'))], zorder=9, linespacing=1.05, **k)


def turned(ax, x, y, w, l, t, **k):
    a = np.radians(t); c = np.array([(-w, -l), (w, -l), (w, l), (-w, l)]) / 2
    ax.add_patch(Polygon(c @ np.array([[np.cos(a), np.sin(a)], [-np.sin(a), np.cos(a)]]) + (x, y), **k))


def ship(ax, m):
    ax.contour(m.gx, m.gy, m.hull.astype(float), [.5], colors=CREAM, linewidths=5); ax.contour(m.gx, m.gy, L.nd.gaussian_filter(L.nd.binary_dilation(m.hull, iterations=11).astype(float), 2), [.5], colors='#ff7a2f', linewidths=2, linestyles='--')
    ax.add_patch(Ellipse((-92, 58), 64, 30, color='#35c3d8', zorder=3)); ax.add_patch(Ellipse((-92, -62), 60, 30, color='#f2f7f5', zorder=3))
    ax.add_patch(Circle((246, 0), 13, fc='#e8513f', ec='white', lw=2, zorder=3)); ax.add_patch(Circle((-176, 24), 13, fc='#e8513f', ec=INK, lw=2, zorder=6)); ax.add_patch(Circle((-176, 24), 20, fc='none', ec='#35c3d8', lw=5, zorder=5))
    for s in (74, 44, 16): ax.add_patch(Rectangle((126 - s / 2, -s / 2), s, s, fc='none', ec='white', lw=2.5, zorder=4))
    for x, y in ((-40, 128), (0, 128), (40, 128), (80, 130), (-60, -128), (-20, -128), (20, -128), (60, -130)): ax.add_patch(Ellipse((x, y), 24, 11, fc='#ffb21f', ec='white', lw=1.5, zorder=3))
    ax.add_patch(Ellipse((-262, -56), 30, 12, angle=20, fc='#2f8f5a', ec='white', lw=1.5, zorder=5))
    for a, b, c in ((-176, 60, 'Funnel with slide'), (126, 48, 'The Wedding Cake'), (-92, 82, 'Pool'), (-92, -84, 'Closed pool'), (246, 24, 'Helipad'), (-246, -74, 'The Bottle\n(shoots you)'), (20, 143, 'Lifeboats, upside down'), (20, 176, 'Safety net all the way round')): text(ax, a, b, c)
    text(ax, -296, 0, 'Race\nin', 10); text(ax, 292, -2, 'Race\nout', 10)


def corn(ax, m):
    k = m.corn(m.X, m.Y, False); g = np.zeros(k.shape + (4,)); stripe = (np.sin(m.X * .9 + m.Y * .35) > 0); g[k & stripe] = (.98, .80, .27, .85); g[k & ~stripe] = (.78, .62, .18, .85); ax.imshow(g, extent=ext(m), origin='lower', zorder=2)
    P = m.ditch; ax.plot(*P.T, color='#8a6a45', lw=11, alpha=.55, zorder=3)
    for x, y, t in ((36, 118, 12), (62, 132, 12), (88, 146, 12), (-20, 150, 12)): turned(ax, x, y, 16, 44, t, fc='#bfe9e4', ec='white', lw=1.5, zorder=4)
    for x, y, t in ((-150, 0, 80), (60, -72, 20), (-40, -150, 65)): turned(ax, x, y, 22, 40, t, fc='#c8402f', ec='white', lw=1.5, zorder=4)
    ax.add_patch(Circle((108, -108), 7, fc='#ff7a2f', ec='white', lw=2, zorder=6)); ax.add_patch(Circle((-196, -84), 8, fc='#dfe7ea', ec=INK, lw=2, zorder=6)); ax.add_patch(Polygon([(-340, 40), (-340, 88), (-304, 64)], fc='#f4f6f3', ec='#e8513f', lw=3, zorder=6))
    for x, y, r in ((-120, 176, 26), (190, 30, 22), (-250, -170, 24)): ax.add_patch(Circle((x, y), r, fc='none', ec='#7a8f3a', lw=8, zorder=3)); ax.add_patch(Circle((x, y), r * .45, fc='#7a8f3a', ec='none', zorder=3))
    for (a, b), (c, d) in (((-296, 84), (296, 62)), ((196, -188), (-196, -196))): ax.add_patch(FancyArrowPatch((a, b), (c, d), arrowstyle='simple,head_width=22,head_length=18,tail_width=11', fc='#d23b2f', ec='white', alpha=.6, zorder=4))
    for a, b, c in ((40, 172, 'Greenhouses'), (-150, 26, 'Sunken barns'), (108, -130, 'The scarecrow'), (-196, -110, 'Popcorn silo\n(shoots you)'), (-292, 116, 'Bow of\nUNSINKABLE 7'), (-120, 214, 'Crop circles: you draw them'), (196, 88, 'The Harvest'), (208, -72, 'Dry ditch')): text(ax, a, b, c)
    text(ax, -306, 6, 'Race in', 10); text(ax, 308, 10, 'Race\nout', 10)


def airport(ax, m):
    ax.add_patch(Rectangle((-305, -154), 610, 44, fc='#56606d', ec='white', lw=1.5, zorder=2)); ax.plot([-295, 295], [-132, -132], color='white', lw=3, dashes=(5, 4), zorder=3)
    for x in range(-270, 300, 90): ax.add_patch(Rectangle((x - 5, -154), 10, 44, fc='#f3d64a', alpha=.6, zorder=3))
    for x, y, w, l, t in ((-90, 150, 26, 104, 24), (0, 168, 26, 112, 0), (90, 150, 26, 104, -24)): turned(ax, x, y, w + 14, l + 14, t, fc='#3fa796', ec='white', lw=2, alpha=.8, zorder=3)
    for x, y, t in ((-60, -178, 70), (24, -186, 100), (96, -40, 60), (-206, 10, 20)): plane(ax, x, y, t, 22)
    for r, a, b in m.belts:
        P = m.roads[r]; Q = P[int(a * len(P)):int(b * len(P))]; ax.plot(*Q.T, color='#22303c', lw=13, solid_capstyle='butt', zorder=5); ax.plot(*Q.T, color='#ffd23c', lw=8, dashes=(.5, .5), dash_capstyle='butt', zorder=5); c = Q[0] + (0, 14); ax.add_patch(Circle(c, 6, fc='#e8302a', ec='white', lw=2, zorder=7))
    ax.add_patch(FancyArrowPatch((322, -132), (20, -132), arrowstyle='simple,head_width=30,head_length=24,tail_width=13', fc='#e8513f', ec='white', alpha=.65, zorder=4)); plane(ax, -16, -132, 90, 30, '#ffffff')
    ax.add_patch(Circle((52, 96), 7, fc='#ff9d2e', ec=INK, lw=2, zorder=6)); ax.add_patch(Circle((-262, -132), 9, fc='#dfe7ea', ec=INK, lw=2, zorder=6))
    for a, b, c in ((0, 240, 'Terminal: three hills you drive on'), (78, 78, 'Control tower\nwith suitcase'), (-262, -168, 'Engine test\n(shoots you)'), (190, -104, 'Flight 9 lands here'), (-206, 38, 'Parked planes'), (-214, 74, 'Belts and their buttons')): text(ax, a, b, c)
    text(ax, 306, 40, 'Race\nin', 10); text(ax, -308, -84, 'Race\nout', 10)


def plane(ax, x, y, t, s, c='#f4f6f3'):
    a = np.radians(t); R = np.array([[np.cos(a), np.sin(a)], [-np.sin(a), np.cos(a)]]); body = np.array([(-.1, -.9), (.1, -.9), (.12, -.1), (.95, -.35), (.95, -.15), (.13, .3), (.1, .9), (0, 1.05), (-.1, .9), (-.13, .3), (-.95, -.15), (-.95, -.35), (-.12, -.1)]) * s
    ax.add_patch(Polygon(body @ R + (x, y), fc=c, ec='#e8513f', lw=2, zorder=6))


def ski(ax, m):
    ax.add_patch(Ellipse((-92, -22), 70, 50, fc='#7fd0ea', ec='white', lw=2, zorder=3))
    for x, y, t in m.slabs: turned(ax, x, y, 50, 40, t, fc='#ffb21f', ec='#d2691e', lw=2, alpha=.65, zorder=3); d = -np.array([x, y]) / np.hypot(x, y); ax.add_patch(FancyArrowPatch((x, y) + d * 20, (x, y) + d * 88, arrowstyle='simple,head_width=20,head_length=16,tail_width=8', fc='#ffb21f', ec='#d2691e', alpha=.75, zorder=4))
    for (a, b), (c, d) in m.lifts:
        ax.plot([a, c], [b, d], color='#3a3f55', lw=2.5, zorder=6); q = np.linspace(.04, .96, 13); ax.scatter(a + (c - a) * q, b + (d - b) * q, marker='s', s=26, color='#3a3f55', zorder=6)
    for x, y in ((104, -8), (130, 4), (156, -6), (118, -32), (144, -28), (170, -34), (186, 0), (130, -58), (196, -62), (182, 26)): ax.add_patch(Circle((x, y), 11, fc='white', ec='#5d8fbf', lw=2.5, zorder=5))
    t = np.linspace(.0, 2 * np.pi, 200); ax.plot(158 * np.cos(t), 146 * np.sin(t), color='#e8408c', lw=3.5, dashes=(3, 2), zorder=4)
    ax.add_patch(Circle((-24, 236), 15, fc='white', ec=INK, lw=2.5, zorder=7)); ax.add_patch(Circle((-20, 231), 8, fc='#ffe9f2', ec='#e8408c', lw=2.5, zorder=7)); ax.add_patch(Circle((-186, -14), 8, fc='#3a6fd0', ec='white', lw=2, zorder=6)); turned(ax, 150, 205, 16, 44, -36, fc='#e8513f', ec='white', lw=2, zorder=6)
    for a, b, c in ((-24, 262, 'The snowman'), (152, 54, 'Hotel Igloo'), (-92, -54, 'Rink'), (172, 236, 'Ski jump'), (-206, 12, 'Snow cannon\n(shoots you)'), (20, -172, 'Avalanches:\nyou set them off'), (-146, -74, "The head's way round"), (-30, 200, 'Lift')): text(ax, a, b, c)
    text(ax, -300, 70, 'Race\nin', 10); text(ax, 214, 214, 'Race\nout', 10)


def moon(ax, m):
    for x, y, R, h in m.craters[:2]: ax.add_patch(Circle((x, y), R * .42, fc='#5b3a12', ec='none', alpha=.85, zorder=3)); ax.add_patch(Circle((x + 6, y + 8), 5, fc='white', zorder=4))
    ax.add_patch(Circle((156, -20), 8, fc='#e8302a', ec='white', lw=2.5, zorder=6)); ax.add_patch(Circle((-190, -76), 9, fc='#5b3a12', ec='white', lw=2, zorder=6))
    r = np.random.default_rng(1)
    k = m.off[::3, ::3]; sx, sy = m.X[::3, ::3][k], m.Y[::3, ::3][k]; i = r.choice(len(sx), 150); ax.scatter(sx[i], sy[i], s=r.uniform(1, 12, 150), color='white', zorder=2)
    for a, b, c in ((-108, 146, 'Left eye'), (108, 146, 'Right eye'), (0, -162, 'The grin: a canyon of cheese'), (0, 34, 'The nose'), (166, -46, 'The lever:\nLOW, HIGH, WHY'), (-190, -112, 'Burp hole\n(shoots you)'), (236, 132, 'Ski jumper,\nlanded 1974')): text(ax, a, b, c)
    text(ax, -232, 200, 'Race in', 10)


def ext(m): return (m.gx[0] - .5, m.gx[-1] + .5, m.gy[0] - .5, m.gy[-1] + .5)


def plan(m, name):
    a, b = m.gx[-1], m.gy[-1]; fig = plt.figure(figsize=(13, 13 * (b + 24) / a), dpi=110); ax = fig.add_axes((0, 0, 1, 1)); ax.set_facecolor(BACK[name]); fig.patch.set_facecolor(BACK[name])
    lo, hi = np.percentile(m.Z[~m.off], (2, 98)); C = Ramp.from_list('c', LOOK[name])(np.clip((m.Z - lo) / (hi - lo), 0, 1)); C = LightSource(315, 42).shade_rgb(C[..., :3], m.Z, vert_exag=1.9, blend_mode='soft'); C = np.dstack([C, ~m.off * 1.])
    ax.imshow(C, extent=ext(m), origin='lower', zorder=1); dict(Ship=ship, Corn=corn, Airport=airport, Ski=ski, Moon=moon)[name](ax, m)
    for k, P in enumerate(m.roads, 1):
        ax.plot(*P.T, color=CREAM, lw=8 if name != 'Airport' else 6, alpha=.9, zorder=4.5, solid_capstyle='round'); ax.plot(*P.T, color=INK, lw=1.4, dashes=(4, 3), zorder=4.6)
        ax.add_patch(Circle(P[0], 11, fc=INK, ec='white', lw=2.5, zorder=8)); ax.text(*P[0], str(k), color='white', fontsize=14, weight='bold', ha='center', va='center', zorder=9)
    ax.add_patch(Circle((0, 0), 11, fc='#12a7b5', ec='white', lw=3.5, zorder=8)); text(ax, 0, -20, 'Water tank', 12)
    ax.plot([-a + 20, -a + 120], [-b + 14] * 2, color='white', lw=5, zorder=9); text(ax, -a + 70, -b + 26, '100 m', 11)
    ax.text(0, b + 24, m.title, fontsize=27, color='white', weight='bold', ha='center', va='center', path_effects=[withStroke(linewidth=5, foreground=INK)], zorder=9)
    ax.set_xlim(-a, a); ax.set_ylim(-b, b + 48); ax.set_aspect('equal'); ax.axis('off')
    fig.savefig(os.path.join(HERE, name.lower() + '.jpg'), pil_kwargs=dict(quality=84, optimize=True)); plt.close(fig)
