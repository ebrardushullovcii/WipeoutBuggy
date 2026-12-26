"""Where everything sits on the shared 4096 picture. The same places as in art/surfers/crowd-dam/source/layout.py, so the game can swap the pictures."""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); ART = os.path.abspath(os.path.join(HERE, '../../../..')); CROWD = os.path.join(ART, 'surfers/crowd/source'); DAM = os.path.join(ART, 'surfers/crowd-dam/source')
for k in (CROWD, DAM): k in sys.path or sys.path.append(k)
import atlas
from atlas import *
RECT.update(hat=(1536, 0, 512, 256), lens=(1536, 256, 256, 256), cloth=(1792, 256, 256, 256)); TILE['kip'] = (0, 3072); ROUGH.update(lens=.12, cloth=.7)


def dam(name):
    """A script of the dam crowd under another name, because this folder has one that is called the same."""
    import importlib.util
    s = importlib.util.spec_from_file_location('dam_' + name, os.path.join(DAM, name + '.py')); m = importlib.util.module_from_spec(s); s.loader.exec_module(m); return m
