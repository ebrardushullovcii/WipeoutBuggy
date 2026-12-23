"""Does the bandleader fit on the car, and do any six weapons still fit with him? Runs the place solver of more-weapons with his drum added.

python sets.py            Writes only into work/sweeps of this folder, never into places.json.
"""
import os
import sys

D_ = os.path.dirname(os.path.abspath(__file__))
SUPER = os.path.join(D_, '..', '..', '..', 'super-weapons', 'source')
MORE_ = os.path.join(D_, '..', '..', '..', 'more-weapons', 'source')
__file__ = os.path.join(MORE_, 'places.py')
code = open(__file__, encoding='utf8').read()
sys.path.insert(0, MORE_); sys.argv = ['x', '--']; sys.dont_write_bytecode = True
i = code.index('exec(open(os.path.dirname'); k = code.index('from mathutils.bvhtree')
code = code[:i] + "exec(open(MORE_+'/kit.py').read());ROOT=os.path.dirname(D_)\n" + code[k:]

# the super weapons that are not in the shared list yet, as in super-weapons/source/sets.py, and the bandleader
text = open(os.path.join(SUPER, 'sets.py'), encoding='utf8').read()
exec(text[text.index('NEW={'):text.index('a="exec')])
NEW['CongaDrum'] = (dict(weapon='Conga line', root='CongaDrum', step=3, replaces=('Podium',), spots=[
    ((-.80, .13, 2.0), 180, 'Right edge of the roof'), ((0, -1.00, 1.045), 180, 'Hood, middle'), ((0, -2.46, .60), 180, 'Front bumper')]),
    'evolutions/conga-line/conga-line.blend')


a = "exec(open(SRC+'/place_list.py').read())"; assert a in code
code = code.replace(a, a + "\nfor n_,(p_,f_) in NEW.items():\n if n_ not in PARTS:PARTS[n_]=p_;FILES[f_]=[n_]\n")
code = code.replace('ART=os.path.dirname(ROOT)', "ART=os.path.normpath(D_+'/../../..')")
code = code.replace("print('RESULT", "print('OUT")
a = " if any(p in s for n in s for p in PARTS[n].get('replaces',())):continue"; assert a in code
code = code.replace(a, " if 'CongaDrum' not in s:continue\n" + a)       # the sets without him were tested before
# The sweeps are millions of triangles, and two parts in the same place cross each other everywhere. One triangle in 40 finds that right away,
# and only pairs that look free get the full test, so the answer is the same.
a = "def hit(a,b):return "; assert a in code
code = code.replace(a, "THIN={}\n"
    "def thin(k):\n"
    " if k not in THIN:\n"
    "  v,f=SHAPE[k[0]];THIN[k]=place(v,f[::40],PARTS[k[0]]['spots'][k[1]])[0]\n"
    " return THIN[k]\n"
    "def hit(a,b):return ")
a = " if a[0]!=b[0] and hit(NODE[a],NODE[b]):"; assert a in code
code = code.replace(a, " if a[0]!=b[0] and all(NODE[a][1][i]<NODE[b][2][i] and NODE[b][1][i]<NODE[a][2][i] for i in range(3)) and (thin(a).overlap(thin(b)) or hit(NODE[a],NODE[b])):")
a = "for k in K:\n lo,hi"; assert a in code
code = code.replace(a, "for k in [k for k in K if k[0]=='CongaDrum']:\n lo,hi")      # what the other parts touch on the car was checked before
exec(code[:code.index("json.dump({'note'")])
