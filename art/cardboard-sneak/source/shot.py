# shot.py <scene> [percent] [samples] [work|renders]: a picture on the real coast map. The stage (map, buggy, crowd, camera) is ../../new-enemies/source/shot.py, the scenes are in shots/
import os,sys
HERE_=os.path.dirname(os.path.abspath(__file__));t=open(HERE_+'/../../new-enemies/source/shot.py').read();a="exec(open(os.path.dirname(os.path.abspath(__file__))+'/kit.py').read())";assert t.count(a)==1
NEW=os.path.dirname(HERE_)+'/../new-enemies'
def sneaks(clip_,f,l=0,card=True,where='cardboard-sneak'):
 # his frozen meshes, with or without his cardboard
 return list(cast(where,['surfer-sneak_LOD%d'%l]+['sneak-cutout_LOD%d'%l]*card,clip_,f)[0].values())
exec(compile(t.replace(a,"exec(open(os.path.dirname(os.path.abspath(__file__))+'/base.py').read())"),'stage','exec'))
