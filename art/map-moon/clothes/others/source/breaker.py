"""Builds tower-breaker-moon.blend with the desert's breaker.py. The gear is in cheese.py, and the napkin is the dam's sign with another picture. blender -b -P breaker.py"""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import borrow
from borrow import cut
gear = cut('pyjamas', 'def sign(g, lod):', 'OUT = .09', borrow.DAM) + open(os.path.join(borrow.HERE, 'cheese.py'), encoding='utf8').read()
borrow.run('breaker', [
    (cut('breaker', 'def sway(p):', '# ---------------------------------------------------------------- put together'), gear + '\n\n'),
    (cut('breaker', 'def fist(p, n, w, m)', '\n'), "def fist(p, n, w, m): return (n in ('Salt tan', 'Sunburn') and all(sum(a for b, a in q.items() if b.startswith('hand')) > .5 for q in w)) or all(sum(a for b, a in q.items() if b.startswith('foot')) > .5 for q in w)      # bare hands and feet"),
    ('apron(g, 0); mitts(g, 0); egg(g, 0, HAIR)', 'sign(g, 0); rocks(g, 0); boots(g, 0); grater(g, 0, HAIR)'),
    ('apron(g, d); assert g.tris(); mitts(g, d); egg(g, d, own(OLD[d]))', 'sign(g, d); rocks(g, d); boots(g, d); grater(g, d, own(OLD[d]))'),
    ("NEW['bib']", "NEW['sign']"), ('-desert', '-moon')], globals())
