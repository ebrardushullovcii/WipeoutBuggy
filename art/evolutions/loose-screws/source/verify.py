"""Loads each .blend, then its GLB again, and compares triangles, materials, weights and every clip: python verify.py [loose-screws]"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
SOURCE = os.path.join(HERE, '..', '..', '..', 'super-weapons', 'source', 'verify.py')
SETS = [a for a in sys.argv[1:] if not a.startswith('-')] or ['loose-screws']

for name in SETS:
    # the check of the super weapons, on this folder, with the clips here that play once and our 24 frames a second
    code = open(SOURCE, encoding='utf8').read()
    code = code.replace("ONCE=(", "ONCE=('LetGo', 'ClipOn', 'Turn', 'Bend', 'Open', 'Shut',").replace("s.render.fps=30", "s.render.fps=24")
    code = code.replace("SET=sys.argv[-1]", "SET=%r" % name)
    if not os.path.exists('%s/../%s-lod1.glb' % (HERE, name)):
        code = code.replace("for l in(1,2):", "for l in():")
    print('OUT', name)
    exec(compile(code, 'verify', 'exec'), {'__file__': os.path.abspath(__file__), '__name__': 'verify'})
