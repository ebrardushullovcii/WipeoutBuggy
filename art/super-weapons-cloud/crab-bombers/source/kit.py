# The shared kit of the super weapons, with this folder's own maps. Also the rig helpers of pinball.py. Metres, Z up, -Y forward
import os,sys
_SRC=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,_SRC);sys.dont_write_bytecode=True
_ART=os.path.abspath(os.path.join(_SRC,'..','..','..'));_SHARED=os.path.join(_ART,'super-weapons','source')
def _part(name,a=None,b=None):
 t=open(os.path.join(_SHARED,name),encoding='utf8').read();return t[t.index(a) if a else 0:t.index(b) if b else None]
exec(_part('kit.py').replace("__import__('regions' if ATLAS=='Super' else 'regions2').R","__import__('regions').R"))
exec(_part('pinball.py','def P(az,el','STRIPE=(('))
ART=_ART;FPS=30
def materials():
 # one paint, and the same paint glowing. Nothing here needs glass or water
 def img(n,cs='sRGB'):i=bpy.data.images.load(SRC+'/maps/'+n+'.png',check_existing=True);i.colorspace_settings.name=cs;i.pack();return i
 P_,O_=img('Crab_Paint'),img('Crab_ORM','Non-Color')
 for k in('paint','glow'):
  m=bpy.data.materials.new('M_Crab_'+k.title());m.use_nodes=True;t=m.node_tree;b=t.nodes['Principled BSDF'];MAT[k]=m
  a=t.nodes.new('ShaderNodeTexImage');a.image=P_;a.location=(-700,300);t.links.new(a.outputs[0],b.inputs['Base Color'])
  o=t.nodes.new('ShaderNodeTexImage');o.image=O_;o.location=(-700,-50);s=t.nodes.new('ShaderNodeSeparateColor');s.location=(-380,-50);t.links.new(o.outputs[0],s.inputs[0]);t.links.new(s.outputs[1],b.inputs['Roughness']);t.links.new(s.outputs[2],b.inputs['Metallic'])
  if k=='glow':t.links.new(a.outputs[0],b.inputs['Emission Color']);b.inputs['Emission Strength'].default_value=.55
at=lambda c,M,o=(0,0,0):Matrix.Translation(V(c)+V(o))@M@Matrix.Translation(-V(c))      # turn around a point, then shift
def sized(c,k):return at(c,Matrix.Scale(max(.003,k),4))
def grid(b,G,sw,uv,out=None):
 # a sheet of points with paint laid flat over it. uv(i,j) in 0..1
 v0,f0=len(b.v),len(b.f);m,n=len(G)-1,len(G[0])-1;I=[[b.vt(*p) if isinstance(p[1],(dict,str)) else b.vt(p) for p in r] for r in G]
 for i in range(m):
  for j in range(n):b.fc([I[i][j],I[i][j+1],I[i+1][j+1],I[i+1][j]],sw,[uv(i/m,j/n),uv(i/m,(j+1)/n),uv((i+1)/m,(j+1)/n),uv((i+1)/m,j/n)])
 b.close(v0,f0,out);return I
def cloth(b,G,sw,edge,uv,t=.03):
 # a thin sheet with two sides and a hem. G: rows of (point, weights)
 m,n=len(G)-1,len(G[0])-1;p=lambda i,j:V(G[max(0,min(m,i))][max(0,min(n,j))][0]);v0,f0=len(b.v),len(b.f);A,C=[],[]
 for i in range(m+1):
  a,c=[],[]
  for j in range(n+1):
   N=(p(i+1,j)-p(i-1,j)).cross(p(i,j+1)-p(i,j-1)).normalized()*t/2;w=G[i][j][1];a.append(b.vt(p(i,j)+N,w));c.append(b.vt(p(i,j)-N,w))
  A.append(a);C.append(c)
 for i in range(m):
  for j in range(n):
   q=[(i,j),(i,j+1),(i+1,j+1),(i+1,j)];w=[uv(x/m,y/n) for x,y in q];b.fc([A[x][y] for x,y in q],sw,w);b.fc([C[x][y] for x,y in q][::-1],sw,w[::-1])
 E_=[(0,j) for j in range(n+1)]+[(i,n) for i in range(1,m+1)]+[(m,j) for j in range(n-1,-1,-1)]+[(i,0) for i in range(m-1,0,-1)]
 for (i,j),(k,l) in zip(E_,E_[1:]+E_[:1]):b.fc([A[i][j],C[i][j],C[k][l],A[k][l]],edge,None)
 # sides face away from each other
 a,c,d=[b.v[x] for x in b.f[f0][:3]];N=(c-a).cross(d-a);o=b.v[C[0][0]]-b.v[A[0][0]]
 if N.dot(o)>0:
  for k in range(f0,len(b.f)):b.f[k].reverse();b.uv[k][1]=b.uv[k][1][::-1] if b.uv[k][1] else None
 zs=[v.z for v in b.v[v0:]]
 for k in range(f0,len(b.f)):
  if b.uv[k][1] is None:b.uv[k][1]=[(.2+.6*(q%2),.2+.6*(q//2)) for q in range(4)]
def decal(b,c,d,w,h,sw,up=Z,back='navy',t=.03,bev=.012):
 # a printed plate, readable from the side d points to
 b.prism([(-w/2,-h/2),(w/2,-h/2),(w/2,h/2),(-w/2,h/2)],t,back,back,bev,aim(c,d,up)@T(r=(0,0,0)),art=(sw,-w/2,-h/2,w/2,h/2),back=False)
def wheel(b,M,r,w,n=20,lite=False):
 # a fat tyre on a painted rim, axle along local Z, outside towards +Z
 with b.on(M):
  k=w/2;P_=[(r*.60,-k*.86),(r*.90,-k),(r*.985,-k*.72),(r*1.0,-k*.25),(r*1.0,k*.25),(r*.985,k*.72),(r*.90,k),(r*.60,k*.86)]
  if lite:P_=[(r*.60,-k),(r*.98,-k*.8),(r*.98,k*.8),(r*.60,k)]
  b.lathe(P_,'rubber',n,cap=False)
  if not lite:
   for i in range(n):
    for s in(-1,1):
     a=tau*(i+(.5 if s>0 else 0))/n;u=V((cos(a),sin(a),0));b.box((r*.12,r*.20,k*.80),'rubber',0,Matrix.Translation(u*r*.985+Z*s*k*.50)@Matrix((u,Z.cross(u),Z)).transposed().to_4x4()@rot('X',s*14),1)
  b.disc((0,0,k*1.0),Z,r*.90,'wheel',n,bulge=k*.04);b.disc((0,0,-k*.86),-Z,r*.62,'steel',n)
  if not lite:b.lathe([(r*.52,k*.98),(r*.575,k*1.12),(r*.54,k*1.16),(r*.49,k*1.0)],'chrome',n,cap=False)
  b.lathe([(r*.17,k*.8),(r*.17,k*1.20),(r*.12,k*1.30),(0,k*1.30)],'gold',6)
