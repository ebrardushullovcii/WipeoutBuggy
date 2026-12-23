"""Loads each .blend, then its GLB files again, and compares triangles, materials, weights and every clip: python verify.py <folder> <name> ...
Uses the check of the super weapons."""
import os
import sys

EVO = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
HOME = os.path.join(EVO, sys.argv[1])
code = open(os.path.join(EVO, '..', 'super-weapons', 'source', 'verify.py'), encoding='utf8').read()
# our clips that play once, and 24 frames a second
code = code.replace("ONCE=(", "ONCE=('Dog_Bite','Shark_Bite','PaperDown','Arm_Throw','Arm_Grab','Bundle_Tie','Bundle_Open','Synchro_Leap','Pool_Open','Pool_Close','Surfer_Thrown',").replace('fps=30', 'fps=24')
for name in sys.argv[2:]:
    c = code.replace("SET=sys.argv[-1]", "SET=%r" % name)
    if not os.path.exists(os.path.join(HOME, name + '-lod1.glb')):
        c = c.replace("for l in(1,2):", "for l in():")
    print('OUT', name)
    exec(compile(c, 'verify', 'exec'), {'__file__': os.path.join(HOME, 'source', 'verify.py'), '__name__': 'verify'})
