"""Pictures in the game's own coast, from the driver's seat and from the road.
python pictures.py <chase|front|caught|dig> [percent] [samples] [folder]   ->   ../<folder>/coast-<name>.png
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

RUN = HOME + '/runaway-chest.blend'; NORMAL = ART_ + '/weapons-and-items/items.blend'; SIZE = 1.7      # the size of a normal chest in the game
def chest(clip, frame, m, side, to, lod=0):
    """All parts of one moment. to: the point the chest looks at."""
    p = road(m, side)[0]; M = (lay(p, V(to) - p, 3.) if clip in ('Chest_Spilled', 'Chest_Dig') else facing(p, to)) @ Matrix.Scale(SIZE, 4)      # what lies on the ground tilts with it
    for o, only in (('RunawayChest', None), ('Spill', ('Chest_Trip', 'Chest_Spilled')), ('Sand', ('Chest_Dig',))):
        if only is None or clip in only: place(still(RUN, '%s_LOD%d' % (o, lod), clip, frame), M)
    return M
def normal(m, side):
    for o in ('LootBox_Mesh', 'LootBox_Shades'): place(still(NORMAL, o, 'Loot_Idle', 20), facing(road(m, side)[0], CAM) @ Matrix.Scale(SIZE, 4))
stretch(3, 430, look=(11, 1.0, 1.9)); f = -d2
if name == 'chase':          # the driver's view: it cuts across the road, the normal chest stands on the right
    p = road(9.5, -2.6)[0]; chest('Chest_Run', 7, 9.5, -2.6, p + f * .8 - n2 * 5 + d2 * 3.2); normal(12.5, 5.0)
    crowd(110, [(9.5, -2.6, 3.4), (12.5, 5.0, 2.4)], [(p + Z * 2.4, 3.0), (road(12.5, 5.0)[0] + Z, 1.6)], near=24, far=72); C = (CAM, on(*road(9, .4)[0].xy, 1.9), 30)
if name == 'front':          # from the road, with the buggy right behind it
    p = road(9.5, -.9)[0]; chest('Chest_Run', 7, 9.5, -.9, p + f * 8 + n2 * 2.0)
    CAM = on(*road(20.5, 3.0)[0].xy, 2.3); C = (CAM, on(*road(6.5, .35)[0].xy, 2.35), 36); q = random.Random(5)
    for i in range(26): w = on(*(j + d2 * q.uniform(9, 46) + n2 * q.uniform(-7, 7)).xy); place(look(deal(w, q), 'Run', 1 + 3 * q.randrange(8), 1), facing(w, j + f * 40))
if name == 'caught':         # what the player sees while the game stands still and the cards are up
    p = road(10.5, .3)[0]; chest('Chest_Spilled', 19, 13.6, .3, j + n2 * 1.5); crowd(110, [(12, .3, 7)], [(road(12, .3)[0] + Z, 4.6)], near=22, far=66); C = (CAM, on(*road(10, .3)[0].xy, 1.1), 34)
if name == 'dig':
    chest('Chest_Dig', 76, 10.5, .4, CAM); crowd(110, [(10.5, .4, 4.5)], [(road(10.5, .4)[0] + Z * 1.6, 2.6)], near=24, far=72); C = (CAM, on(*road(10, .4)[0].xy, 1.4), 38)
shots([('coast-' + name, C[0], C[1], C[2], -.35)])
