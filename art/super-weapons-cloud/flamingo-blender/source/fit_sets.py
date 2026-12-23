# Do any six weapons still fit on the car with the music blender among them? Runs the place solver of more-weapons with it added. Writes only into work/sweeps
import os, sys
D_ = os.path.dirname(os.path.abspath(__file__)); MW_ = os.path.normpath(os.path.join(D_, '..', '..', '..', 'more-weapons', 'source')); __file__ = os.path.join(MW_, 'places.py'); t = open(__file__, encoding='utf8').read(); sys.path.insert(0, MW_); sys.modules.pop('regions', None); sys.argv = ['x', '--']
i = t.index("exec(open(os.path.dirname"); k = t.index("from mathutils.bvhtree"); t = t[:i] + "exec(open(MW_+'/kit.py').read());ROOT=os.path.dirname(D_)\n" + t[k:]
MINE = dict(weapon='Flamingo blender', root='MusicBlender', step=2, spots=[((0, .28, 2.18), 180, 'Roof, middle'), ((0, -1.02, 1.045), 180, 'Hood, middle'), ((0, 1.62, 1.505), 180, 'Rear wing, middle'), ((0, 2.38, .50), 180, 'Rear bumper'), ((1.04, 1.06, 1.31), 180, 'Left rear fender')], replaces=('Flamingo', 'SawFish'))
a = "exec(open(SRC+'/place_list.py').read())"; assert a in t
t = t.replace(a, a + "\nPARTS['MusicBlender']=MINE;FILES['super-weapons-cloud/flamingo-blender/flamingo-blender.blend']=['MusicBlender']").replace("ART=os.path.dirname(ROOT)", "ART=os.path.dirname(os.path.dirname(MW_))").replace("print('RESULT", "print('OUT")
exec(t[:t.index("json.dump({'note'")])
print("OUT SETS that fail with the music blender in them", sum("MusicBlender" in s for s in FAIL), "of", len(FAIL)); [print("OUT  ", *s) for s in FAIL if "MusicBlender" in s]
