# hole_ground.py: does the drain fit on real ground? Sets it down with settle() at random places on all three maps, in the smallest and the biggest size of weapon_levels.csv,
# and looks at 400 points of the ground around each one. Says how often ground shows inside the opening, and how often you could look under the bank.
import bpy,os,random,numpy as np
from mathutils import Vector as V;from mathutils.bvhtree import BVHTree
SRC=os.path.dirname(os.path.abspath(__file__));ART=os.path.dirname(os.path.dirname(SRC));exec(open(SRC+'/hole.py').read())
ran=random.Random(3);a=np.random.default_rng(3);R_=np.sqrt(a.random(400))*4.4;A_=a.random(400)*2*np.pi;SP=np.c_[R_*np.cos(A_),R_*np.sin(A_)]
for name,file,ground in(('coast','map-coast/map-coast',('Sunbreak • ground','Switchback • ochre road')),('redwater','map-redwater/redwater-look',('Redwater • ground',)),('dam','map-dam/map-dam',('Dam • ground',))):
 bpy.ops.wm.open_mainfile(filepath=ART+'/%s.blend'%file,load_ui=False);D=bpy.data;T=[]
 for g in ground:
  o=D.objects[g];m=o.data;n=len(m.vertices);c=np.empty(n*3);m.vertices.foreach_get('co',c);W=np.array(o.matrix_world);c=c.reshape(-1,3)@W[:3,:3].T+W[:3,3];T.append(BVHTree.FromPolygons(c.tolist(),[p.vertices[:] for p in m.polygons]))
 def height(x,y):
  z=[h[0].z for h in(t.ray_cast(V((x,y,200)),V((0,0,-1))) for t in T) if h[0]];return max(z) if z else np.nan
 path=[D.objects['SurferPath_0%d'%k].data.splines[0].points for k in(1,2,3,4)]
 for where,off in(('on the roads',4),('anywhere within 40 m of a road',40)):
  for size in(.75,1.625):
   N=bad=gap=no=0
   while N<300:
    q=ran.choice(ran.choice(path)).co;x,y=q.x+ran.uniform(-off,off),q.y+ran.uniform(-off,off);M,u=(None,0) if np.isnan(height(x,y)) else settle(height,x,y,ran.uniform(0,6.28),size)
    if M is None or np.isnan(M).any():continue
    if not u:no+=1;continue
    N+=1;h=Hole(M,MOUTH_,RIM_);W=np.array([[*h.world(np.array([[p[0],p[1],0]]))[0][:2]] for p in SP]);G=np.array([[p[0],p[1],height(*p)] for p in W]);l=h.local(G);r=np.hypot(l[:,0],l[:,1])
    bad+=bool((l[r<MOUTH_,2]>RIM_-.065).any());gap+=bool((l[r>4,2]<-.6).any())
   print('RESULT %-9s %-32s size %.2f: %3.0f%% of the places are flat enough. On 300 of those: ground inside the opening %d, bank too short %d'%(name,where,size,100*N/(N+no),bad,gap))
