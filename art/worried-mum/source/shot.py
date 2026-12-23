# shot.py <scene> [percent] [samples] [work|renders]: a picture on the real coast map. The stage (map, buggy, crowd, camera) is ../../new-enemies/source/shot.py, the scenes are in shots/
import os,sys
HERE_=os.path.dirname(os.path.abspath(__file__));t=open(HERE_+'/../../new-enemies/source/shot.py').read();a="exec(open(os.path.dirname(os.path.abspath(__file__))+'/kit.py').read())";assert t.count(a)==1
NEW=os.path.dirname(HERE_)+'/../new-enemies'
def mums(clip_,f,l=0,extra=(),where='worried-mum'):
 # her frozen meshes, bag and all
 n=['surfer-mum_LOD%d'%l]+[x+'_LOD%d'%l for x in (extra or ('mum-stuff',))];return list(cast(where,n,clip_,f)[0].values())
exec(compile(t.replace(a,"exec(open(os.path.dirname(os.path.abspath(__file__))+'/base.py').read())"),'stage','exec'))
