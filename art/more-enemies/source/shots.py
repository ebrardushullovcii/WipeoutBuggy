"""Stills. blender -b -P shots.py -- lineup|kite|hunter|carrier|small [percent] [samples] [out folder]
Borrows the stage, coast map helpers, buggy and water effects from ../bosses/source, and never changes them."""
import sys, os, importlib.util
HERE = os.path.dirname(os.path.abspath(__file__)); BOSS = os.path.join(os.path.dirname(os.path.dirname(HERE)), 'bosses', 'source')
q = importlib.util.spec_from_file_location('mykit', os.path.join(HERE, 'kit.py')); my = importlib.util.module_from_spec(q); q.loader.exec_module(my)
sys.path.insert(0, BOSS); NAME = sys.argv[sys.argv.index('--') + 1]
t = open(os.path.join(BOSS, 'shots.py'), encoding='utf8').read(); t = t[:t.index("exec(open(os.path.join(ROOT, 'source', 'scenes.py'))")]
t = t.replace("sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))\n", '', 1); sys.path = [BOSS] + [x for x in sys.path if os.path.abspath(x or '.') != HERE]
t = t.replace("COAST = NAME in ('van', 'giant')", "COAST = NAME != 'lineup'").replace("import anim\n", "import anim\nROOT = my.ROOT; gpu = my.gpu\n", 1).replace("OUT = os.path.join(ROOT, a[3] if len(a) > 3 else 'work')", "OUT = os.path.join(ROOT, a[3] if len(a) > 3 else 'work')")
exec(compile(t, 'boss shots', 'exec'))


LOOK_ = {}


def enemy(name, clip, frame, loc, ang, look='', **k):
    """One of ours, frozen at a frame counted from 1."""
    obs = source('more-enemies/%s.blend' % name, name); arm = next(o for o in obs if o.type == 'ARMATURE'); my.use(arm, clip, frame); body = next(o for o in obs if o.name.endswith('_LOD0')); e = empty(loc, ang, **k); o, = put(snap([body]), e)
    if look:
        k = name + '-' + look
        if k not in LOOK_:
            with D.libraries.load(os.path.join(ROOT, name + '.blend')) as (x, y): y.materials = [k]
            LOOK_[k] = y.materials[0]; LOOK_[k].use_fake_user = True
        m = LOOK_[k]; o.data.materials.clear(); o.data.materials.append(m)
    return e


exec(open(os.path.join(HERE, 'scenes.py'), encoding='utf8').read())
