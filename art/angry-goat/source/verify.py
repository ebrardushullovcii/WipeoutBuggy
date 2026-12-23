"""Loads angry-goat.blend, then its GLB files again, and compares triangles, sizes, weights and every clip: python verify.py"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.argv = ['verify.py', 'angry-goat']
text = open(os.path.join(HERE, '..', '..', 'super-weapons', 'source', 'verify.py'), encoding='utf8').read()
a = text.index('ONCE=(') + 6                     # clips that play once do not have to meet their first frame
exec(text[:a] + "'_Land','_Butt','_Leave'," + text[a:])
