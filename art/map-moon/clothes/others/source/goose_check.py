"""The check of ../../../../car-hunters/source on the moon's goose: skeleton, clips, names and limits have to be the coast's, and the GLBs have to match. blender -b -P goose_check.py"""
import os, sys; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); import goose      # brings the shared set-up with our folders
t = open(os.path.join(goose.THERE, 'check.py'), encoding='utf8').read(); a = 'place = sys.argv[-1]'; assert t.count(a) == 1
exec(compile(t.replace(a, "place = 'moon'"), 'goose check', 'exec'), {'__name__': '__main__', '__file__': os.path.join(HERE, 'goose_check.py')})
