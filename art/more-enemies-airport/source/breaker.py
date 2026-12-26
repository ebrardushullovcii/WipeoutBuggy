"""Builds tower-breaker-airport.blend with the desert's breaker.py. Only the gear is ours, and it is in fists.py. blender -b -P breaker.py"""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import borrow
from borrow import cut
gear = open(os.path.join(borrow.HERE, 'fists.py'), encoding='utf8').read()
borrow.run('breaker', [
    (cut('breaker', 'def sway(p):', '# ---------------------------------------------------------------- put together'), gear + '\n\n'),
    ('apron(g, 0); mitts(g, 0); egg(g, 0, HAIR)', 'sign(g, 0); cases(g, 0); cans(g, 0, HAIR)'),
    ('apron(g, d); assert g.tris(); mitts(g, d); egg(g, d, own(OLD[d]))', 'sign(g, d); cases(g, d); cans(g, d, own(OLD[d]))'),
    ("NEW['bib']", "NEW['sign']"), ('-desert', '-airport')], globals())
