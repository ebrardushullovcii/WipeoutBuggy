"""Board pictures on a plain background. shots_board.py name azimuth elevation [percent] [samples] [car file]: on, back, alone, under"""
import json, os, sys
SRC = os.path.dirname(os.path.abspath(__file__)); a = sys.argv[1:] + [''] * 6; CARF = a[5] or 'dragster.blend'; sys.argv = ['board.py', 'shots', CARF]; sys.path.insert(0, SRC)
from board import *
t = open(os.path.join(CB, 'shots.py'), encoding='utf8').read(); t = t[:t.index("\nif WHAT == 'car': ")].replace("'car-boards.json'", "'dragster-board.json'").replace("'car-boards.blend'", "'dragster-board.blend'").replace("WORK = os.path.join(HOME, 'work')", "HOME = %r; WORK = os.path.join(HOME, 'work')" % ROOT)
sys.argv = ['shots.py', 'x', a[3] or '50', a[4] or '16']; exec(compile(t, 'shots.py', 'exec')); q = INFO['Dragster']; mid = (q['tail_y'] + q['nose_y']) / 2
bpy.ops.wm.read_factory_settings(use_empty=True); G = boards(['Dragster']); rig, c = G['Dragster']; name = a[0]
if name in ('alone', 'under'):
    play(rig, 'Board_Fold_In', 1); rig.matrix_world = rot('Y', 180) if name == 'under' else Matrix(); [setattr(o, 'hide_render', True) for o in rig.children if o.name.startswith('Wake')]; [setattr(o, 'hide_render', True) for o in c.children_recursive]; studio('board-' + name, V((0, mid, 0)), float(a[1] or 0), float(a[2] or 40), 10.6, 1600, 1000, -1.2)
else: ride(G['Dragster'], 'Board_Surf', 1, Matrix()); studio('board-' + name, V((0, mid, .75)), float(a[1] or -38), float(a[2] or 30), 11.6, 1600, 1000, -4, -q['water_below_wheels'])
