"""The loose pieces the game places by itself: python props.py -> thermidor-props.blend. No bones, one material. Front is -Y."""
from base import *
import time
T0 = time.time(); reset(); kit.MAPS = WORK; S = bpy.context.scene; P = {}
def add(k, *a, **q): P[k] = Paint('TP ' + k, *a, **q); return P[k]
b = add('butter', 'ffb81c', .1, wear=0, grain=1.0, ao=.35); nz = b.n('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = .5; nz.inputs['Detail'].default_value = 2; b.L(b.pos, nz.inputs['Vector']); mr = b.n('ShaderNodeMapRange'); mr.inputs[1].default_value = .5; mr.inputs[2].default_value = .62; b.L(nz.outputs[0], mr.inputs[0]); b.color = b.mix(b.math('MULTIPLY', mr.outputs[0], .55), b.color, rgb('ffe27a'))
add('rim', 'f29a10', .12, wear=0, grain=.8, ao=.2); add('pat', 'ffe88a', .3, wear=.4, wear_col='fff6cc', grain=.5); add('silver', 'cfd6de', .2, .6, wear=.3, wear_col='ffffff', grain=.35); add('gold', 'ffb02a', .26, .55, wear=.4, wear_col='fff0a8'); add('black', '161c2c', .5, wear=.25, wear_col='4a5a78', grain=.4); add('white', 'fffaf0', .75, wear=0, grain=.15, ao=.5); add('band', '2f7fe0', .42, wear=.4, wear_col='8cc4ff', grain=.4, ao=.4); add('leaf', '6cc02e', .5, wear=.2, wear_col='c8f07a', grain=1.2)
M = {k: v.finish() for k, v in P.items()}; obs = []


def butter():
    """A puddle 10 m across, 15 cm high at its thickest, with half a pat that hasn't melted yet."""
    m = Mesh(); N = 44; edge = lambda a: 4.62 + .34 * sin(3 * a + .4) + .22 * sin(5 * a + 2) + .1 * sin(9 * a)
    k = len(m.v); rows = ((1.0, -.02), (.962, .06), (.9, .125), (.78, .11), (.42, .07))
    for r, z in rows: m.v += [V((cos(a) * edge(a) * r, sin(a) * edge(a) * r, z + .02 * sin(a * 4 + r * 9) * (r < .9))) for a in np.linspace(0, tau, N + 1)[:-1]]
    c = len(m.v); m.v.append(V((0, 0, .08)))
    for i in range(len(rows) - 1):
        for j in range(N): q = lambda a, b: k + a * N + b % N; m.face((q(i, j), q(i, j + 1), q(i + 1, j + 1), q(i + 1, j)), M['rim' if i < 1 else 'butter'])
    for j in range(N): m.face((k + (len(rows) - 1) * N + j, k + (len(rows) - 1) * N + (j + 1) % N, c), M['butter'])
    for a, d, r in ((.3, 5.05, .3), (1.9, 4.95, .22), (3.4, 5.05, .34), (4.9, 4.9, .26), (5.5, 5.2, .15)): m.ball((cos(a) * d, sin(a) * d, .02), (r * 1.2, r, .1), M['butter'], 9, 4)
    for x, y, s, a in ((-.6, .5, 1, .4), (1.5, -1.3, .7, 1.2)): m.box((x, y, .12), (.62 * s, .42 * s, .16), M['pat'], .09, (.05, .04, a))
    return m.build('Thermidor_Butter')


def tray():
    m = Mesh(); m.lathe((0, 0, 0), Z, [(0, .26), (.012, .3), (.03, .42), (.06, .47), (.068, .455), (.035, .39), (.03, 0)], M['silver'], 16, True); m.tube([(cos(a) * .465, sin(a) * .465, .066) for a in np.linspace(0, tau, 17)[:-1]], .014, M['gold'], 3, closed=True)
    g = [[V((cos(a) * r * (1 + .05 * sin(a * 6)), sin(a) * r * (1 + .05 * sin(a * 6)), z + .018 * sin(a * 6 + 1) * (r > .3))) for a in np.linspace(0, tau, 19)] for r, z in ((.25, .05), (.385, .075))]; sheet(m, g[::-1], M['leaf'], .012)
    m.lathe((0, 0, .045), Z, [(0, .32), (.012, .335), (.03, .325), (.035, .305), (.13, .285), (.21, .225), (.265, .13), (.285, .04)], M['silver'], 16); m.lathe((0, 0, .325), Z, [(0, .05), (.02, .025), (.035, .045), (.062, .055), (.088, .035), (.095, 0)], M['gold'], 8); return m.build('Thermidor_Tray')


def bow():
    """The origin is the middle of the neck. Goes on the bone neck of a normal surfer."""
    m = Mesh(); R = [V((sin(a) * .245, -.02 - cos(a) * .225, 0)) for a in np.linspace(0, tau, 19)[:-1]]; m.tube(R, (.05, .02), M['white'], 6, axis=Z, k=.7, closed=True); c = V((0, -.275, -.012)); m.ball(c, (.04, .036, .045), M['black'], 8, 5, k=.8)
    for s in (-1, 1): m.tube([c + V((s * .02, 0, 0)), c + V((s * .075, -.004, .004)), c + V((s * .15, .006, .008)), c + V((s * .195, .024, .01)), c + V((s * .203, .028, .01))], [(.03, .022), (.05, .032), (.078, .034), (.082, .022), (.07, .008)], M['black'], 9, axis=Z, k=.75)
    return m.build('Thermidor_BowTie')


def band():
    """The rubber band that has just snapped off his claw. Flies away and spins, the origin is its middle."""
    m = Mesh(); q = curve([(-1.9, .2, .3), (-1.3, -.5, .1), (-.4, -.35, -.15), (.3, .45, 0), (1.1, .5, .2), (1.75, -.1, .1), (1.6, -.65, -.15), (1.1, -.6, -.2)], 3); n = len(q); m.tube(q, [(.3 * (1 if 0 < i < n - 1 else .75), .08) for i in range(n)], M['band'], 6, axis=Z, k=.6); return m.build('Thermidor_Band')


obs = [butter(), tray(), bow(), band()]
for o, k in zip(obs, (.5, 5, 5, .9)): o['texel'] = k
mt = bake_atlas('thermidor-props', obs, 1024, 16)
for i, o in enumerate(obs): del o['texel']; print(o.name, tri_count(o), [round(x, 2) for x in o.dimensions])
D.orphans_purge(do_recursive=True); S.name = 'thermidor-props'; bpy.ops.file.pack_all(); bpy.context.preferences.filepaths.save_version = 0; bpy.ops.wm.save_as_mainfile(filepath=HOME + '/thermidor-props.blend', compress=True); print('MB', os.path.getsize(HOME + '/thermidor-props.blend') / 1e6, 'T', time.time() - T0)
