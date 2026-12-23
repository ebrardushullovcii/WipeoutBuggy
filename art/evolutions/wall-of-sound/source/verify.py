"""Loads each .blend, then its GLB again, and compares triangles, materials, weights and every clip: python verify.py"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
SOURCE = os.path.join(HERE, '..', '..', '..', 'super-weapons', 'source', 'verify.py')

for name in sys.argv[1:] or ['wall-of-sound', 'surfer-hop', 'breaker-hop']:
    # the check of the super weapons, on this folder, at 24 frames per second and with the clips here that play once
    code = open(SOURCE, encoding='utf8').read()
    for a, b in (("ONCE=(", "ONCE=('Rise', 'Sink', 'Tower_A_Duck', 'Tower_B_Duck', 'Up',"), ("SET=sys.argv[-1]", "SET=%r" % name), ("render.fps=30", "render.fps=24")):
        assert a in code, a
        code = code.replace(a, b)
    if not os.path.exists('%s/../%s-lod1.glb' % (HERE, name)):
        code = code.replace("for l in(1,2):", "for l in():")
    print('OUT', name, flush=True)
    exec(compile(code, 'verify', 'exec'), {'__file__': os.path.abspath(__file__), '__name__': 'verify'})
