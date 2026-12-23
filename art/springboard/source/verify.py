"""Loads a .blend, then its GLB again, and compares triangles, sizes, weights and every clip: python verify.py springboard|aim"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
text = open(os.path.join(HERE, '..', '..', 'super-weapons', 'source', 'verify.py'), encoding='utf8').read()
a = text.index('ONCE=(') + 6                     # clips that play once do not have to meet their first frame
text = text[:a] + "'_Out','_Fling','_Flick','_Away'," + text[a:]
__file__ = os.path.abspath(__file__)
exec(text)
