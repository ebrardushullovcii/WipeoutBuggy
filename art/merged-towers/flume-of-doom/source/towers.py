"""Gurgle and Kicker themselves, built by their own scripts in whirlpool-tower and ramp-tower. Nothing is written there.
Only what the merge changes is swapped in the text: his cistern pipes make room for the slide, and her megaphone hand is free for the rope."""
import os
import sys
import types

HERE = os.path.dirname(os.path.abspath(__file__)); ART = os.path.normpath(HERE + '/../../..'); MAPS = HERE + '/maps'
GRIP = (-4.35, -2.0, 12.35)                 # her right hand on the rope, seen from her own middle
OWN = ('kit', 'tiles', 'sheet', 'tiers', 'moves', 'ramp', 'save', 'stage', 'upgrades')


class Memory(dict):
    """Where a part was when its own tower was built. The part itself may be moved or thrown away afterwards."""
    def __init__(self, o): super().__init__({k: o[k] for k in o.keys()}); self.matrix_basis = o.matrix_basis.copy(); self.location = o.location.copy(); self.rotation_quaternion = o.rotation_quaternion.copy()


def swap(code, *pairs):
    for a, b in pairs:
        assert a in code, a[:60]
        code = code.replace(a, b)
    return code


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
        code = swap(open(src + '/build.py', encoding='utf8').read(),
            ("V((s*.95,2.68,1.9)),V((s*.95,2.68,4.6)),V((s*.95,2.8,5.6)),V((s*.95,3.3,7.0)),V((s*.95,3.62,8.2)),V((s*.95,3.7,9.2)),V((s*.95,3.7,CB+.1))",
             "V((s*2.12,2.2,1.9)),V((s*2.12,2.5,4.6)),V((s*2.12,2.8,5.6)),V((s*2.12,3.3,7.0)),V((s*2.0,3.62,8.2)),V((s*1.75,3.7,9.2)),V((s*1.6,3.7,CB+.1))"),
            ("level(z,.29,.22,gold,.04,14,V((s*.95,y,0))) for z,y in((2.6,2.68),(4.5,2.68),(9.3,3.7),(11.1,3.7))", "level(z,.29,.22,gold,.04,14,V((s*x,y,0))) for z,x,y in((2.6,2.12,2.28),(4.5,2.12,2.49),(11.1,1.63,3.7))"),
            ("curve(V((0,1.7,5.0)),V((0,3.1,4.9)),V((0,3.1,5.6)),V((0,3.3,7.0)),7)", "[V((0,3.45,5.4)),V((0,3.45,7.0))]"),       # his flush now feeds the slide
            ("box(V((0,3.7,10.1)),(2.4,.24,.24),brass,.04);box(V((0,2.7,3.6)),(2.4,.2,.2),brass,.04)", "box(V((0,3.7,10.1)),(3.6,.24,.24),brass,.04)"))
        g = {'__name__': 'gurgle', '__file__': src + '/build.py'}
        exec(compile(code, 'gurgle', 'exec'), g)
        import moves
        return g, moves


def kicker():
    src = ART + '/ramp-tower/source'
    with folder(src):
        import kit
        kit.SRC = MAPS                      # her two maps are only packed in ramp-tower.blend, maps.py takes them out
        g = {'__name__': 'kicker', '__file__': src + '/build.py'}
        exec('from kit import *', g); kit.MATS.clear(); kit.materials(); kit.start()
        code = open('kicker.py', encoding='utf8').read()
        a, b = code.index("MEG=V((-3.95"), code.index("# ---- the kid")
        code = code[:a] + "arm('KK_',-1,%r,(-4.9,1.4,8.8),(-.55,-.35,.75),(.45,-.9,.1),True)\n" % (GRIP,) + code[b:]
        for name, text in [('kicker', code)] + [(n, open(n + '.py', encoding='utf8').read()) for n in ('stunt', 'kickboxer', 'solid')]: exec(compile(text, name, 'exec'), g)
        import moves
        import bpy
        bpy.context.view_layer.update(); moves.setup(g); moves.rests(); moves.P = {n: Memory(o) for n, o in g['P'].items()}      # her moves also ask for upgrade parts that are not here
        return g, moves


def kit(tiles):
    """Kicker's mesh helpers once more, this time painting on the slide's own map."""
    forget(); sys.modules['tiles'] = tiles
    m = types.ModuleType('flume_kit'); file = ART + '/ramp-tower/source/kit.py'; m.__file__ = file; path = list(sys.path)
    exec(compile(swap(open(file, encoding='utf8').read(), ("leg_=T['leg'];", "")), file, 'exec'), m.__dict__); sys.path[:] = path
    forget(); return m
