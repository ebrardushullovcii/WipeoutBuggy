"""Do any six weapons still fit on the car with the swallowing flamingo among them? Runs the place solver of more-weapons with the evolution added.

python fit_sets.py        writes only into work/sweeps
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__)); ART_ = os.path.normpath(os.path.join(HERE, '..', '..', '..')); MW = os.path.join(ART_, 'more-weapons', 'source')
__file__ = os.path.join(MW, 'places.py'); code = open(__file__, encoding='utf8').read()
sys.path.insert(0, MW); sys.modules.pop('regions', None); sys.argv = ['x', '--']
NAME = 'Gulp'
MINE = dict(weapon='Inflatable flamingo, evolved', root='Gulp', step=4, replaces=('Flamingo',), spots=[
    ((0, .28, 2.18), 180, 'Roof, middle'), ((0, -1.02, 1.045), 180, 'Hood, middle'), ((0, 1.62, 1.505), 180, 'Rear wing, middle'), ((0, 2.38, .50), 180, 'Rear bumper'),
    ((0, -2.30, .60), 180, 'Front bumper')])
i, k = code.index("exec(open(os.path.dirname"), code.index("from mathutils.bvhtree")
code = code[:i] + "exec(open(MW+'/kit.py').read());ROOT=os.path.dirname(HERE)\n" + code[k:]
listed = "exec(open(SRC+'/place_list.py').read())"; assert listed in code
code = code.replace(listed, listed + "\nPARTS[NAME]=MINE;FILES['evolutions/gulp/gulp.blend']=[NAME]").replace("ART=os.path.dirname(ROOT)", "ART=ART_").replace("print('RESULT", "print('OUT")
exec(code[:code.index("json.dump({'note'")])
mine = [s for s in FAIL if NAME in s]
print('OUT sets that do not fit with %s among them:' % NAME, len(mine), 'of', len(FAIL), 'in all')
for s in mine: print('OUT  ', *s)
