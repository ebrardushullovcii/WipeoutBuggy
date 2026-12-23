"""Do any six weapons still fit on the car with the round saws among them? Runs the place solver of more-weapons with the evolution added.

python fit_sets.py        writes only into work/sweeps
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__)); ART_ = os.path.normpath(os.path.join(HERE, '..', '..', '..')); MW = os.path.join(ART_, 'more-weapons', 'source')
__file__ = os.path.join(MW, 'places.py'); code = open(__file__, encoding='utf8').read()
sys.path.insert(0, MW); sys.modules.pop('regions', None); sys.argv = ['x', '--']
NAME = 'SawHub'
MINE = dict(weapon='Saw wheels, evolved', root='SawHub', root2='RoundSaw', shift2=(1.32, 0, 0), step=6, replaces=('SawFish',), copies=[
    ((1.19, -1.045, .493), -16), ((1.225, 1.04, .569), 16), ((-1.19, -1.045, .493), 196), ((-1.225, 1.04, .569), 164)], spots=[((0, 0, 0), 0, 'All four hubs')])
i, k = code.index("exec(open(os.path.dirname"), code.index("from mathutils.bvhtree")
code = code[:i] + "exec(open(MW+'/kit.py').read());ROOT=os.path.dirname(HERE)\n" + code[k:]
listed = "exec(open(SRC+'/place_list.py').read())"; assert listed in code
code = code.replace(listed, listed + "\nPARTS[NAME]=MINE;FILES['evolutions/loose-screws/loose-screws.blend']=[NAME]").replace("ART=os.path.dirname(ROOT)", "ART=ART_").replace("print('RESULT", "print('OUT")
# only what the saw does on and around its wheel, without its lighter versions, and copied to all four wheels together with the hub
a, b = code.index("  if P.get('copies'):"), code.index("  if P.get('root2'):"); c = code.index("  pickle.dump(", b)
both = code[b:c].replace("list(bpy.data.objects[P['root2']].children_recursive),4)", "[o for o in bpy.data.objects[P['root2']].children_recursive if '_LOD' not in o.name],4,None,('Round_Roll','Round_Turn','Round_Bend'))")
code = code[:a] + both + code[a:b] + code[c:]
exec(code[:code.index("json.dump({'note'")])
mine = [s for s in FAIL if NAME in s]
print('OUT sets that do not fit with %s among them:' % NAME, len(mine), 'of', len(FAIL), 'in all')
for s in mine: print('OUT  ', *s)
