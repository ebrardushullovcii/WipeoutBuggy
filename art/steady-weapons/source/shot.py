# shot.py -- <scene> [percent] [samples] [out]: action pictures on the real coast map with the scene maker of last-weapons/source/shot.py. The map file is only read.
import os
_h=os.path.dirname(os.path.abspath(__file__));_t=open(os.path.join(_h,'../../last-weapons/source/shot.py')).read()
def _r(a,b):
 global _t
 assert _t.count(a)>=1,a;_t=_t.replace(a,b)
_r("ROOT+'/%s-last.blend'%kind","ART+'/last-weapons/%s-last.blend'%kind,*MORE_ACTIONS")
_r("ROOT+'/breaker-last.blend'","ART+'/last-weapons/breaker-last.blend'")
_r("_pl={};exec(open(SRC+'/place_list.py').read(),_pl);PARTS=_pl['MINE'];SPOTS_.update({k:v['spots'] for k,v in PARTS.items()})","")
_r("SIDE_=1\nexec(SCENE)","exec(open(SRC+'/helpers.py').read());exec(SCENE)")
_r("S.render.use_persistent_data=False","S.render.use_persistent_data=False;S.cycles.time_limit=0")
exec(_t)
