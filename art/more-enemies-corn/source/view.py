"""The coast's quick check pictures, on the farm files. blender -b -P view.py -- <name> <clip> <frame> <angles, comma> [size] [looks | lod] [zoom] [height 0-1]"""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import borrow
from borrow import coast
t = open(os.path.join(coast.COAST, 'source', 'view.py'), encoding='utf8').read(); a = "os.path.join(ROOT, n + '.blend')"; assert a in t
exec(compile(t.replace(a, "os.path.join(ROOT, n + '-corn.blend')"), 'coast view', 'exec'))
