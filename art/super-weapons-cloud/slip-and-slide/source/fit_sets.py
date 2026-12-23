# Do any six weapons still fit on the car with the judges' desk among them? Runs the place solver of more-weapons with it and the newest super weapons added. Writes only into work/sweeps
import os, sys
D_ = os.path.dirname(os.path.abspath(__file__)); ART_ = os.path.normpath(os.path.join(D_, '..', '..', '..')); MW_ = os.path.join(ART_, 'more-weapons', 'source'); __file__ = os.path.join(MW_, 'places.py'); t = open(__file__, encoding='utf8').read(); sys.path.insert(0, MW_); sys.modules.pop('regions', None); sys.argv = ['x', '--']
i = t.index("exec(open(os.path.dirname"); k = t.index("from mathutils.bvhtree"); t = t[:i] + "exec(open(MW_+'/kit.py').read());ROOT=os.path.dirname(D_)\n" + t[k:]
s = open(os.path.join(ART_, 'super-weapons', 'source', 'sets.py'), encoding='utf8').read(); exec(s[s.index('NEW={'):s.index('a="exec')])     # Kraken and Dance floor
C = 'super-weapons-cloud/'
NEW['MusicBlender'] = (dict(weapon='Flamingo blender', root='MusicBlender', step=4, replaces=('Flamingo', 'SawFish'), spots=[((0, .28, 2.18), 180, 'Roof, middle'), ((0, -1.02, 1.045), 180, 'Hood, middle'), ((0, 1.62, 1.505), 180, 'Rear wing, middle'), ((0, 2.38, .50), 180, 'Rear bumper'), ((1.04, 1.06, 1.31), 180, 'Left rear fender')]), C + 'flamingo-blender/flamingo-blender.blend')
NEW['MumPhone'] = (dict(weapon='Alien abduction', root='MumPhone', step=4, skip=('MumPhone_Call',), replaces=('Arcade', 'Tub'), spots=[((0, 2.37, .50), 0, 'Rear bumper'), ((-1.45, -.02, .42), 90, 'Right running board'), ((0, -2.30, .60), 180, 'Front bumper')]), C + 'alien-abduction/alien-abduction.blend')
NEW['JudgeDesk'] = (dict(weapon='Slip and slide', root='JudgeDesk', step=4, replaces=('Coffin', 'Snowman'), spots=[((0, .30, 2.18), 180, 'Roof, middle'), ((0, 2.60, .50), 180, 'Rear bumper'), ((0, -1.12, 1.06), 180, 'Hood, middle'), ((0, -2.52, .60), 180, 'Front bumper'), ((0, 1.98, 1.53), 180, 'Rear wing, edge'), ((1.18, 1.72, 1.36), 180, 'Left rear fender'), ((-1.18, 1.72, 1.36), 180, 'Right rear fender')]), C + 'slip-and-slide/slip-and-slide.blend')
a = "exec(open(SRC+'/place_list.py').read())"; assert a in t
t = t.replace(a, a + "\nfor n_,(p_,f_) in NEW.items():\n if n_ not in PARTS:PARTS[n_]=p_;FILES[f_]=[n_]\n").replace("ART=os.path.dirname(ROOT)", "ART=ART_").replace("print('RESULT", "print('OUT")
b = " sets+=1;r=solve(s)"; assert b in t; t = t.replace(b, " if 'JudgeDesk' not in s:continue\n" + b)     # every set without it was checked before: none fails
exec(t[:t.index("json.dump({'note'")])
print('OUT sets that fail', len(FAIL), 'with the desk in them', sum('JudgeDesk' in s for s in FAIL)); [print('OUT  ', *s) for s in FAIL if 'JudgeDesk' in s][:30]
