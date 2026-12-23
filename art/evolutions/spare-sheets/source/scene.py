"""Like ../../day-out/source/scene.py, with in_the_game.py of this folder: python scene.py [percent] [samples]"""
import os
HERE = os.path.dirname(os.path.abspath(__file__))
HOME = os.path.dirname(HERE)
exec(open(os.path.join(HOME, '..', 'day-out', 'source', 'scene.py'), encoding='utf8').read())
