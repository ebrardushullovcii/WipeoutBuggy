"""Loads the desert's scripts of ../../more-enemies-desert/source with a few lines swapped, and never changes them. Every swap has to fit, so a change over there is noticed here.
They in turn load the coast's scripts the same way. All of them write into this folder."""
import os, sys, types
HERE = os.path.dirname(os.path.abspath(__file__)); ART = os.path.dirname(os.path.dirname(HERE)); DESERT = os.path.join(ART, 'more-enemies-desert', 'source')


def text(name): return open(os.path.join(DESERT, name + '.py'), encoding='utf8').read()


def cut(name, a, b):
    """The desert text from a up to b, to swap or reuse a whole piece."""
    t = text(name); i = t.index(a); return t[i:t.index(b, i)]


def swapped(name, swaps):
    t = text(name)
    for a, b in swaps: assert a in t, (name, a); t = t.replace(a, b)
    return t


def load(name, swaps=()):
    """As a module, for other scripts to import."""
    m = types.ModuleType(name); m.__file__ = os.path.join(HERE, name + '.py'); sys.modules[name] = m; exec(compile(swapped(name, swaps), 'desert ' + name, 'exec'), m.__dict__); return m


def run(name, swaps, space):
    """As the script that was started."""
    space['__file__'] = os.path.join(HERE, name + '.py'); exec(compile(swapped(name, swaps), 'desert ' + name, 'exec'), space)


coast = load('coast')
OURS = [('vulture', 'moth'), ('cactus', 'inspector')]      # which script has the gear of which enemy
