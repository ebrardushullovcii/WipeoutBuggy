"""Loads a .blend, then its GLB again, and compares triangles, materials, weights and every clip: python verify.py joyride [file]"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__)); HOME = os.path.join(os.path.dirname(os.path.dirname(HERE)), sys.argv[1]); FILE = sys.argv[-1]
SOURCE = os.path.join(HERE, '..', '..', '..', 'super-weapons', 'source', 'verify.py')
# the check of the super weapons, on this folder, with the clips here that play once
code = open(SOURCE, encoding='utf8').read().replace("ONCE=(", "ONCE=('Scoop','Tip','Rise','Gulp','Leave',").replace("SET=sys.argv[-1]", "SET=%r" % FILE)
if not os.path.exists('%s/%s-lod1.glb' % (HOME, FILE)): code = code.replace("for l in(1,2):", "for l in():")
exec(compile(code, 'verify', 'exec'), {'__file__': HOME + '/source/verify.py', '__name__': 'verify'})
