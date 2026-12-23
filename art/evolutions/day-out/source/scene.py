"""A picture on the coast map, with the stage, crowd and car of the last four weapons: python scene.py [percent] [samples]  -> work/in-the-game.png

What stands where is in in_the_game.py. Also used by spare-sheets/source/scene.py.
"""
import os
import sys

if 'HOME' not in globals():
    HERE = os.path.dirname(os.path.abspath(__file__))
    HOME = os.path.dirname(HERE)
PERCENT, SAMPLES = ([int(a) for a in sys.argv[1:]] + [50, 16][len(sys.argv) - 1:])[:2]
ART_ = os.path.normpath(os.path.join(HOME, '..', '..'))
SHOTS = os.path.join(ART_, 'last-weapons', 'source', 'shot.py')
MINE_ = HOME + '/work'
os.makedirs(MINE_, exist_ok=True)
WHAT = open(HERE + '/in_the_game.py', encoding='utf8').read()
code = open(SHOTS, encoding='utf8').read()
for old, new in (("exec(open(os.path.dirname(os.path.abspath(__file__))+'/kit.py').read())", "exec(open(os.path.dirname(os.path.abspath(__file__))+'/kit.py').read().replace('os.makedirs(WORK,exist_ok=True)','0'))"),
                 ("SCENE=open(SRC+'/shots/%s.py'%NAME).read()", "SCENE=WHAT"), ("CUT=ROOT+'/work/", "CUT=MINE_+'/"), ("OUT=ROOT+'/'+(ARGS[3] if len(ARGS)>3 else 'work')", "OUT=MINE_")):
    assert old in code, old
    code = code.replace(old, new)
if not os.getenv('GPU'): code = code.replace('T0=time.time();S.render.fps=24', "T0=time.time();S.render.fps=24;gpu=lambda:setattr(S.cycles,'device','CPU');S.cycles.denoiser='OPENIMAGEDENOISE'")
sys.argv = ['blender', '--', 'in-the-game', str(PERCENT), str(SAMPLES)]
__file__ = SHOTS
exec(code)
