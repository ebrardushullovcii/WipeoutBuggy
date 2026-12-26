"""Loads the scripts of ../../../../more-enemies-desert/source with a few lines swapped, and never changes them. Every swap has to fit, so a change over there is noticed here.
They in turn load the coast's scripts the same way. All of them write into this folder. DAM is the dam's folder, for the pieces that are borrowed from there."""
import os, sys, types
HERE = os.path.dirname(os.path.abspath(__file__)); ART = os.path.abspath(os.path.join(HERE, '../../../..')); DESERT = os.path.join(ART, 'more-enemies-desert', 'source'); DAM = os.path.join(ART, 'more-enemies-dam', 'source')


def text(name, folder=DESERT): return open(os.path.join(folder, name + '.py'), encoding='utf8').read()


def cut(name, a, b, folder=DESERT):
    """The text over there from a up to b, to swap or reuse a whole piece."""
    t = text(name, folder); i = t.index(a); return t[i:t.index(b, i)]


def swapped(name, swaps, folder=DESERT):
    t = text(name, folder)
    for a, b in swaps: assert a in t, (name, a); t = t.replace(a, b)
    return t


def load(name, swaps=()):
    """As a module, for other scripts to import."""
    m = types.ModuleType(name); m.__file__ = os.path.join(HERE, name + '.py'); sys.modules[name] = m; exec(compile(swapped(name, swaps), 'desert ' + name, 'exec'), m.__dict__); return m


def run(name, swaps, space, folder=DESERT):
    """As the script that was started."""
    space['__file__'] = os.path.join(HERE, name + '.py'); exec(compile(swapped(name, swaps, folder), 'borrowed ' + name, 'exec'), space)


coast = load('coast', [('ART = os.path.dirname(ROOT)', 'ART = %r' % ART)])      # we live deeper in the folders
OURS = [('vulture', 'satellite'), ('cactus', 'astronaut')]      # which script has the gear of which enemy
