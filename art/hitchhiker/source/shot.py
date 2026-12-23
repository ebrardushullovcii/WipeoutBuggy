# shot.py <scene>: puts one of shots/ together on the real coast map, with the tools of ../../new-enemies/source/shot.py. Then draft.py <scene> [percent] [samples] draws it. The map file is only read.
import os,time;exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'kit.py')).read())
REG['dust']=REG['hatdk']      # tyre marks and dust borrow a brown
if 'scene' not in ARGS:ARGS.append('scene')
_s=open(NE+'/shot.py').read().replace("ROOT+'/%s-last.blend'","ART+'/last-weapons/%s-last.blend'").split('\n');exec('\n'.join(l for l in _s if 'kit.py' not in l))
