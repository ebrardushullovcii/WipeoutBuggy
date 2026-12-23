"""Pictures on the coast map, with the stage of the last four weapons: same map, light, car and crowd.

python stage.py <evolution> <scene> [percent] [samples]     -> work/<scene>.png
Scenes are in <evolution>/source/scenes. Each names its stretch of road, which is cut out of the map once and kept in work.
"""
exec(open(__import__('os').path.join(__import__('os').path.dirname(__import__('os').path.abspath(__file__)), 'kit.py'), encoding='utf8').read())
SHOT, PCT, SPP = (ARGS[1:] + ['50', '24'][len(ARGS) - 2:])[:3]; PCT, SPP = int(PCT), int(SPP)
import time
D = bpy.data; SCENE = open(f'{HOME}/source/scenes/{SHOT}.py', encoding='utf8').read(); PL = [int(x) for x in SCENE.split('PLACE ')[1].split()[:2]]
CUT = WORK + '/place_%d_%d.blend' % tuple(PL); OUT = WORK; ROOT = LAST; NAME_ = NAME; NAME = SHOT
code = open(LAST + '/source/shot.py', encoding='utf8').read(); code = code[code.index('if not os.path.exists(CUT):'):code.index('SPOTS_={};RB_=1.3')]
# weapons come from their own folders, and our clips stand beside the older ones
code = code.replace("def weapon(file):\n c,o=bring(ROOT+'/%s.blend'%file", "def weapon(file,home=None):\n c,o=bring((home or HOME)+'/%s.blend'%file")
code = code.replace("ROOT+'/%s-last.blend'%kind):", "ROOT+'/%s-last.blend'%kind,*OURS[kind]):")
code = code.replace("gpu();S.render.engine='CYCLES'", "S.render.engine='CYCLES';S.cycles.device='CPU'")
EVO = ART + '/evolutions'; OURS = {'surfer': (EVO + '/static-cling/surfer-cling.blend', EVO + '/hall-of-mirrors/surfer-mirror.blend'), 'breaker': (EVO + '/static-cling/breaker-cling.blend',)}
materials_ = materials; exec(code)


def one(o, M):
    """The still mesh of one object, moved by M."""
    e = o.evaluated_get(bpy.context.evaluated_depsgraph_get()); m = D.meshes.new_from_object(e); m.transform(M @ e.matrix_world); return m


def fresh(roots, clip_, f):
    """Meshes of a piece in a pose. Tags everything first, or a part whose clips were all off keeps its old pose."""
    for o in roots.children_recursive: o.update_tag()
    S.frame_set(0); return piece(roots, clip_, f)


exec(SCENE)
