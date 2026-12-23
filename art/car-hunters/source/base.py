"""Shared set-up. Reads the coast's goose knight from ../../more-enemies/source through the loader of the desert enemies, and never changes either of them.
The loader takes its folders from __file__, so with ours it writes into this folder."""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE); ART = os.path.dirname(ROOT); LOADER = os.path.join(ART, 'more-enemies-desert', 'source', 'coast.py')
TEXT = open(LOADER, encoding='utf8').read(); FEW = 'for p in [c] + [c.lerp(a, .8) for a in q]:'; assert TEXT.count(FEW) == 1
# its test for faces that nobody can see tries five spots a face. That left a hole beside the knight's nose, so ours also tries the edges
exec(compile(TEXT.replace(FEW, 'for p in [c] + [c.lerp(a, k) for k in (.5, .8, .97) for a in q + [a_.lerp(b_, .5) for a_, b_ in zip(q, q[1:] + q[:1])]]:'), LOADER, 'exec'))
load('kids')
NAME = 'car-hunter'; PLACES = ('coast', 'desert', 'dam')


def grab(text, a, b): i = text.index(a); return text[i:text.index(b, i)]


def hunter(swaps=(), extra=None): return load('hunter', swaps, extra)
