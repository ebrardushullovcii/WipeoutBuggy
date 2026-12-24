"""The snow: paint for every square metre, crisp lines for the pistes and jumps, and a material that draws the fine things.

Nothing here moves a point. The ground keeps its shape to the millimetre, and the layout's own colours stay in a layer called Kind, because
the game's export sorts the ground into grass and dirt by them, and with it how the car grips.

Dye        the paint. Its alpha is how smoothly a piste is groomed: 1 on the piste, 0 in deep snow
Piste      u: metres to the left or right of the nearest piste. v: metres along it, plus 1000 for every piste before it
Jumps      u: how far from the middle of the nearest round jump, 1 at its foot. v: metres uphill from the lip of a slope or the ski jump, 900 elsewhere"""
import numpy as np
from math import *
from scipy.ndimage import gaussian_filter
from scipy.spatial import cKDTree
from brush import *

PISTE = ['2f86ea', 'e8323c', '2b3040', 'f2b01e']                  # blue, red, black, and yellow for the one nobody has named
ORANGE, CREAM = 'ff7a26', 'fff6e6'


def ease(a, b, x): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)


def paint(Z, land, plan):
    X0, X1, Y0, Y1 = plan['extent']; Y, X = np.mgrid[Y0:Y1 + 1, X0:X1 + 1].astype(float); Z = Z.astype(float)

    def noise(size, seed): n = gaussian_filter(np.random.default_rng(seed).normal(size=Z.shape), size, mode='wrap'); return n / n.std()
    A, B_, C_, D_ = noise(17, 1), noise(6, 2), noise(2.4, 3), noise(.8, 4); fine = .6 * C_ + .4 * D_
    gy, gx = np.gradient(gaussian_filter(Z, 1.)); wide = gaussian_filter(Z, 7); hollow = ease(.15, 1.7, wide - Z); crest = ease(.1, 1.2, Z - gaussian_filter(Z, 4)); away = ease(-.02, .4, gx * .62 + gy * .5)
    C = np.zeros((*Z.shape, 3))

    def dye(c, w=1): C[:] += np.clip(np.asarray(w, float), 0, 1)[..., None] * (rgb(c) - C)
    dye('dfe8f4'); dye('b9cfee', .8 * hollow); dye('c3d6f1', .55 * away); dye('fbf6ee', .85 * crest); dye('cddcf2', .3 * ease(0, 1.5, A + .3 * fine)); dye('f0f1f3', .3 * ease(.2, 1.6, -A + .4 * B_))
    # The way of the snowman's head: a groove in blue shade
    dye('b4ccec', .75 * ease(9, 5, land['d_ring'] + .8 * C_)); groomed = np.zeros(Z.shape)
    # Loaded slopes: fresh, untouched, a little bluer, so you see from anywhere where the snow is waiting
    lip = np.full(Z.shape, 900.)
    for q in plan['slopes']:
        c, d = cos(radians(q['deg'])), sin(radians(q['deg'])); u = q['lip'] - (X * c + Y * d); side = q['wide'] / 2 - abs(Y * c - X * d); a, b = q['snow']
        on = ease(-1, 3, np.minimum(side, np.minimum(u - a, q['foot'] - u)) + .7 * C_); dye('d3e6fb', .9 * on); dye('eef5fd', .5 * on * ease(.2, 1.5, B_)); dye('5f9fe6', .9 * ease(1.6, .4, abs(u - a - 1.2 * np.sin(Y * c * .3 - X * d * .3))) * ease(-1, 1, side))
        long, over = (60, 8) if 'Ski' in q['name'] else (12, 0); jump = (side + over > 0) & (u < 1) & (u > -long); lip[jump] = -u[jump]; dye('eaf0f8', .9 * jump); groomed = np.maximum(groomed, jump * 1.)
    # Pistes, with a bank of pushed snow on both sides
    lines = [np.array(q)[:, :2] for q in plan['roads']]; road = np.full(Z.shape, 1e9); U = np.zeros(Z.shape); V_ = np.zeros(Z.shape)
    for k, q in enumerate(lines):
        dist, i = cKDTree(q).query(np.stack((X, Y), -1)); t = np.gradient(q, axis=0); t /= np.linalg.norm(t, axis=1)[:, None]; s = np.r_[0, np.cumsum(np.hypot(*np.diff(q, axis=0).T))]
        side = t[i, 0] * (Y - q[i, 1]) - t[i, 1] * (X - q[i, 0]); near = dist < road; road[near] = dist[near]; U[near] = (np.sign(side) * dist)[near]; V_[near] = (s[i] + 1000 * k)[near]
    on = ease(8.2, 6.6, road); dye('fbf8f3', .7 * ease(2.2, .6, abs(road - 9)) * (.6 + .4 * ease(-1, 1, C_))); dye('c9daef', on); dye('dbe6f4', .5 * on * ease(-.3, 1.4, B_)); groomed = np.maximum(groomed, on)
    # The tank's yard: driven flat, a little sand on it for grip
    r = np.hypot(X, Y); yard = ease(38, 32, r + 1.5 * C_); dye('d6dfea', .9 * yard); dye('d9c9ae', .55 * ease(24, 17, r + 2.5 * C_) * ease(-1.3, .8, C_)); groomed = np.maximum(groomed, .8 * yard)
    x, y, a, d = plan['rink']; q = np.hypot((X - x) / a, (Y - y) / d); dye('fbf9f5', .9 * ease(1.17, 1.09, q)); dye('a9d8ee', ease(1.03, .99, q)); groomed *= ease(1., 1.1, q)
    ring = np.full(Z.shape, 9.)
    for x, y, _ in plan['kickers']: ring = np.minimum(ring, np.hypot(X - x, Y - y) / 12)
    dye('eef3f9', .9 * ease(1.05, .95, ring))
    for x, y, _ in plan['igloos']: q = np.hypot(X - x, Y - y); dye('fbf8f3', .5 * ease(2.6, .3, abs(q - 16.2))); dye('9fc3ea', .9 * ease(16.4, 12.6, q))
    C *= (1 + .012 * fine)[..., None]; return np.clip(C, 0, 1), np.clip(groomed, 0, 1), np.stack((U, V_), -1), np.stack((ring, lip), -1)


def apply(o, plan, land, mat):
    me = o.data; n = len(me.vertices); co = np.empty(n * 3, 'f'); me.vertices.foreach_get('co', co); Z = land['z']; assert abs(co[2::3] - Z.ravel()).max() < 1e-3, 'work/map.npz belongs to another version of the ground'
    old = me.color_attributes['Dye']; old.name = 'Kind'; C, G, P, J = paint(Z, land, plan); new = me.color_attributes.new(name='Dye', type='BYTE_COLOR', domain='POINT'); new.data.foreach_set('color', np.c_[C.reshape(-1, 3) ** 2.2, G.ravel()].astype('f').ravel())
    me.color_attributes.active_color = new; me.color_attributes.render_color_index = me.color_attributes.find('Dye'); at = np.empty(len(me.loops), 'i'); me.loops.foreach_get('vertex_index', at)
    for name, q in (('Piste', P), ('Jumps', J)): me.uv_layers.new(name=name).data.foreach_set('uv', q.reshape(-1, 2)[at].astype('f').ravel())
    me.materials.clear(); me.materials.append(mat); me.update()


def material():
    """What Game/Tools/shaders/ski_ground.hlsl does in the game, for the pictures."""
    m = bpy.data.materials.new('Ski valley • snow'); m.use_nodes = True; E.nt = m.node_tree; b = m.node_tree.nodes['Principled BSDF']; b.inputs['Roughness'].default_value = .7; b.inputs['Specular IOR Level'].default_value = .3
    P = E(E.node('ShaderNodeNewGeometry').outputs['Position']); px, py, pz = split(P); v = E.node('ShaderNodeVertexColor', layer_name='Dye'); dye, alpha = E(v.outputs[0]), E(v.outputs[1]); far = E(E.node('ShaderNodeCameraData').outputs['View Distance'])
    uv = lambda k: split(E(E.node('ShaderNodeUVMap', uv_map=k).outputs[0]))[:2]; (u, along), (ring, lip) = uv('Piste'), uv('Jumps'); absolute = lambda a: E.m('ABSOLUTE', a); within = lambda x, a, w, soft: 1. - smooth(w, w + soft, absolute(x - a))
    mid, fine = noise(P, .5), noise(P, 8.); stroke = noise(vec(px * .5 + py * .28, py * .09 - px * .05, 0.), 1., 2.2)
    # Deep snow: long drifts along the wind. Groomed snow: ridges along the piste. Both fade out before they can flicker
    deep = 1. - smooth(.3, .8, alpha); groove = fsin(u * 14.) * smooth(.75, .95, alpha) * (1. - smooth(14., 48., far)); col = times(dye, .965 + stroke * .07); col = lerp(col, 'b7cdee', smooth(.52, .72, stroke) * deep * .30); col = times(col, 1. - .05 * (.5 - groove * .5) * smooth(.75, .95, alpha))
    edge = within(absolute(u), 6.85, .22, .06) * (1. - smooth(30., 34., absolute(u)))
    which = E.m('FLOOR', along * .001 + .0005); paint_ = lerp(lerp(lerp(PISTE[0], PISTE[1], E.m('GREATER_THAN', which, .5)), PISTE[2], E.m('GREATER_THAN', which, 1.5)), PISTE[3], E.m('GREATER_THAN', which, 2.5)); col = lerp(col, paint_, edge * smooth(.42, .5, mid + .1) * .85)
    # Round jumps wear two orange rings, lips an orange edge and arrows of paint before it
    col = lerp(col, ORANGE, within(ring, .80, .045, .008)); col = lerp(col, ORANGE, within(ring, .34, .03, .008)); col = lerp(col, '4d9be8', within(ring, .57, .012, .006) * .8)
    col = lerp(col, ORANGE, within(lip, 1.2, .9, .1)); bars = smooth(.1, .3, fsin(lip * 1.05)) * (1. - smooth(14., 15., absolute(lip - 2.))); col = lerp(col, '4d9be8', smooth(.55, .6, bars) * smooth(2.4, 2.6, lip) * .75)
    E.put(b.inputs['Base Color'], col); n = E.node('ShaderNodeBump'); n.inputs['Strength'].default_value = .55; n.inputs['Distance'].default_value = .3; E.put(n.inputs['Height'], groove * .13 + stroke * deep * 1.1 + fine * .08); E.nt.links.new(n.outputs[0], b.inputs['Normal'])
    return m
