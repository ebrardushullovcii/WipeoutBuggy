"""Loads each .blend, then its GLB again, and compares triangles, materials, weights and every clip: python verify.py <name> [name ...]"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
SOURCE = os.path.join(HERE, '..', '..', '..', 'super-weapons', 'source', 'verify.py')

for name in sys.argv[1:]:
    # the check of the super weapons, on this folder, with the clips here that play once
    code = open(SOURCE, encoding='utf8').read()
    code = code.replace("ONCE=(", "ONCE=('Unfold','TurnSick','Full','Burst',").replace("SET=sys.argv[-1]", "SET=%r" % name)
    if not os.path.exists('%s/../%s-lod1.glb' % (HERE, name)):
        code = code.replace("for l in(1,2):", "for l in():")
    print('OUT', name)
    exec(compile(code, 'verify', 'exec'), {'__file__': os.path.abspath(__file__), '__name__': 'verify'})
