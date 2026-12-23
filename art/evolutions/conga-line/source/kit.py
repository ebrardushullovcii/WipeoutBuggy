"""Shared set-up of Conga Line: the modelling kit, paint and armadillo of the disco ball.

Only reads more-weapons/source. Metres, Z up, fronts face -Y, 24 fps. No paint of its own: it uses the disco ball's two maps.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
HOME = os.path.dirname(HERE)
ART = os.path.dirname(os.path.dirname(HOME))
MORE = os.path.join(ART, 'more-weapons', 'source')
SUPER = os.path.join(ART, 'super-weapons', 'source')
sys.dont_write_bytecode = True

SET = 3                                     # the second atlas of more-weapons: M_Weapons3_Paint, _Glow, _Glass
_args = sys.argv
sys.argv = ['x']
__file__ = os.path.join(MORE, 'kit.py')
exec(open(__file__, encoding='utf8').read())
exec(open(os.path.join(MORE, 'disco.py'), encoding='utf8').read())        # dillo() and moves(), the finished armadillo
__file__ = os.path.join(HERE, 'kit.py')
sys.argv = _args
ROOT = HOME
WORK = os.path.join(HOME, 'work')
os.makedirs(WORK, exist_ok=True)
