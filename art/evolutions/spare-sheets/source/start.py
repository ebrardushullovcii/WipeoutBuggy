"""Every script of this folder starts with this one: the shared tools of the evolutions, and how a surfer moves under a sheet."""
import os
HERE = os.path.dirname(os.path.abspath(__file__))
HOME = os.path.dirname(HERE)
NAME = 'SpareSheets'
_me = __file__
exec(open(os.path.join(HOME, '..', 'day-out', 'source', 'base.py'), encoding='utf8').read())
exec(open(HERE + '/ghost_pose.py', encoding='utf8').read())
