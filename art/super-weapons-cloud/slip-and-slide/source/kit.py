# The shared kit of the super weapons with this weapon's own atlas, plus the pose helpers from Pinball. Metres, Z up, -Y forward.
import os
_SRC = os.path.dirname(os.path.abspath(__file__)); ART = os.path.normpath(os.path.join(_SRC, '..', '..', '..')); SUPER = os.path.join(ART, 'super-weapons', 'source'); ATLAS = 'Slide'
def _shared(name, start='', end=''):
    t = open(os.path.join(SUPER, name), encoding='utf8').read(); return t[t.index(start):t.index(end) if end else None]
def _swap(t, *pairs):
    for a, b in pairs:
        assert a in t, 'the shared kit has changed: ' + a
        t = t.replace(a, b)
    return t
exec(_swap(_shared('kit.py'),
    ("'Super':'regions',", "'Super':'regions',ATLAS:'regions',"),
    ("MATS=['paint','glow','glass','water']", "MATS=['paint','glow','glass']"),
    ("P,O,W=img(ATLAS+'_Paint'),img(ATLAS+'_ORM','Non-Color'),img(SHEET)", "P,O,W=img(ATLAS+'_Paint'),img(ATLAS+'_ORM','Non-Color'),None"),
    ("+['M_Super_Water']", ""),
    ("os.path.join(os.path.dirname(ROOT),folder,file)", "os.path.join(ART,folder,file)"),
    ("os.path.join(os.path.dirname(ROOT),'surfers'", "os.path.join(ART,'surfers'")))
exec(_shared('pinball.py', '# ------------------------------------------------------------------ helpers', 'STRIPE=(('))
_t = open(os.path.join(ART, 'last-weapons', 'source', 'kit.py'), encoding='utf8').read(); exec(_t[_t.index('def reach('):_t.index('def walls(')])     # two-bone arms, from the vampire's own kit
