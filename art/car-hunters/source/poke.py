"""Plays every frame of every clip and measures how deep the new gear goes into the goose, its rider and itself: poke.py -- desert|dam
The measuring is that of ../../more-enemies-desert/source/poke.py. Numbers are cm, at the frame where it is worst."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); place = sys.argv[-1]
import base, geese
t = open(os.path.join(base.ART, 'more-enemies-desert', 'source', 'poke.py'), encoding='utf8').read()
PAIRS_ = {'desert': 'noodle-beak noodle-ears noodle-goose noodle-humps noodle-helmet noodle-wings humps-knight humps-helmet humps-wings helmet-wings saddle-wings saddle-legs ears-beak', 'dam': 'noodle-beak noodle-goose noodle-wreath noodle-helmet noodle-wings wreath-knight wreath-beak wreath-wings wreath-boots wreath-helmet helmet-wings helmet-knight saddle-wings saddle-boots boots-goose'}[place]
for a, b in (('sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))\nimport coast', 'import base as coast'), ("'breaker': 'tower-breaker'}[which]", "'breaker': 'tower-breaker', place: 'car-hunter'}[which]"), ("E = __import__({'kite': 'vulture', 'carrier': 'cactus'}.get(which, which)).ENEMY; g = E['build']()", 'g = geese.near(place)'), ("PAIRS = {'small'", "PAIRS = {place: PAIRS_, 'small'")):
    assert t.count(a) == 1, a; t = t.replace(a, b)
exec(compile(t, 'poke', 'exec'))
