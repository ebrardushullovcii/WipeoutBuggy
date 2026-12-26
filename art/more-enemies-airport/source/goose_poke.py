"""The desert's poke.py on the airport's goose, through the one of ../../car-hunters/source: every frame of every clip, and how deep the new gear goes into anything. python goose_poke.py"""
import os, sys; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); import goose
t = open(os.path.join(goose.THERE, 'poke.py'), encoding='utf8').read()
for a, b in (('place = sys.argv[-1]', "place = 'airport'"), ("PAIRS_ = {'desert'", "PAIRS_ = {'airport': 'lance-beak lance-ears lance-goose lance-helmet lance-wings lance-tag tag-legs tag-goose helmet-wings saddle-wings saddle-legs ears-beak', 'desert'")):
    assert t.count(a) == 1, a; t = t.replace(a, b)
sys.argv = ['goose_poke.py', 'airport']; exec(compile(t, 'goose poke', 'exec'), {'__name__': '__main__', '__file__': os.path.join(HERE, 'goose_poke.py')})
