"""Plays every frame of all 11 clips and looks for hair, hats, goggles and boards going through anything. blender -b -P poke.py -- look,look"""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import borrow, layout; borrow.run('poke.py', [("os.path.dirname(ROOT), 'animated', 'surfer.blend'", "layout.ART, 'surfers/animated/surfer.blend'"), ('from stage import *', 'from moon_stage import *'), ('surfer-crowd', 'surfer-moon'),
    ("if k == 'kip': part = ['hair' if old.materials[p.material_index].name in ('Roots', 'Sunlit locks', 'Sun gloss') else 'x' for p in old.polygons]\n    else:\n", "if True:\n"),
    ("G['hair' if q == 'hair' else", "G['hair' if q == 'hair' or (q == 'gear' and b == 'head') else")], globals())
