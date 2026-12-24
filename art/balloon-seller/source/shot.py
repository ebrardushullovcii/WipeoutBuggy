# shot.py <scene> [percent] [samples] [work|renders]: a picture on the real coast map. The stage (map, buggy, crowd, camera) is ../../new-enemies/source/shot.py, the scenes are in shots/
import os,sys
HERE_=os.path.dirname(os.path.abspath(__file__));t=open(HERE_+'/../../new-enemies/source/shot.py').read();a="exec(open(os.path.dirname(os.path.abspath(__file__))+'/kit.py').read())";assert t.count(a)==1
NEW=os.path.dirname(HERE_)+'/../new-enemies'
def sellers(clip_,f,l=0,n=8,pop=None,where='balloon-seller'):
 # his frozen meshes with the last n balloons. pop: this balloon is torn pieces, and they are where it was
 L='_LOD%d'%l;names=['surfer-seller'+L]+(['seller-hat'+L,'seller-sign'+L] if n else ['seller-hat-loose'+L])+['balloon_%d'%i+L for i in range(9-n,9)]+(['balloon_%d'%pop+L] if pop else [])
 ms=cast(where,names,clip_,f)[0]
 if pop:
  z=ms.pop('balloon_%d'%pop+L);h=max(v.co.z for v in z.vertices);q=[v.co for v in z.vertices if v.co.z>h-.95];c=(V([min(p[i] for p in q) for i in range(3)])+V([max(p[i] for p in q) for i in range(3)]))/2
  with D.libraries.load(ROOT+'/%s.blend'%where) as (a,b):b.objects=['balloon_pop_%d_LOD0'%pop]
  m=b.objects[0].data.copy();m.transform(Matrix.Translation(c)@Matrix.Scale(1.25,4));ms['pop']=m
 return list(ms.values())
exec(compile(t.replace(a,"exec(open(os.path.dirname(os.path.abspath(__file__))+'/base.py').read())"),'stage','exec'))
