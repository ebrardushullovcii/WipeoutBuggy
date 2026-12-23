"""Pictures on the coast map: python run.py stage <scene> [percent] [samples]. Uses the stage of more-weapons, so map, light, car and crowd are the same.
The scene is scene_<scene>.py next to this file. Nothing outside this folder is written."""
name = ARGS_[0]; mine = HERE; ROOT_E = ROOT; os.makedirs(ROOT_E + '/work', exist_ok=True)
text = open(MORE + '/shot.py', encoding='utf8').read()
text = text.replace("SRC+'/shots/%s.py'%NAME", "mine+'/scene_%s.py'%NAME").replace("CUT=ROOT+'/work/", "CUT='/tmp/").replace("OUT=ROOT+'/'+", "OUT=ROOT_E+'/'+").replace("k='METAL' if sys.platform=='darwin' else 'OPTIX'", "k='NONE'")
__file__ = MORE + '/shot.py'


def evolved(file, mesh, clip_, f):
    """A posed piece of one of the evolutions, standing at its own origin"""
    c, o = bring(file, lambda n: not n.startswith(('Key', 'Rim', 'Fill')) and '_LOD' not in n); m = next(x for x in o if x.name.split('.')[0] == mesh); r = m
    while r.parent: r = r.parent
    for x in o: x.hide_render = False
    ms = still([x for x in o if x == m or x.type == 'ARMATURE' or x == r], clip_, f, r); drop(c); return ms


exec(text)
