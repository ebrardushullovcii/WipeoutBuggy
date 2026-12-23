"""Quick look before baking: look.py views... Pictures go to work/."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from place import *
a = sys.argv[sys.argv.index('--') + 1:]; reset(); A, R = parts(); O = place(A, R); os.makedirs(ROOT + '/work', exist_ok=True)
print('RESULT TRIS', sum(tri_count(o) for o in O.values()), 'parts', len(O)); q = [o.matrix_world @ v.co for o in O.values() for v in o.data.vertices]; print('RESULT size', [(round(min(p[i] for p in q), 2), round(max(p[i] for p in q), 2)) for i in range(3)])
bpy.ops.wm.save_as_mainfile(filepath=ROOT + '/work/raw.blend', compress=False)      # view.py, test.py and fit.py read this, so the car is built only once
