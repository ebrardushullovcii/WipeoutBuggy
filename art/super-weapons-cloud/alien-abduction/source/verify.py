"""Loads each .blend, then its GLB again, and compares triangles, materials, weights and every clip: python verify.py [alien-abduction] [surfer-abducted]"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
SOURCE = os.path.join(HERE, '..', '..', '..', 'super-weapons', 'source', 'verify.py')
SETS = [a for a in sys.argv[1:] if not a.startswith('-')] or ['alien-abduction']

for name in SETS:
    # the check of the other super weapons, on this folder, with the clips here that play once
    code = open(SOURCE, encoding='utf8').read()
    code = code.replace("ONCE=(", "ONCE=('Leave','Call',")
    code = code.replace("SET=sys.argv[-1]", "SET=%r" % name)
    if not os.path.exists('%s/../%s-lod1.glb' % (HERE, name)):
        code = code.replace("for l in(1,2):", "for l in():")
    print('OUT', name)
    exec(compile(code, 'verify', 'exec'), {'__file__': os.path.abspath(__file__), '__name__': 'verify'})
