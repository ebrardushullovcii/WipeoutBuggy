# Lays a bed sheet over a car: drape.py <car>. The cloth falls in a simulation and is saved as work/drape_<car>.blend, so the weapon file can pick it up.
exec(open(__import__('os').path.dirname(__import__('os').path.abspath(__file__))+'/kit.py').read())
exec(open(SRC+'/cars.py').read());CAR=ARGS[0];ART=os.path.dirname(ROOT);S=begin();C=CARS[CAR]
ms=car_meshes(CAR);dg=bpy.context.evaluated_depsgraph_get();P=[];F=[]
for o in ms:
 e=o.evaluated_get(dg);m=e.to_mesh();m.calc_loop_triangles();k=len(P);P+=[e.matrix_world@v.co for v in m.vertices];F+=[[k+i for i in t.vertices] for t in m.loop_triangles];e.to_mesh_clear()
for o in list(bpy.data.objects):bpy.data.objects.remove(o)
from mathutils.bvhtree import BVHTree
T_=BVHTree.FromPolygons(P,F);lo=V([min(p[i] for p in P) for i in range(3)]);hi=V([max(p[i] for p in P) for i in range(3)]);print('RESULT size',CAR,[round(x,2) for x in (*lo,*hi)],len(F))
# a simple solid stand-in: the height of the car on a 6 cm grid, closed between thin parts
st=.06;x0,y0=lo.x-.06,lo.y-.06;nx,ny=int((hi.x-lo.x+.12)/st)+2,int((hi.y-lo.y+.12)/st)+2;H=[[0]*nx for _ in range(ny)]
for j in range(ny):
 for i in range(nx):
  for dx,dy in((0,0),(.02,.02),(-.02,.02),(.02,-.02),(-.02,-.02)):
   p,n,k,d=T_.ray_cast(V((x0+i*st+dx,y0+j*st+dy,20)),V((0,0,-1)))
   if p:H[j][i]=max(H[j][i],p.z)
for _ in range(C.get('fat',1)):   # poles and thin tubes get a little width
 H=[[max(H[b][a] for b in range(max(0,j-1),min(ny,j+2)) for a in range(max(0,i-1),min(nx,i+2))) for i in range(nx)] for j in range(ny)]
bm=bmesh.new();g=[[bm.verts.new((x0+i*st,y0+j*st,max(.02,H[j][i]))) for i in range(nx)] for j in range(ny)]
for j in range(ny-1):
 for i in range(nx-1):bm.faces.new((g[j][i],g[j][i+1],g[j+1][i+1],g[j+1][i]))
me=bpy.data.meshes.new('solid');bm.to_mesh(me);bm.free();ob=bpy.data.objects.new('solid',me);S.collection.objects.link(ob);c=ob.modifiers.new('c','COLLISION');ob.collision.thickness_outer=.03;ob.collision.cloth_friction=18
# the cloth: big enough to hang down to the hubs on every side
top=hi.z;dz=top-C.get('hem',.42);sx,sy=(hi.x-lo.x)+2*dz*C.get('kx',.66),(hi.y-lo.y)+2*dz*C.get('ky',.50);k=C.get('mesh',.085);mx,my=int(sx/k),int(sy/k);cx,cy=(lo.x+hi.x)/2,(lo.y+hi.y)/2;pts=[];uv=[]
for j in range(my+1):
 for i in range(mx+1):
  u,v=2*i/mx-1,2*j/my-1;r=.28;ax,ay=abs(u)*sx/2,abs(v)*sy/2;ex,ey=sx/2-ax,sy/2-ay;R=min(sx,sy)*r
  # rounded corners, or they would drag on the ground
  if ex<R and ey<R:
   d=hypot(R-ex,R-ey);m=max(R-ex,R-ey);q=m/d if d else 1;ax=sx/2-R+(R-ex)*q;ay=sy/2-R+(R-ey)*q
  X_,Y_=copysign(ax,u),copysign(ay,v);pts.append((cx+X_,cy+Y_,top+.07));uv.append(((X_+sx/2)/1.6,(Y_+sy/2)/1.6))
fc=[(j*(mx+1)+i,j*(mx+1)+i+1,(j+1)*(mx+1)+i+1,(j+1)*(mx+1)+i) for j in range(my) for i in range(mx)]
me=bpy.data.meshes.new('Sheet');me.from_pydata(pts,[],fc);l=me.uv_layers.new(name='UVMap');l.data.foreach_set('uv',[x for p in me.polygons for v in p.vertices for x in uv[v]]);sh=bpy.data.objects.new('Sheet_%s'%CAR,me);S.collection.objects.link(sh)
m=sh.modifiers.new('cloth','CLOTH');q=m.settings;q.quality=8;q.mass=.45;q.tension_stiffness=6;q.compression_stiffness=6;q.shear_stiffness=1.2;q.bending_stiffness=.12;q.air_damping=1;q.effector_weights.gravity=2.2;m.collision_settings.collision_quality=3;m.collision_settings.distance_min=.02;m.collision_settings.use_self_collision=False
N=int(C.get('frames',70));m.point_cache.frame_start=1;m.point_cache.frame_end=N;S.frame_end=N
import time;t0=time.time()
for f in range(1,N+1):
 S.frame_set(f)
 if time.time()-t0>C.get('limit',30):print('RESULT stopped at frame',f);break
e=sh.evaluated_get(bpy.context.evaluated_depsgraph_get());out=bpy.data.meshes.new_from_object(e);out.name='Drape_'+CAR;bpy.data.objects.remove(sh);bpy.data.objects.remove(ob)
z=[v.co.z for v in out.vertices];o=bpy.data.objects.new('Drape_'+CAR,out);S.collection.objects.link(o);print('RESULT hem lowest %.2f highest %.2f tris %d time %.0f'%(min(z),max(z),len(out.polygons)*2,time.time()-t0));bpy.data.libraries.write(WORK+'/drape_%s.blend'%CAR,{o},fake_user=True)
