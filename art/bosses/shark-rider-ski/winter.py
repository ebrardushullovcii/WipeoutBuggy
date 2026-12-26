"""Winter clothes for the shark rider, who comes back halfway in the ski valley: python winter.py [front side bite beaten]

Reads ../shark-rider.blend and leaves it as it is. Princess gets a bobble hat, a scarf, skis on her fins, a runny nose that froze and snow on her back. Joanie gets ski goggles and a scarf.
Bones, clips and damage steps stay the same. The new colours go in an empty corner of her picture, so she's still one mesh with one paint.
Writes winter-clothes.blend (the new parts alone) and renders/. bake.py makes the game's meshes. One unit is a metre, forward is -Y."""
import sys
from pathlib import Path
HERE = Path(__file__).resolve().parent; ART = HERE.parents[1]; sys.path[:0] = [str(ART / 'map-redwater/look')]
import bpy, numpy as np
from brush import *

RED, CREAM, TEAL, YELLOW, PINK, NAVY, ICE, ICE2, SNOW, SHADE = 'e23a3a', 'fff3dc', '1fa7a0', 'ffb92e', 'ff4f8b', '20324d', 'a9dcf5', '6fb7ea', 'f6f8fc', 'bcd3f1'
CORNER, CELL, SIDE = (1776, 2400), 24, 8          # in her 4096 picture, from the top left: 8 x 8 flat colours that no part of her uses
colours = []


def cell(c):
    for i, k in enumerate(colours):
        if np.abs(k - c).max() < .04: return i
    if len(colours) == SIDE * SIDE: return int(np.argmin([np.abs(k - c).max() for k in colours]))
    colours.append(c); return len(colours) - 1


def knit(b, prof, n, col, M, bulge=.05):
    """A round knitted thing: every ring a row of stitches that stand out a little."""
    fat = []
    for (r0, z0), (r1, z1) in zip(prof, prof[1:]): fat += [(r0, z0), ((r0 + r1) / 2 + bulge, (z0 + z1) / 2)]
    b.lathe(fat + [prof[-1]], n, [c for c in col for _ in (0, 1)], M, True, (False, False))


def parts(k):
    """Everything she puts on, for lighter version k: the steps it's worn in, the bone or bones, and the shape."""
    n = (20, 12, 7)[k]; out = []
    def new(steps, bone): b = Batch(len(out) + 3); out.append((steps, bone, b)); return b
    # Princess: a bobble hat, pulled down between her ears
    b = new('012', lambda p: {'head': 1}); H = at(0, -3.45, 5.02) @ rot('X', 12)
    knit(b, [(1.62, -.1), (1.72, .16), (1.62, .42)], n, [CREAM, CREAM], H, .09)
    knit(b, [(1.55, .4), (1.5, .72), (1.36, 1.04), (1.14, 1.34), (.84, 1.6), (.44, 1.8), (.05, 1.88)], n, [RED, CREAM, TEAL, RED, CREAM, TEAL], H)
    b.lathe([(.05, 1.72), (.5, 1.86), (.66, 2.3), (.5, 2.74), (.05, 2.9)], max(6, n // 2), [CREAM], H)
    for i in range((60, 16, 0)[k]):                                       # tufts all around the bobble
        z = 1 - 2 * (i + .5) / (60, 16, 1)[k]; a = i * 2.39996; w = sqrt(1 - z * z); b.box((0, 0, .5), (.3, .3, .5 + .3 * ((i * .618) % 1)), CREAM if i % 3 else 'ffffff', H @ at(0, 0, 2.3) @ rot('Z', degrees(a)) @ rot('Y', degrees(acos(z)) + 14) @ rot('Z', i * 33), .08)
    # Her scarf goes right around, and one end trails along her side
    b = new('0123', lambda p: {'neck': 1} if p.y < -1.2 else {'neck': max(0, 1 - (p.y + 1.2) / 1.2), 'body': min(1, (p.y + 1.2) / 1.2)})
    m = (28, 16, 10)[k]; ring = [(2.72 * cos(tau * i / m), -1.7 + .1 * sin(tau * i * 3 / m), 2.3 + 2.68 * sin(tau * i / m)) for i in range(m + 1)]
    b.tube(ring, .34, (8, 6, 4)[k], [RED if (i // 2) % 2 else CREAM for i in range(m)], None, True, False)
    E = [(2.2, -1.7, 4.0), (2.55, -.8, 4.3), (2.75, .1, 4.25), (2.8, 1.0, 4.65), (3.0, 1.9, 4.6)]
    for i in range(4):
        p, q = V(E[i]), V(E[i + 1]); up = V((-.35, 0, .55)); b.ribbon([p - up, q - up], [p + up, q + up], RED if i % 2 else CREAM); b.ribbon([p + up + X * .07, q + up + X * .07], [p - up + X * .07, q - up + X * .07], RED if i % 2 else CREAM)
    if k < 2:
        for i in range(5): z = -.5 + i * .25; b.box((3.03 - z * .6, 2.08, 4.6 + z), (.09, .42, .12), YELLOW, None, .02)
    # Skis on both fins. Nobody has told her that she swims
    for f, side in ((1, 'L'), (-1, 'R')):
        b = new('0123', (lambda s: lambda p: {'sock_' + s: 1})(side)); M = at(f * 3.95, .1, .62) @ rot('Z', f * -4)
        b.box((0, 0, 0), (.62, 4.6, .13), TEAL if f > 0 else PINK, M, .03); b.box((0, .9, .08), (.4, 1.3, .05), YELLOW, M, .02); b.box((0, -.2, .12), (.78, .3, .34), NAVY, M, .05)
        tip = [(-2.26, .0), (-2.66, .1), (-2.98, .36), (-3.16, .74), (-3.2, 1.1)][::(1, 1, 2)[k]]; wide = [.31, .3, .26, .18, .06][::(1, 1, 2)[k]]
        for up in (.065, -.065): L, R = ([(q * w, y, z + up) for (y, z), w in zip(tip, wide)] for q in (-1, 1)); b.ribbon(*((L, R) if up < 0 else (R, L)), TEAL if f > 0 else PINK, M)
    # A cold: what ran out of her nose has frozen, and her eyebrows have too
    b = new('0123', lambda p: {'head': 1})
    for x, l in ((-.7, 1.75), (.7, 1.15)):
        b.lathe([(.02, -l), (.1, -l * .6), (.17, -.3), (.2, .0), (.15, .16), (.03, .24)], (9, 6, 4)[k], [ICE2, ICE2, ICE, ICE, ICE], at(x, -7.72, 3.14))
    b.lathe([(.03, -.55), (.12, -.2), (.15, .06), (.05, .16)], (8, 6, 4)[k], [ICE2, ICE, SNOW], at(2.3, -5.6, 4.9)); b.lathe([(.03, -.4), (.1, -.15), (.13, .06), (.05, .14)], (8, 6, 4)[k], [ICE2, ICE, SNOW], at(1.8, -5.75, 4.9))
    # Snow that stayed on her when she came up
    b = new('0123', lambda p: {'body': 1} if p.y < 3.2 else {'tail1': 1})
    r = Random(4)
    for x, y, z, s in ((.5, 1.9, 4.35, .85), (-.55, 2.35, 4.2, .7), (.1, 3.0, 4.15, .75), (-.2, 3.9, 3.95, .6), (.35, 4.6, 3.75, .5)):
        b.lathe([(s, -.3), (s * 1.08, -.02), (s * .86, s * .3), (s * .45, s * .5), (.02, s * .56)], (10, 7, 5)[k], [SHADE, SNOW, SNOW, SNOW], at(x, y, z) @ rot('X', -7) @ rot('Z', r.uniform(0, 90)), True, (False, False))
    # Joanie: goggles over the brim of her hat, and a scarf
    b = new('012', lambda p: {'r_hat': 1}); G = at(0, -.86, 7.62) @ rot('X', -14)
    b.tube([(.62 * cos(tau * i / n), .62 * sin(tau * i / n) + .56, 0) for i in range(n + 1)], .075, (6, 5, 4)[k], NAVY, G, True, False)
    for f in (-1, 1): b.lathe([(.25, 0), (.27, .1), (.2, .16), (.03, .18)], (12, 8, 6)[k], [YELLOW, PINK, 'ff86b0'], G @ at(f * .26, -.02, .02) @ rot('X', 90))
    b = new('0123', lambda p: {'r_chest': 1}); b.tube([(.36 * cos(tau * i / n), -.3 + .34 * sin(tau * i / n), 6.0 + .03 * sin(i * 2)) for i in range(n + 1)], .13, (7, 5, 4)[k], [YELLOW if i % 2 else TEAL for i in range(n)], None, True, False)
    b.box((.2, -.68, 5.72), (.2, .08, .5), TEAL, rot('Y', 0), .02)
    return out


def mesh(name, b, bone, paint):
    """One part, with its colours as places in her picture and its bones as groups."""
    me = bpy.data.meshes.new(name); me.from_pydata([tuple(v) for v in b.v], [], b.f); me.polygons.foreach_set('use_smooth', b.sm); uv = []
    for c in b.c:
        i = cell(np.mean(c, 0)); uv += [((CORNER[0] + (i % SIDE + .5) * CELL) / 4096, 1 - (CORNER[1] + (i // SIDE + .5) * CELL) / 4096)] * len(c)
    me.uv_layers.new(name='UVMap').data.foreach_set('uv', np.array(uv, 'f').ravel()); me.materials.append(paint); o = bpy.data.objects.new(name, me)
    for v in b.v and me.vertices:
        for g, w in bone(v.co).items():
            if w > 0: (o.vertex_groups.get(g) or o.vertex_groups.new(name=g)).add([v.index], w, 'REPLACE')
    return o


def dress():
    """In the open shark-rider.blend: adds all parts, and paints their colours into the picture. Gives them back by lighter version and damage steps."""
    paint = bpy.data.materials['shark-rider | atlas']; rig = bpy.data.objects['SR_Rig']; made = {}
    for k in range(3):
        for i, (steps, bone, b) in enumerate(parts(k)):
            o = mesh(f'SR_S{steps}_Ski{i}_LOD{k}', b, bone, paint); bpy.context.scene.collection.objects.link(o); o.parent = rig; o.modifiers.new('rig', 'ARMATURE').object = rig; made.setdefault(k, []).append(o)
    im = bpy.data.images['shark-rider_color']; a = np.empty(4096 * 4096 * 4, 'f'); im.pixels.foreach_get(a); a = a.reshape(4096, 4096, 4)
    for i, c in enumerate(colours): x, y = CORNER[0] + i % SIDE * CELL, CORNER[1] + i // SIDE * CELL; a[4096 - y - CELL:4096 - y, x:x + CELL, :3] = c
    im.pixels.foreach_set(a.ravel()); im.update(); return made


def main():
    bpy.ops.wm.open_mainfile(filepath=str(HERE.parent / 'shark-rider.blend'), load_ui=False); made = dress(); s = bpy.context.scene
    for k, L in made.items(): print('lighter version', k, sum(len(p.vertices) - 2 for o in L for p in o.data.polygons), 'new triangles')
    print(len(colours), 'colours')
    rig = bpy.data.objects['SR_Rig']
    for o in s.objects:
        if o.type == 'MESH': o.hide_render = not ('_LOD0' in o.name and '0' in o.name.split('_')[1])
    s.render.engine = 'CYCLES'; s.cycles.samples = 8; s.cycles.max_bounces = 3; s.cycles.use_denoising = True; s.render.resolution_x, s.render.resolution_y = 1100, 620; s.render.image_settings.file_format = 'JPEG'
    w = bpy.data.worlds.new('w'); w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (.55, .72, 1, 1); w.node_tree.nodes['Background'].inputs[1].default_value = .55; s.world = w
    sun = bpy.data.objects.new('sun', bpy.data.lights.new('sun', 'SUN')); sun.data.energy = 2.2; sun.data.angle = .1; sun.rotation_euler = (.8, .2, .7); s.collection.objects.link(sun)
    g = bpy.data.meshes.new('floor'); g.from_pydata([(-300, -300, 0), (300, -300, 0), (300, 300, 0), (-300, 300, 0)], [], [(0, 1, 2, 3)]); m = bpy.data.materials.new('snow'); m.use_nodes = True; m.node_tree.nodes['Principled BSDF'].inputs[0].default_value = (.62, .72, .88, 1); g.materials.append(m); s.collection.objects.link(bpy.data.objects.new('floor', g))
    cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); s.collection.objects.link(cam); s.camera = cam; s.view_settings.view_transform = 'Standard'
    for t in rig.animation_data.nla_tracks if rig.animation_data else (): t.mute = True
    def shot(name, clip, frame, p, to, lens, step='0'):
        for o in s.objects:
            if o.type == 'MESH' and o.name.startswith('SR_'): o.hide_render = not ('_LOD0' in o.name and step in o.name.split('_')[1])
        a = bpy.data.actions[clip]; rig.animation_data.action = a
        if a.slots: rig.animation_data.action_slot = a.slots[0]
        s.frame_set(frame); cam.location = p; cam.data.lens = lens; cam.rotation_euler = (V(to) - V(p)).to_track_quat('-Z', 'Y').to_euler(); s.render.filepath = str(HERE / 'renders' / name); bpy.ops.render.render(write_still=True)
    s.render.use_persistent_data = True; want = sys.argv[1:]
    shots = dict(front=('Swim', 10, (6.5, -17, 6.5), (0, -1.5, 3.4), 35), side=('Swim', 20, (15, -5, 7), (0, 1.5, 3), 32), bite=('Bite', 24, (8, -18, 5), (0, -3, 5), 28), beaten=('Wipeout', 120, (9, -15, 9), (0, -1, 2.5), 32, '3'))
    for n in want or shots: shot(n + '.jpg', *shots[n])
    #, 'Swim', 10, (6.5, -17, 6.5), (0, -1.5, 3.4), 35); shot('side.jpg', 'Swim', 20, (15, -5, 7), (0, 1.5, 3), 32); shot('bite.jpg', 'Bite', 24, (8, -18, 5), (0, -3, 5), 28); shot('beaten.jpg', 'Wipeout', 120, (9, -15, 9), (0, -1, 2.5), 32, '3')


if __name__ == '__main__': main()
