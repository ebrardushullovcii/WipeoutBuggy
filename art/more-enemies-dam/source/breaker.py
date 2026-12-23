"""Builds tower-breaker-dam.blend with the desert's breaker.py. Only the gear is ours, and it is in pyjamas.py. blender -b -P breaker.py"""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import borrow
from borrow import cut
gear = open(os.path.join(borrow.HERE, 'pyjamas.py'), encoding='utf8').read()
borrow.run('breaker', [
    (cut('breaker', 'def sway(p):', '# ---------------------------------------------------------------- put together'), gear + '\n\n'),
    (cut('breaker', 'def fist(p, n, w, m)', '\n'), "def fist(p, n, w, m): return (n in ('Salt tan', 'Sunburn') and all(sum(a for b, a in q.items() if b.startswith('hand')) > .5 for q in w)) or all(sum(a for b, a in q.items() if b.startswith('foot')) > .5 for q in w)      # bare hands and feet"),
    ('apron(g, 0); mitts(g, 0); egg(g, 0, HAIR)', 'sign(g, 0); pillows(g, 0); slippers(g, 0); nightcap(g, 0, HAIR)'),
    ('apron(g, d); assert g.tris(); mitts(g, d); egg(g, d, own(OLD[d]))', 'sign(g, d); pillows(g, d); slippers(g, d); nightcap(g, d, own(OLD[d]))'),
    ("('Sunlit locks', 'Roots')", "('Sunlit locks', 'Roots', 'Racing stripes')"),      # the nightcap goes over his headband too
    ("NEW['bib']", "NEW['sign']"), ('-desert', '-dam')], globals())
