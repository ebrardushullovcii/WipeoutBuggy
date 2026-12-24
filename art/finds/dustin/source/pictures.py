"""Pictures in the game's own coast. python pictures.py <waits|sucks> [percent] [samples] [folder]   ->   ../<folder>/coast-<name>.png
Map, light, car and crowd come from the stage of the super weapons (super-weapons/source/shot.py), which is only read."""
import os, sys, types
HERE = os.path.dirname(os.path.abspath(__file__)); HOME = os.path.dirname(HERE); ART_ = os.path.dirname(os.path.dirname(HOME)); SUPER = os.path.join(ART_, 'super-weapons', 'source')
name, percent, samples, folder = (sys.argv[1:] + ['50', '16', 'work'][len(sys.argv) - 2:])[:4]; sys.dont_write_bytecode = True; os.makedirs(os.path.join(HOME, folder), exist_ok=True)
try: import openvdb
except ImportError: sys.modules['openvdb'] = types.ModuleType('openvdb')      # only the bosses' own modelling needs it
script = open(os.path.join(SUPER, 'shot.py'), encoding='utf8').read(); script = script[:script.index("exec(open(ROOT_+'/source/scene_%s.py'")]
if not os.getenv('GPU'): script = script.replace("p.compute_device_type='METAL' if sys.platform=='darwin' else 'OPTIX'", "p.compute_device_type='NONE'").replace("cycles.device='GPU'", "cycles.device='CPU'")
script = script.replace("S.render.filepath='%s/%s/%s.png'%(ROOT_,WH,n)", "S.render.filepath='%s/%s/%s.png'%(HOME,WH,n)")
__file__ = os.path.join(SUPER, 'shot.py'); sys.argv = ['blender', '--', name, percent, samples, folder]; exec(script)

FILE = HOME + '/dustin.blend'; NORMAL = ART_ + '/weapons-and-items/items.blend'; SIZE, BIG = 1.7, 2.1      # the chest and Dustin, as big as in the game
def glowing(n, col, k):
    m = D.materials.new(n); m.use_nodes = True; p = m.node_tree.nodes['Principled BSDF']; p.inputs['Base Color'].default_value = (*col, 1); p.inputs['Emission Color'].default_value = (*col, 1); p.inputs['Emission Strength'].default_value = k; return m
def star_mesh():
    """Stands in for the game's XP star."""
    P = [(r * math.sin(a), 0, r * math.cos(a)) for i in range(10) for a, r in ((math.tau * i / 10, 1 if i % 2 == 0 else .5),)]; me = D.meshes.new('xp'); v = [(x, y, z) for y in (-.16, .16) for x, _, z in P] + [(0, -.34, 0), (0, .34, 0)]
    me.from_pydata(v, [], [f for i in range(10) for j in ((i + 1) % 10,) for f in ((i, j, 20), (10 + j, 10 + i, 21), (i, 10 + i, 10 + j, j))]); me.materials.append(glowing('xp', (1, .55, .05), .9)); return me
XP = star_mesh(); q = random.Random(9)
def xp(p, size): place(XP, Matrix.Translation(p) @ Matrix.Rotation(q.uniform(0, 6.28), 4, 'Z') @ Matrix.Rotation(q.uniform(-.5, .5), 4, 'Y') @ Matrix.Scale(size, 4))
if name == 'waits':      # the driver's view: Dustin on the right, a normal chest on the left
    stretch(3, 430, look=(11, 1.0, 1.9)); p = road(9.0, 3.6)[0]; to = CAM + n2 * 7
    place(still(FILE, 'Dustin_LOD0', 'Dustin_Idle', 12), facing(p, to) @ Matrix.Scale(BIG, 4))
    for o in ('LootBox_Mesh', 'LootBox_Shades'): place(still(NORMAL, o, 'Loot_Idle', 20), facing(road(10.5, -2.6)[0], CAM) @ Matrix.Scale(SIZE, 4))
    for i in range(16): a, k = i * 1.35, i / 16; xp(p + V((math.cos(a) * (.5 + 2.2 * k), math.sin(a) * (.5 + 2.2 * k), 2.9 + 5.5 * k)), .26)
    crowd(100, [(9.0, 3.6, 4), (10.5, -2.6, 3)], [(p + Z * 1.6, 2.6), (road(10.5, -2.6)[0] + Z, 1.6)], near=24, far=72); C = (CAM, on(*road(9, 1.0)[0].xy, 1.9), 30)
if name == 'sucks':      # on the roof, with all stars of the beach on their way
    stretch(3, 430, back=10.5, side=-4.6, up=4.6, look=(9, .5, 2.6)); M = CM @ Matrix.Translation((0, .25, 1.72)) @ Matrix.Scale(1.15 * 1.4, 4); place(still(FILE, 'Dustin_LOD0', 'Dustin_Suck_Loop', 6), M)
    end = M @ V((0, -.56, 2.1)); r = -d2
    for arm in range(5):
        far, side = ((34, -9), (40, 7), (26, 14), (22, -17), (48, -1))[arm]; a0 = on(*(j + r * far + n2 * side).xy, .6)
        for i in range(15):
            u = (i + .5 * (arm % 2)) / 15; w = a0 + (end - a0) * u * u; d = (end - a0).normalized(); x = Z.cross(d).normalized(); y = d.cross(x); w += Z * 5.2 * math.sin(math.pi * u) + (x * math.cos(u * u * 11 + arm) + y * math.sin(u * u * 11 + arm)) * 2.0 * math.sin(math.pi * u); xp(w, .46 - .2 * u)
    crowd(120, [(0, 0, 5)], [(M.translation + Z * 1.4, 3.4)], near=16, far=72); C = (CAM, M.translation + Z * 1.9 + r * 2, 30)
shots([('coast-' + name, C[0], C[1], C[2], -.35)])
