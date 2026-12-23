"""Loads a .blend, then its GLB again, and compares triangles, sizes, weights and every clip: python verify.py nanas-handbag|grandpas-nap|surfer-tug"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
text = open(os.path.join(HERE, '..', '..', 'super-weapons', 'source', 'verify.py'), encoding='utf8').read()
a = text.index('ONCE=(') + 6                     # clips that play once do not have to meet their first frame
text = text[:a] + "'_Drop','_Land','_PopOut','_Burst','_Gone','_Wake','_Shout','_Fold'," + text[a:]
if not os.path.exists('%s/../%s-lod1.glb' % (HERE, sys.argv[-1])):       # the surfer clip has no lighter versions
    text = text.replace('for l in(1,2):', 'for l in():')
__file__ = os.path.abspath(__file__)
exec(text)
