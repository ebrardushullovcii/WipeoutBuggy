# Finds places on the coast roads with a free view, by rays instead of pictures: spots.py road [road ...] . Prints the best starting points for shot.py
import sys,os
R_=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));AR=os.path.dirname(R_);ROADS=[int(a) for a in sys.argv[sys.argv.index('--')+1:] if a.isdigit()];sys.argv=['x','--','van','10','1'];__file__=AR+'/bosses/source/shots.py';t=open(__file__,encoding='utf8').read();exec(t[:t.index("exec(open(os.path.join(ROOT, 'source', 'scenes.py')")])
from mathutils.bvhtree import BVHTree
gt=BVHTree.FromPolygons([G.matrix_world@v.co for v in G.data.vertices],[p.vertices[:] for p in G.data.polygons])
def height(x,y):h=gt.ray_cast(V((x,y,90)),V((0,0,-1)))[0];return h.z if h else 0
LN={k:line(k) for k in ROADS};line=lambda k:LN[k];dg=bpy.context.evaluated_depsgraph_get();UP=V((0,0,1))
def free(a,b):
 d=b-a;L=d.length;ok,p,*_=S.ray_cast(dg,a,d.normalized(),distance=max(.1,L-.6));return not ok
for k in ROADS:
 n=len(line(k));out=[]
 for i0 in range(150,n-30,20):
  j,a,d,nn=at(k,i0,0);cam=on(*(j+d*9.4+nn*3.0).xy,6.0)
  if not free(cam,cam+UP*6) or not free(cam,on(j.x,j.y,1.5)):continue
  c=0;m_=0
  for m in(10,16,22,30,40):
   i=max(5,i0-m*2);p,_,_,q=at(k,i,0)
   for s in(-7,-3,3,7):
    for z in(1.5,7):w=p-q*s;m_+=1;c+=free(cam,on(w.x,w.y,z))
  out.append((c/m_,i0))
 print('OUT road',k,'points',n,'best',['%d: %d%%'%(i,100*c) for c,i in sorted(out,reverse=True)[:7]],flush=True)
