# The kit of the first car weapons with an evolution's own atlas, plus the pose helpers of the super weapons. Metres, Z up, -Y forward.
# A script sets HOME (its evolution's folder) and ATLAS (the name of its maps) first. Shared by nest-egg and bubble-wrap.
import os
_K = os.path.dirname(os.path.abspath(__file__)) if '__file__' in globals() else os.getcwd()
_K = globals().get('KIT', _K); ART = os.path.normpath(os.path.join(_K, '..', '..', '..')); HOME = globals().get('HOME', os.path.dirname(_K)); ATLAS = globals().get('ATLAS', 'NestEgg')
def _read(path, start='', end=''):
    t = open(os.path.join(ART, path), encoding='utf8').read(); return t[t.index(start):t.index(end) if end else None]
def _swap(t, *pairs):
    for a, b in pairs:
        assert a in t, 'the shared kit has changed: ' + a
        t = t.replace(a, b)
    return t
exec(_swap(_read('weapons-and-items/source/kit.py'),
    ("SRC=os.path.dirname(os.path.abspath(__file__)) if '__file__' in globals() else os.getcwd()", "SRC=HOME+'/source'"),
    ("MATS=['paint','glow','glass','water']", "MATS=['paint','glow','glass']"),
    ("P,O,W=img('Arsenal_Paint'),img('Arsenal_ORM','Non-Color'),img('Arsenal_Water')", "P,O,W=img(ATLAS+'_Paint'),img(ATLAS+'_ORM','Non-Color'),None"),
    ("['M_Arsenal_Paint','M_Arsenal_Glow','M_Arsenal_Glass','M_Arsenal_Water']", "['M_%s_%s'%(ATLAS,k) for k in('Paint','Glow','Glass')]")))
exec(_read('super-weapons/source/kit.py', '# ---- from more-weapons: painted panels', 'QUAD={'))
exec(_read('super-weapons/source/pinball.py', '# ------------------------------------------------------------------ helpers', 'STRIPE=(('))
at = lambda c, M=I4, o=(0, 0, 0): Matrix.Translation(V(c) + V(o)) @ M @ Matrix.Translation(-V(c))
def ev(k): return Matrix.Scale(max(.002, k), 4)
