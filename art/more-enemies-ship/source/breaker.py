"""Builds tower-breaker-ship.blend with the desert's breaker.py. Only the gear is ours, and it is in lobsters.py. blender -b -P breaker.py"""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import borrow
from borrow import cut
gear = open(os.path.join(borrow.HERE, 'lobsters.py'), encoding='utf8').read()
borrow.run('breaker', [
    (cut('breaker', 'def sway(p):', '# ---------------------------------------------------------------- put together'), gear + '\n\n'),
    ('apron(g, 0); mitts(g, 0); egg(g, 0, HAIR)', 'bib(g, 0); lobsters(g, 0)'),
    ('apron(g, d); assert g.tris(); mitts(g, d); egg(g, d, own(OLD[d]))', 'bib(g, d); assert g.tris(); lobsters(g, d)'),
    ('-desert', '-ship')], globals())
