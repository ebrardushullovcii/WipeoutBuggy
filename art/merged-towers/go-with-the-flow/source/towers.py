"""Gurgle and Max themselves, built by their own scripts in whirlpool-tower and speaker-tower. Nothing is written there.
Gurgle grows a bit. Max keeps his head and gets a bathrobe, slippers and two new arms."""
import os
import sys
import types

HERE = os.path.dirname(os.path.abspath(__file__)); ART = os.path.normpath(HERE + '/../../..'); MAPS = HERE + '/maps'
OWN = ('kit', 'tiles', 'sheet', 'tiers', 'moves', 'save', 'stage', 'upgrades')
BIG = 1.32                                                   # Gurgle, against his own tower
GURGLE_AT = (-3.0, .7, .46); MAX_AT = (10.0, .5, .95); MAX_TURN = -14   # Max looks a little towards him
ALIAS = dict(lining='towelblue', suitdark='towelblue', suit='towel', bubble='foam')


class Memory(dict):
    """Where a part was when its own tower was built. The part itself may be moved or thrown away afterwards."""
    def __init__(self, o): super().__init__({k: o[k] for k in o.keys()}); self.matrix_basis = o.matrix_basis.copy(); self.location = o.location.copy(); self.rotation_quaternion = o.rotation_quaternion.copy()


class folder:
    """Both towers call their files kit.py, moves.py and so on, so each one gets its own turn."""
    def __init__(self, path): self.path = path

    def __enter__(self): forget(); sys.path.insert(0, self.path); self.cwd = os.getcwd(); os.chdir(self.path)

    def __exit__(self, *a): os.chdir(self.cwd); sys.path[:] = [p for p in sys.path if os.path.abspath(p) != self.path]; forget()


def forget():
    for n in OWN: sys.modules.pop(n, None)


def gurgle():
    src = ART + '/whirlpool-tower/source'
    with folder(src):
        g = {'__name__': 'gurgle', '__file__': src + '/build.py'}; exec(compile(open(src + '/build.py', encoding='utf8').read(), 'gurgle', 'exec'), g)
        import moves
        return g, moves


def kit(tiles, P):
    """Max's mesh helpers once more, this time painting on the spa's own map. Both kits put their parts into the same list P."""
    forget(); sys.modules['tiles'] = tiles; path = list(sys.path); m = types.ModuleType('flow_kit'); m.__file__ = ART + '/speaker-tower/source/kit.py'
    exec(compile(open(m.__file__, encoding='utf8').read(), m.__file__, 'exec'), m.__dict__); sys.path[:] = path; forget(); m.P = P
    m.REG.update({a: m.REG[b] for a, b in ALIAS.items()}); return m


def speaker(flow):
    """His head comes from figure.py as it is. The robe and the arms come from the same functions, but with the spa's kit."""
    src = ART + '/speaker-tower/source'
    with folder(src):
        import kit as own
        import moves
        own.P = flow.P; own.MATS.clear(); own.materials(); own.start(); code = compile(open('figure.py', encoding='utf8').read(), 'figure.py', 'exec')
        a = {'__name__': 'max'}; a.update({k: v for k, v in own.__dict__.items() if not k.startswith('__')}); exec(code, a)
        b = {'__name__': 'robe'}; b.update({k: v for k, v in flow.__dict__.items() if not k.startswith('__')}); exec(code, b)
        exec(compile(open(HERE + '/robe.py', encoding='utf8').read(), 'robe.py', 'exec'), dict(a=types.SimpleNamespace(**a), b=types.SimpleNamespace(**b), P=flow.P))
        return a, b, moves
