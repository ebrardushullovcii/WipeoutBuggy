"""Pictures of work/raw.blend without building it again: view.py views...   Views are listed in look.py."""
import sys, os, re; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *
a = sys.argv[sys.argv.index('--') + 1:]; bpy.ops.wm.open_mainfile(filepath=ROOT + '/work/raw.blend'); src = open(ROOT + '/source/look.py').read(); exec(re.search(r'^VIEW = .*$', src, re.M).group(0))
for v in a: quick(ROOT + '/work/look_%s.png' % v, *VIEW[v], size=(960, 600), samples=16); print('RESULT picture', v, flush=True)
