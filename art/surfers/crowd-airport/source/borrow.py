"""Runs a script of the coast crowd on the airport crowd, with a few lines swapped. Every swap has to fit, so a change over there is noticed here."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import layout
def run(name, swaps, space):
    t = open(os.path.join(layout.CROWD, name), encoding='utf8').read()
    for a, b in swaps: assert a in t, (name, a); t = t.replace(a, b)
    space['__file__'] = os.path.join(layout.HERE, name); exec(compile(t, 'coast ' + name, 'exec'), space)
