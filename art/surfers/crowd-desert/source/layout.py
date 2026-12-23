"""Where everything sits on the shared 4096 picture. Same as ../../crowd/source/atlas.py, with two more small areas per person, and the last free space for the original surfer's gear."""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); CROWD = os.path.abspath(os.path.join(HERE, '../../crowd/source')); CROWD in sys.path or sys.path.append(CROWD)
import atlas
from atlas import *
RECT.update(hat=(1536, 0, 512, 256), lens=(1536, 256, 256, 256), cloth=(1792, 256, 256, 256)); TILE['kip'] = (0, 3072); ROUGH.update(lens=.12, cloth=.7)
