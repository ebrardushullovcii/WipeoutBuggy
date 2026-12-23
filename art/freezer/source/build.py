import bpy,os,sys,math,random
from mathutils import Vector as V,Matrix
from math import *
SRC=os.path.dirname(os.path.abspath(__file__))
D=os.path.dirname(SRC)
os.chdir(SRC)
bpy.ops.wm.read_factory_settings(use_empty=True)
s=bpy.context.scene
s.unit_settings.system='METRIC'
bpy.context.preferences.filepaths.save_version=0
M=bpy.data.materials.new('Brain Freeze • enamel, powder & frost')
M.use_nodes=True
nodes=M.node_tree.nodes;link=M.node_tree.links.new;bs=nodes['Principled BSDF']
for i,f in enumerate(['Enamel','Salt']):
 t=nodes.new('ShaderNodeTexImage');t.image=bpy.data.images.load(os.path.join(D,'work/'+f+'.png'));t.image.pack();t.location=(-810,260-i*400)
 if not i:link(t.outputs[0],bs.inputs[0])
 else:
  t.image.colorspace_settings.name='Non-Color'
  sep=nodes.new('ShaderNodeSeparateColor');sep.location=(-400,-120);link(t.outputs[0],sep.inputs[0])
  link(sep.outputs[1],bs.inputs['Roughness']);link(sep.outputs[2],bs.inputs['Metallic'])
# Second slot, same atlas: cores, beam and fuse sparks. Add glow to any palette index.
ML=M.copy();ML.name='Brain Freeze • glow'
b_=ML.node_tree.nodes['Principled BSDF'];ML.node_tree.links.new([n for n in ML.node_tree.nodes if n.type=='TEX_IMAGE' and 'Enamel' in n.image.name][0].outputs[0],b_.inputs['Emission Color']);b_.inputs['Emission Strength'].default_value=.85
glow=32
X=V((1,0,0));Y=V((0,1,0));Z=V((0,0,1));F=-Y;O=V((0,0,0));H=Z*10.96+F*2.51;T=Z*8.01
aqua,orange,red,ivory,blue,rub,steel,gold,wood,rope,deep,stripes,yellow,badge,skid,danger=range(16)
random.seed(43)
def frame(d):
 w=V(d).normalized();u=(Y if abs(w.x)>.93 else X);v=w.cross(u).normalized();return v.cross(w),v,w
def polar(a):return X*cos(a)+Y*sin(a)
def start():
 global vs,fs,uvs,sm,ms
 vs=[];fs=[];uvs=[];sm=[];ms=[]
def face(ids,m,uv=None,smooth=True):
 fs.append(ids);sm.append(smooth);ms.append(m//32);m%=32
 if uv is None:uv=[(.5+.46*cos(tau*i/len(ids)),.5+.46*sin(tau*i/len(ids))) for i in range(len(ids))]
 uvs.extend([((m%8+.009+.982*u)/8,(3-m//8+.009+.982*v)/4) for u,v in uv])
def finish(name,origin,parent=None):
 me=bpy.data.meshes.new(name);me.from_pydata([p-origin for p in vs],[],fs)
 me.materials.append(M);me.polygons.foreach_set('use_smooth',sm)
 if any(ms):me.materials.append(ML);me.polygons.foreach_set('material_index',ms)
 uv=me.uv_layers.new(name='Enamel');uv.data.foreach_set('uv',[c for p in uvs for c in p]);me.update()
 me.set_sharp_from_angle(angle=radians(50))
 o=bpy.data.objects.new(name,me);s.collection.objects.link(o)
 if parent:o.parent=parent;o.location=origin-parent.matrix_world.translation
 else:o.location=origin
 bpy.context.view_layer.update()
 print(name,len(me.loop_triangles),tuple(o.dimensions),tuple(o.matrix_world.translation),flush=True)
 return o
def join(rows,m,n,smooth=True,cap=True,closed=False,colors=None):
 base=len(vs);k=len(rows);vs.extend(sum(rows,[]));ll=k if closed else k-1
 for j in range(ll):
  for i in range(n):
   a=base+j*n;b=base+((j+1)%k)*n;q=(i+1)%n
   c=colors(i,j) if colors else m
   face([a+i,a+q,b+q,b+i],c,[(i/n,j/ll),((i+1)/n,j/ll),((i+1)/n,(j+1)/ll),(i/n,(j+1)/ll)],smooth)
 if cap and not closed:
  face(list(range(base,base+n))[::-1],m,smooth=False);face(list(range(base+(k-1)*n,base+k*n)),m,smooth=False)
def lat(p,d,pr,m,n=24,cap=True,colors=None,phase=0):
 u,v,w=frame(d);p=V(p)
 ring=[u*cos(tau*i/n+phase)+v*sin(tau*i/n+phase) for i in range(n)]
 join([[p+w*h+r*e for e in ring] for h,r in pr],m,n,n>7,cap,False,colors)
def rod(a,b,r,m,n=12,be=0,r2=None):
 a,b=V(a),V(b);l=(b-a).length;rr=r if r2==None else r2
 pr=[(0,r),(l,rr)] if not be else [(0,r-be),(be,r),(l-be,rr),(l,rr-be)]
 lat(a,b-a,pr,m,n)
def bolt(p,d,r=.08,m=steel):
 p=V(p);rod(p-V(d)*.014,p+V(d)*r*.73,r,m,6)
def pipe(pts,r,m,n=10,closed=False,colors=None):
 pts=list(map(V,pts));rows=[]
 for i,p in enumerate(pts):
  w=(pts[(i+1)%len(pts)]-pts[i-1]).normalized() if closed or (i and i<len(pts)-1) else (pts[1]-pts[0] if not i else pts[-1]-pts[-2]).normalized()
  if not i:u,v,w=frame(w)
  else:v=w.cross(u).normalized();u=v.cross(w)
  rows.append([p+r*(u*cos(tau*j/n)+v*sin(tau*j/n)) for j in range(n)])
 join(rows,m,n,True,not closed,closed,colors)
def ring(p,d,R,r,m,n=24,k=8,cols=None):
 u,v,w=frame(d)
 lat(p,d,[(r*sin(tau*i/k),R+r*cos(tau*i/k)) for i in range(k+1)],m,n,False,cols)
def curve(a,b,c,d,k=8):
 return [V(a)*(1-t)**3+V(b)*(3*(1-t)**2*t)+V(c)*(3*t*t*(1-t))+V(d)*t**3 for t in [j/k for j in range(k+1)]]
def slab(p,u,v,w,poly,h,m,be=0,smth=False):
 # CCW profile with bevel along edges
 p=V(p);pts=[V((a,b)) for a,b in poly];rows=[]
 for z,e in ([(-h/2,be),(-h/2+be,0),(h/2-be,0),(h/2,be)] if be else [(-h/2,0),(h/2,0)]):
  row=[]
  for i,a in enumerate(pts):
   t=(a-pts[i-1]).normalized();r=(pts[(i+1)%len(pts)]-a).normalized();q=t+r
   x,y=a+e*V((-q.y,q.x))/max(.25,1+t.dot(r))
   row.append(p+u*x+v*y+w*z)
  rows.append(row)
 join(rows,m,len(poly),smth)
def rect(a,b,r):
 a/=2;b/=2
 if not r:return [(-a,-b),(a,-b),(a,b),(-a,b)]
 return [(i*(a-r)+r*cos(t),j*(b-r)+r*sin(t)) for i,j,t0 in [(1,1,0),(-1,1,pi/2),(-1,-1,pi),(1,-1,pi*1.5)] for t in (t0,t0+pi/4,t0+pi/2)]
def box(p,sz,m,b=0,ax=(X,Y,Z),radius=0):
 a,c,h=sz
 poly=rect(a,c,radius) if radius or not b else [(-a/2+b,-c/2),(a/2-b,-c/2),(a/2,-c/2+b),(a/2,c/2-b),(a/2-b,c/2),(-a/2+b,c/2),(-a/2,c/2-b),(-a/2,-c/2+b)]
 slab(p,*ax,poly,h,m,b,radius>0)
def beam(a,b,sz,m,be=0):
 a,b=V(a),V(b);box((a+b)*.5,(*sz,(a-b).length),m,be,frame(b-a))
def sticker(p,d,w,h,m,disc=False):
 u,v,d=frame(d);p=V(p)
 if abs(d.z)<.94:u=Z.cross(d).normalized();v=d.cross(u)
 poly=[(.5*cos(tau*i/40),.5*sin(tau*i/40)) for i in range(40)] if disc else rect(1,1,0)
 i=len(vs);vs.extend([p+u*w*x+v*h*y for x,y in poly]);face(list(range(i,len(vs))),m,[(x+.5,y+.5) for x,y in poly],False)
def ball(p,r,m,n=12,k=7,ax=(X,Y,Z)):
 u,v,w=ax;a,b,h=r if type(r)==tuple else (r,r,r)
 join([[V(p)+h*w*sin(t)+(a*u*cos(i*tau/n)+b*v*sin(i*tau/n))*cos(t) for i in range(n)] for t in [pi*(j/k-.5)*.996 for j in range(k+1)]],m,n)
def pins(p,d,R,count,r,m=steel):
 u,v,w=frame(d)
 for i in range(count):
  t=tau*(i+.5)/count;bolt(V(p)+R*(u*cos(t)+v*sin(t)),w,r,m)
def level(z,r,h,m,be=.045,n=32):rod(Z*(z-h/2),Z*(z+h/2),r,m,n,be)
def wheel(p,d,R):
 u,v,w=frame(d);p=V(p)
 ring(p,d,R,R*.112,red,24,7)
 for j in range(5):
  a=tau*j/5;rod(p-w*.065,p+R*(u*cos(a)+v*sin(a)),R*.078,red,7)
 rod(p-w*.146,p+w*.084,R*.25,red);bolt(p+w*.08,d,R*.148,gold)
frost,ice,cobalt,snow,indigo,berry,mint,rink,double,num,stop,white,laser,tang,scale,sky=range(16,32)
parts={}
def part(key,name,pivot,parent=None):
 o=finish(key+'_'+name,pivot,parent)
 parts.setdefault(key,[]).append(o)
 o['Module']=key
 start()
 return o
def icicle(p,d,h,r,m=ice,n=6):
 u,v,w=frame(d)
 rows=[]
 for f,g in [(0,.69),(.16,1),(.36,.89),(1,.035)]:
  rows.append([p+w*h*f+g*r*(u*cos(i*tau/n)+v*sin(i*tau/n))+u*r*.19*f for i in range(n)])
 join(rows,m,n,False,colors=lambda i,j:(frost if i%4==0 else sky if i%3==0 else m))
def crystal(p,d,h,r,m=ice,n=6,lit=0):
 u,v,w=frame(d)
 rows=[]
 for f,g in [(0,.48),(.21,1),(.79,.91),(1,.04)]:
  rows.append([p+w*h*f+g*r*(u*cos(i*tau/n)+v*sin(i*tau/n))+u*r*.20*f for i in range(n)])
 join(rows,m,n,False,colors=lambda i,j:([cobalt,sky,m,ice,frost,sky] if j==0 else [sky,m,frost,white,ice,cobalt] if j==2 else [sky,ice,m,frost,m,cobalt])[i%6]+lit)
def patch(p,d,R,m,n=24):
 u,v,w=frame(d);u=Z.cross(w).normalized() if abs(d.z)<.95 else u;v=w.cross(u)
 k=len(vs);pts=[(cos(i*tau/n),sin(i*tau/n)) for i in range(n)]
 vs.extend([p+R*(u*x+v*y) for x,y in pts]);face(list(range(k,k+n)),m,[(x*.5+.5,y*.5+.5) for x,y in pts],False)
def rack(p,d,a,b,h,m,r,be):
 box(p,(a,b,h),m,be,(Z.cross(d),Z,d),r)
def disk(p,d,r,h,m,n=24,b=.025):
 rod(p-d*h/2,p+d*h/2,r,m,n,min(b,h*.22))
def snowdrip(p,d,r,L):
 u=Z.cross(d)
 ball(p,(r,.19,.155),snow,12,5,(u,-d,Z))
 for x,h,t in L:icicle(p+u*x-Z*.03,-Z,h,t)
def emblem(p,d,w,h,m,poly):
 'flat sign face. poly in -.5 to .5, mapped straight onto its tile'
 d=V(d).normalized();u=Z.cross(d).normalized();v=d.cross(u);p=V(p)
 i=len(vs);vs.extend([p+u*w*x+v*h*y for x,y in poly]);face(list(range(i,len(vs))),m,[(x+.5,y+.5) for x,y in poly],False)
def taper(pts,radii,m,n=7,colors=None,cap=True):
 'pipe with a radius per point'
 pts=list(map(V,pts));rows=[]
 for i,p in enumerate(pts):
  w=(pts[min(i+1,len(pts)-1)]-pts[max(i-1,0)]).normalized()
  if not i:u,v,w=frame(w)
  else:v=w.cross(u).normalized();u=v.cross(w)
  rows.append([p+radii[i]*(u*cos(tau*j/n)+v*sin(tau*j/n)) for j in range(n)])
 join(rows,m,n,True,cap,False,colors)
def limb(pts,w,t,m,colors=None,n=14):
 'flat oval sweep for a curve in an X/Z plane. w along Y, t across'
 pts=list(map(V,pts));rows=[]
 for i,p in enumerate(pts):
  d=(pts[min(i+1,len(pts)-1)]-pts[max(i-1,0)]).normalized();e=d.cross(Y)
  rows.append([p+Y*w[i]*cos(tau*j/n)+e*t[i]*sin(tau*j/n) for j in range(n)])
 join(rows,m,n,colors=colors)
def rescale(k,p,f):
 'scale everything added since index k about p'
 for i in range(k,len(vs)):vs[i]=p+(vs[i]-p)*f
def lerp(a,b,t):return a+(b-a)*t
start()
# sprung timber feet, steel runners
for side in [-1,1]:
 d=side*X;u=Z.cross(d)
 box(d*2.21+Z*.21,(1.35,5.98,.42),blue,.083,radius=.32)
 box(d*2.21+Z*.438,(1.19,5.69,.19),steel,.042,radius=.21)
 for k in [-1,1]:
  q=d*2.23+k*Y*2.23
  a=q+Z*.48;b=d*1.82+k*Y*1.79+Z*3.12
  rod(a,b,.536,wood,14,.04,.38)
  for t,r,l,m in [(.092,.594,.5,deep),(.214,.56,.114,orange),(.427,.527,.29,red),(.82,.481,.4,blue)]:
   p=a.lerp(b,t);e=(b-a).normalized();disk(p,e,r,l,m,14)
   if l>.2:bolt(p+d*r*.966,d,.09);bolt(p+k*Y*r*.966,k*Y,.091)
  for t in [.303,.343]:ring(a.lerp(b,t),b-a,.49,.057,rope,14,5)
box(Z*.95,(4.42,3.84,1.19),blue,.14,radius=.6)
box(Z*1.18,(4.55,3.96,.19),tang,.042,radius=.48)
# cooler casing and door
box(Z*4.228,(4.52,4.05,5.77),aqua,.35,radius=.691)
box(Z*4.278+F*1.994,(4.21,5.468,.236),blue,.062,(X,Z,F),.53)
rack(Z*4.33+F*2.164,F,4.14,5.287,.38,mint,.49,.141)
for z,h,m in [(1.606,.235,deep),(1.756,.087,steel),(6.92,.207,ivory),(7.102,.302,deep)]:
 box(Z*z,(4.72,4.47,h),m,.032,radius=.653)
for z in [2.76,5.62]:
 rack(Z*z+X*1.973+F*2.197,F,.499,.46,.352,blue,.08,.04)
 rod((2.038,-2.38,z-.274),(2.038,-2.38,z+.274),.103,steel,10,.019)
 for j in [-1,1]:bolt(Z*(z+.104*j)+X*1.851+F*2.371,F,.054,orange)
p=Z*4.872+F*2.373-X*1.573
rack(p,F,.474,2.28,.14,deep,.21,.046)
pipe([p+Z*z+F*y for z,y in [(-.957,0),(-.852,.187),(-.66,.26),(.693,.26),(.868,.19),(.957,0)]],.145,steel,14)
for j in [-1,1]:disk(p+Z*.95*j+F*.048,F,.21,.23,orange,12)
p=Z*4.861+F*2.38+X*.245
rack(p,F,2.318,2.288,.138,blue,.24,.04);sticker(p+F*.072,F,2.25,2.22,badge)
p=Z*2.74+F*2.399
rack(p,F,3.38,1.08,.179,deep,.226,.063)
for j in range(4):
 rack(p+Z*(j-1.5)*.21+F*.12,F,2.87,.124,.095,steel,.052,.022)
p=Z*.773+F*1.957
rack(p,F,1.47,.795,.18,blue,.101,.03);sticker(p+F*.093,F,1.45,.762,danger)
# finned condenser on rear, evaporator pipes and side thermometers
rack(Y*2.026+Z*4.373,Y,3.63,4.28,.188,blue,.27,.053)
for j in range(9):
 rack(Y*2.18+Z*(2.694+j*.415),Y,3.41,.241,.24,deep,.106,.054)
for side in [-1,1]:
 d=X*side;u=Z.cross(d)
 def loc(y,z,x=2.436):return d*x+Y*y+Z*z
 rack(loc(.41,4.237,2.225),d,2.07,4.43,.219,blue,.32,.036)
 for j in range(9):
  rack(loc(.41,2.629+j*.396,2.352),d,1.924,.224,.15,steel,.098,.033)
 path=[loc(.75,1.82,1.98),loc(.75,1.82,2.54)]+[loc(.75,2.35-.53*cos(t),2.54+.53*sin(t)) for t in [i*pi/12 for i in range(1,7)]]+[loc(.75,5.855,3.07)]+[loc(.75,5.855+.53*sin(t),2.54+.53*cos(t)) for t in [i*pi/12 for i in range(1,7)]]+[loc(.75,6.385,1.908)]
 pipe(path,.305,tang,14)
 for z in [2.57,5.6]:
  disk(loc(.75,z,3.07),Z,.404,.366,blue,14)
  disk(loc(.75,z,3.07),Z,.414,.129,orange,14)
  rod(loc(.75,z,2.26),loc(.75,z,3.05),.149,blue,8)
 for z in [3.01,3.17,5.09]:disk(loc(.75,z,3.07),Z,.313,.095,ivory,14,.01)
 p=loc(-1.041,4.493,2.345)
 rack(p,d,1.088,3.775,.38,deep,.414,.118)
 rack(p+d*.192,d,.89,3.497,.102,ivory,.356,.036)
 sticker(p+d*.247,d,.5,2.447,scale)
 rod(p+d*.252-Z*1.279,p+d*.252+Z*1.279,.134,steel,10,.04)
 rod(p+d*.277-Z*1.361,p+d*.277+Z*.326,.121,red,10,.037)
 ball(p+d*.312-Z*1.245,.324,red,12,7)
 for z in [2.01,6.64]:
  disk(loc(-.44,z,2.299),d,.158,.144,orange,10)
# snow shelf
box(Z*7.306,(5.48,5.18,.358),blue,.089,radius=.922)
box(Z*7.55,(5.65,5.41,.249),red,.066,radius=.976)
box(Z*7.766,(5.66,5.429,.266),ivory,.074,radius=.997)
level(7.899,2.23,.222,steel)
for d in [F,Y,X,-X]:
 u=Z.cross(d);p=d*(2.68 if abs(d.y) else 2.793)+Z*7.73
 for j in range(-3,4):bolt(p-Z*.192+u*.48*j,d,.063,blue)
 for j in [-1,1]:
  snowdrip(p+u*1.31*j,d,.64,[(-.32,.52,.115),(-.07,.95 if j==1 else .72,.179),(.203,.53,.094),(.395,.341,.086)])
base=part('Core','Icebox',O)
# Slewing penguin cowl & scarf
level(8.164,2.127,.308,blue)
level(8.344,2.07,.166,orange)
level(8.657,2.035,.495,deep)
C=Z*11.53
ball(C,(2.864,2.524,2.68),blue,40,22)
for i in [-1,1]:
 d=i*X
 n=(F*.942+d*.336).normalized();u=Z.cross(n);ax=(u,Z,n)
 p=C+d*1.026+F*1.767-Z*.052
 ball(p,(1.39,1.737,.637),ivory,26,16,ax)
 # deep set, drooping lids
 q=p+n*.519+Z*.493+d*.103
 ball(q,(.826,.901,.341),rub,24,13,ax)
 ball(q+n*.08,(.751,.825,.331),white,24,14,ax)
 t=q+n*.354-u*i*.065-Z*.144
 ball(t,(.385,.504,.148),deep,20,10,ax)
 ball(t+n*.059,(.329,.453,.123),rub,20,10,ax)
 ball(t+n*.178+u*.112-Z*.029,.092,white,10,5)
 ball(t+n*.167-u*.063-Z*.262,.046,white,8,4)
 # curved eyelid shell
 a=i*.118;e=u*cos(a)-Z*sin(a);g=Z*cos(a)+u*sin(a)
 rows=[]
 for j in range(8):
  b=j*1.554/7
  rows.append([q+g*(.081+.81*sin(b))+n*.131+(.849*e*cos(t)+.461*n*sin(t))*cos(b) for t in [k*tau/24 for k in range(24)]])
 join([list(reversed(row)) for row in rows],deep,24)
 pipe([q+g*.084+n*.131+(.847*e*cos(t)+.457*n*sin(t)) for t in [k*pi/12 for k in range(13)]],.063,blue,7)
 for j in range(3):
  ball(p+u*i*(.702+.163*j)-Z*(.39+.071*j)+n*(.517-.064*j),(.076,.13,.047),tang,8,5,ax)
 # muffs
 p=C+d*2.698
 for off,r,h,m in [(0,1.316,.44,deep),(.262,1.241,.304,orange),(.404,1.144,.181,ivory),(.545,1.072,.239,red),(.672,.859,.114,blue)]:
  disk(p+d*off,d,r,h,m,28,.057)
 patch(p+d*.733,d,.844,yellow,28)
 pins(p+d*.66,d,.967,8,.052,ivory)
 # headband
 pipe([C+d*(2.927*cos(a))+Z*2.788*sin(a) for a in [j*pi/26 for j in range(3,11)]],.244,orange,10)
 for j in range(3):
  p=C+Y*(1.208+j*.324)+d*(2.61-.222*j)-Z*.583
  n=(d*.796+Y*.606).normalized()
  rack(p,n,.187,.703,.127,rub,.082,.028)
# long windblown scarf tails
for i in [0,1]:
 pts=curve((-1.26,1.616,9.188),(-3.1,2.981,8.58),(-3.68,2.62,10.72-i*1.11),(-5.449+i*.82,2.277,10.27-i*1.265),16)
 rows=[]
 for j,p in enumerate(pts):
  a=(pts[min(j+1,16)]-pts[max(j-1,0)]).normalized()
  u=a.cross(Z).normalized();v=a.cross(u)
  rows.append([p+u*x+v*y for x,y in rect(.242,.847-.13*i,.097)])
 join(rows,red,12,colors=lambda i,j:ivory if j in [12,14] else berry if j==15 else red)
 for j in range(5):
  a=pts[-1]+Z*(j-2)*.145;rod(a,a-X*.21-Z*(.046+.048*cos(j)),.052,berry,6)
ball((-1.854,1.839,9.26),(.872,.568,.648),red)
for z,r,h,m in [(8.89,2.455,.473,berry),(9.084,2.573,.42,red),(9.312,2.574,.137,ivory),(9.535,2.633,.39,red)]:
 level(z,r,h,m,min(.133,h*.27),36)
for j in range(16):
 d=polar(j*tau/16)
 bolt(d*2.055+Z*8.17,d,.083,steel)
# beak socket
disk(H-F*.365,F,.952,.824,tang,28,.117)
disk(H-F*.022,F,.81,.275,blue,32,.071)
for j in [-1,1]:disk(H+j*X*.831,X,.254,.281,orange,12)
head=part('Core','Penguin_Yaw',T,base)
# beanie
level(13.404,2.141,.521,red,.146,36)
level(13.335,2.152,.125,ivory,.02,36)
lat(O,Z,[(13.605,1.927),(13.952,1.716),(14.176,1.298),(14.313,.749),(14.362,.301)],aqua,32)
for i in range(16):
 d=polar(tau*i/16)
 pipe([d*r+Z*z for z,r in [(13.507,1.971),(13.922,1.732),(14.158,1.327),(14.306,.751),(14.35,.28)]],.046,mint,6)
ball(Z*14.605,.536,snow,16,9)
for i in range(7):
 ball(Z*14.604+polar(i*tau/7)*.389,.209,snow,8,5)
p=Z*13.618+F*2.121
disk(p,F,.473,.19,blue,24);patch(p+F*.099,F,.438,num)
part('Cap','Beanie',T,head)
# beak gimbal
ball(H,(.729,.737,.733),blue,22,12)
gun=part('Core','Gimbal_Pitch',H,head)
def forward(y,r,h,m,n=24,b=.028):disk(H+F*y,F,r,h,m,n,b)
forward(.645,.645,.273,deep)
lat(H,F,[(.534,.596),(.711,.801),(.889,.805),(1.089,.692),(1.245,.582),(1.461,.568)],orange,32)
forward(1.424,.614,.202,tang,32)
forward(1.555,.572,.127,blue)
forward(1.63,.451,.081,steel)
forward(1.67,.383,.093,deep)
ball(H+F*1.705,(.324,.146,.324),ice,18,9)
ring(H+F*1.716,F,.321,.046,frost,22,6)
part('Bill','ChillJet',H,gun)
# B1 • two big independently driven fans on the fridge shoulders
FS=1.27
for i in [-1,1]:
 d=X*i;p=d*3.74+F*2.12+Z*5.86;n=(F+d*.41).normalized();u=Z.cross(n)
 beam(d*1.93+Z*6.039+F*1.2,p-n*.75,(.6,.62),blue,.063)
 k0=len(vs)
 lat(p,n,[(-.84,.521),(-.627,.822),(-.395,1.102),(.201,1.195),(.307,1.129),(.288,.991),(.114,.943),(-.314,.918),(-.423,.593)],deep,24,False)
 disk(p-n*.444,n,.918,.123,blue)
 disk(p-n*.41,n,1.118,.239,blue,24)
 lat(p-n*.1,n,[(-.13,1.19),(-.13,1.25),(.13,1.25),(.13,1.19)],orange,24,False)
 ring(p+n*.198,n,1.096,.16,ivory,24,7)
 for j in range(8):
  w=u*cos(j*pi/4)+Z*sin(j*pi/4)
  bolt(p+n*.323+w*1.106,n,.058,ivory)
 for j in [-1,0,1]:
  icicle(p+n*.178+u*j*.371-Z*1.032,-Z,.569+.235*i*j,.113)
 rescale(k0,p,FS)
 part('B1','Shroud'+str(i),O,base)
 for j in range(6):
  w=u*cos(j*pi/3)+Z*sin(j*pi/3);v=n.cross(w)
  slab(p,w,v,n,[(.165,-.062),(.577,-.336),(.814,-.329),(.919,-.128),(.914,.039),(.848,.099),(.627,.049),(.238,.125)],.172,ice,.031)
 disk(p+n*.043,n,.347,.72,steel,16)
 disk(p+n*.363,n,.285,.168,red,16)
 bolt(p+n*.455,n,.142,orange)
 rescale(0,p,.885*FS)
 o=part('B1','Rotor'+str(i),p,base)
 # restore world-space rest pose while making local Y the bearing
 a=atan2(n.x,-n.y);o.data.transform(Matrix.Rotation(-a,4,'Z'));o.rotation_euler.z=a
 # Gust • flat wind ribbons that leave the fan rim and curl up beside the tower
 for z,l,q0,c in [(.78,.8,.82,white),(-.62,1.3,.66,white)]:
  e=p+d*(.95+.5*l)+F*(1.35+.2*l)+Z*z*1.5
  a0=p+n*.75-d*1.2+Z*z*1.1
  pts=curve(a0,a0+n*.9+d*.3,e-d*1.0,e,10);turn=1 if z>-.2 else -1
  for j in range(1,17):
   t=j/16*5.3;q=q0*(1-.7*j/16);pts.append(e+Z*q0*turn+(d*sin(t)-Z*turn*cos(t))*q)
  m=len(pts)-1;limb_=[.02+.2*sin(pi*(j/m)**.8)**.75 for j in range(m+1)]
  rows=[]
  for j,g in enumerate(pts):
   e_=(pts[min(j+1,m)]-pts[max(j-1,0)]).normalized();a_=e_.cross(F).normalized();b_=e_.cross(a_)
   rows.append([g+a_*limb_[j]*cos(tau*k/8)+b_*limb_[j]*.42*sin(tau*k/8) for k in range(8)])
  join(rows,c,8)
 part('Gust','Swirl'+str(i),p,base)
# B2 • road icing plough with wide spray jets, jagged frozen teeth
for i in [-1,1]:
 d=X*i
 pipe([d*2.28+F*y+Z*z for y,z in [(1.83,2.714),(2.598,2.714),(2.997,2.59),(3.182,2.298),(3.205,1.26)]],.194,mint,10)
 disk(d*2.28+F*3.205+Z*1.886,Z,.253,.254,blue,12)
 for j in range(2):disk(d*2.28+F*3.205+Z*(2.193+.143*j),Z,.206,.075,ivory,10,.01)
p=Z*.971+F*3.296
rack(p,F,6.287,1.175,.695,blue,.296,.126)
rack(p+F*.224,F,6.293,.899,.352,aqua,.244,.077)
rack(p+F*.396,F,5.833,.586,.099,deep,.209,.041)
for j in range(-6,7):
 q=p+X*j*.423+F*.425
 rack(q,F,.322,.374,.102,frost,.086,.024)
 icicle(q-Z*.137,-Z+F*.154,.361+(.238 if j%2 else 0),.155)
for j in [-1,1]:
 rack(p+X*2.935*j+F*.168,F,.38,1.16,.744,orange,.11,.068)
 snowdrip(p+X*2.13*j+F*.379+Z*.355,F,.656,[(-.293,.31,.079),(-.102,.196,.094)])
# skid sign bolted to the middle of the plough
q=p+Z*1.74+F*.04
for j in [-1,1]:rod(q+X*j*.34-Z*1.3,q+X*j*.34-Z*.15,.085,steel,8)
DIA=[(0,-.5),(.5,0),(0,.5),(-.5,0)]
slab(q,X,Z,F,[(2.62*x,2.62*y) for x,y in DIA],.17,deep,.03)
emblem(q+F*.088,F,2.58,2.58,skid,DIA)
part('B2','RoadIcer',O,base)
# the rink • polished ice poured over the whole square, snow shovelled to its rim
def rim(a):
 e=3.93/(abs(cos(a))**5+abs(sin(a))**5)**.2
 return min(e*(1-.028-.028*sin(7*a+.6)-.022*sin(12*a+2)),4.9)
N=56;k0=len(vs);prof=[(1,0),(1.006,.07),(.978,.17),(.94,.2),(.62,.21)]
for f,z in prof:
 for j in range(N):vs.append(polar(j*tau/N)*rim(j*tau/N)*f+Z*z)
def ruv(i):return [(.5+vs[k].x/8.1,.5+vs[k].y/8.1) for k in i]
for r in range(4):
 for j in range(N):
  a=[k0+r*N+j,k0+r*N+(j+1)%N,k0+(r+1)*N+(j+1)%N,k0+(r+1)*N+j]
  if r<2:face(a,frost if r==0 else white)
  else:face(a,rink,ruv(a))
a=[k0+4*N+j for j in range(N)];face(a,rink,ruv(a),False)
for j in range(26):
 a=tau*j/26+random.uniform(-.06,.06);r=rim(a)-.3
 q=polar(a)*r
 if q.y<-2.75 and abs(q.x)<3.4:continue
 if j%4==1:crystal(q+Z*.08,(polar(a)*.35+Z).normalized(),random.uniform(.55,.95),.17)
 else:
  t=random.uniform(.2,.36);ball(q+Z*.17,(t*1.25,t,t*.72),snow,7,4)
for x in [-1,1]:
 for a,b,h,t in [(3.1,3.08,2.5,.5),(2.5,3.42,1.55,.36),(3.45,2.45,1.75,.36)]:
  q=X*x*a+Y*b+Z*.05;crystal(q,(X*x*.16+Y*.1+Z+(q-X*x*3.3-Y*3.2)*.18*V((1,1,0)).length).normalized(),h,t,white)
for g in vs:g.z=max(0,g.z);g.x=max(-3.98,min(3.98,g.x));g.y=max(-3.98,min(3.98,g.y))
part('B2','Rink',O,base)
# E1 • spyglass. Three draws of brass-bound telescope past the starboard cheek
p=C+X*2.96+F*1.75+Z*1.42
beam(p+F*.35,p-X*.95+Y*.5-Z*.22,(.6,.56),blue,.045)
for f,r,h,m in [(-.42,.36,.3,rub),(-.2,.44,.22,orange),(.42,.47,1.15,red),(.98,.56,.2,orange),(1.55,.575,1.05,ivory),(1.55,.6,.2,red),(2.12,.68,.22,orange),(2.82,.7,1.3,red),(2.5,.725,.12,ivory),(3.13,.725,.12,ivory)]:
 disk(p+F*f,F,r,h,m,18)
lat(p,F,[(3.42,.7),(3.62,.88),(4.02,.93),(4.12,.87),(4.1,.76),(3.86,.74)],blue,24,False)
ring(p+F*3.98,F,.93,.07,orange,24,6)
disk(p+F*3.86,F,.76,.1,deep,22)
ball(p+F*3.86,(.72,.26,.72),sky,16,6)
patch(p+F*4.13-X*.24+Z*.27,F,.15,white,12)
ring(p+F*4.03,F,.62,.035,frost,22,6)
disk(p+Z*.62+F*.42,Z,.17,.34,blue,12);disk(p+Z*.82+F*.42,Z,.23,.16,tang,12)
part('E1','Spyglass',T,head)
# E2 • frozen hourglasses. Time stands still inside solid ice
for i in [-1,1]:
 d=i*X;p=d*3.66+Y*.12
 for z in [.92,4.0]:
  beam(p+Z*z,p-d*1.75+F*1.2+Z*z,(.5,.46),blue,.05)
 for z,s_ in [(.62,1),(4.42,-1)]:
  disk(p+Z*z,Z,.9,.34,indigo,16,.07);disk(p+Z*(z+.2*s_),Z,.8,.16,orange,16)
 disk(p+Z*4.68,Z,.62,.22,indigo,14,.05);disk(p+Z*4.83,Z,.34,.18,orange,14)
 prof=[(.86,.7),(1.05,.79),(1.42,.8),(1.78,.68),(2.1,.42),(2.38,.2),(2.62,.2),(2.9,.42),(3.12,.6),(3.13,.61),(3.5,.8),(3.86,.79),(4.1,.7)]
 lat(p,Z,prof,ice,16,False,lambda a,j:orange if j<3 or 5<=j<8 else [white,frost,frost][a%3])
 lat(p,Z,[(3.12,.62),(3.2,.64),(3.24,.02)],orange,18,False)
 lat(p,Z,[(1.72,.735),(1.8,.7),(1.84,.68)],orange,18,False)
 for j in range(4):
  w=polar(pi/4+tau*j/4);rod(p+w*.86+Z*.75,p+w*.86+Z*4.28,.075,deep,8)
  ball(p+w*.86+Z*2.5,.14,orange,7,4)
 for j in range(6):
  w=polar(tau*(j+.5)/6);icicle(p+w*.84+Z*4.3,-Z,.5+.4*(j%3),.15,frost,5)
 ball(p+Z*4.6,(.86,.84,.2),snow,14,4)
part('E2','FrozenHourglass',O,base)
# B3 • Snowball heave. The penguin grows two flippers in red mittens and lifts a snowball bigger than its head
K=Z*13.882;A=(Z+F*.466).normalized()
SH=Z*8.95;Q=Z*18.02;BR=2.78
for i in [-1,1]:
 d=X*i;c=SH
 disk(c+d*2.72,d,.98,.5,deep,24,.06);disk(c+d*3.02,d,.9,.3,orange,24,.05);disk(c+d*3.2,d,.74,.2,ivory,24)
 arm=curve(c+d*2.95,c+d*6.1+Z*.25,d*5.0+Z*13.5,d*3.42+Z*16.05,17)
 inner=lambda a,j:ivory if (sin(tau*(a+.5)/14)*-i)<-.32 else blue
 limb(arm,[lerp(.95,.7,(j/17)**.8) for j in range(18)],[.66-.13*j/17 for j in range(18)],blue,inner)
 for a,m in [(3,orange),(4,red)]:
  k=arm[a];e=(arm[a+1]-arm[a-1]).normalized();limb([k-e*.13,k-e*.09,k+e*.09,k+e*.13],[.92,1.0,1.0,.92],[.66,.74,.74,.66],m)
 # fleece cuff
 k=arm[-1];e=(arm[-1]-arm[-2]).normalized()
 for j in range(9):
  a=tau*j/9;q=k+Y*.68*cos(a)+e.cross(Y)*.46*sin(a);ball(q,.33,snow,8,6)
 # mitten follows the ball
 pts=[k]+[Q+(d*cos(radians(a))+Z*sin(radians(a)))*(BR+.36) for a in [-24,-12,0,11,20,26,28]]
 limb(pts,[.66,1.0,1.18,1.16,.98,.66,.36,.03],[.44,.46,.46,.43,.38,.28,.17,.02],red,n=16)
 th=[Q+((d*cos(radians(a))+Z*sin(radians(a)))*cos(b)+F*sin(b))*(BR+.3) for a,b in [(-17,.2),(-10,.42),(0,.62),(7,.74),(9.5,.78),(10,.785)]]
 taper(th,[.36,.43,.42,.32,.17,.02],red,10)
part('B3','Flipper_Heave',SH,head)
ball(Q,BR,snow,34,20,(Y,Z,X))
for k,g in enumerate(vs):
 e=(g-Q).normalized();vs[k]=Q+e*(BR+.055*sin(5.1*e.x+3.3*e.z+1)*sin(4.3*e.y-2*e.z)+.035*sin(11*e.x+7*e.y)*sin(9*e.z+3*e.y))
for i in range(26):
 a=i*2.399;h=lerp(-.8,.98,(i+.5)/26);d=polar(a)*sqrt(1-h*h)+Z*h
 if abs(d.x)>.78:continue
 t=random.uniform(.34,.74);u,v,w=frame(d);ball(Q+d*(BR-.12),(t*.82,t*.36,t),[snow,white][i%2],10,6,(v,w,u))
part('Load','Snowball',Q,parts['B3'][0])
# magazine • three spare snowballs queue in a chute on the back of the fridge
for i in [-1,1]:
 d=X*i
 pipe([d*1.02+Y*2.2+Z*6.55,d*1.02+Y*2.75+Z*6.55,d*1.02+Y*3.0+Z*6.2,d*1.02+Y*3.0+Z*.95,d*1.02+Y*3.25+Z*.62,d*1.02+Y*3.74+Z*.62,d*1.02+Y*3.82+Z*1.25],.13,orange,8)
 for z in [1.6,4.0]:rod(d*1.02+Y*2.1+Z*z,d*1.02+Y*3.0+Z*z,.12,blue,8)
for z in [.62,2.6,4.6]:rod(X*-1.02+Y*(3.74 if z<1 else 2.6)+Z*z,X*1.02+Y*(3.74 if z<1 else 2.6)+Z*z,.09,steel,7)
rack(Y*3.05+Z*.55,Y,2.2,.3,1.7,blue,.1,.04)
for j in range(3):
 q=Y*3.02+Z*(1.62+1.86*j);ball(q,.94,snow,16,10,(Y,Z,X))
 for k in range(4):
  d=(polar(k*1.7+j+.4)+Z*sin(k*2.+j)).normalized();ball(q+d*.8,.26,white,8,5,(Y,Z,X))
part('B3','Magazine',O,base)
# B4 • snowmen. Two on the plough hold up the traffic
def snowman(p,i,arms=True):
 ball(p,1.009,snow,16,10)
 ball(p+Z*1.279,.812,white,16,10)
 for z in [-.31,.095]:
  ball(p+Z*z+F*.964,.121,blue,8,5)
 for j in [-1,1]:
  ball(p+Z*1.373+F*.754+X*.272*j,.112,blue,9,5)
  w=(X*j+Z*.59).normalized()
  rod(p+X*j*.681,p+w*1.652,.077,wood,8)
  rod(p+w*1.356,p+w*1.352+Z*.377,.062,wood,7)
  ball(p+w*1.589,(.212,.196,.282),red,9,6)
  disk(p+w*1.414,w,.209,.144,ivory,9,.016)
 rod(p+Z*1.218+F*.666,p+Z*1.087+F*1.399,.187,tang,11,0,.034)
 for j in range(-2,3):ball(p+F*.699+Z*(.914+.023*j*j)+X*j*.124,.052,rub,7,4)
 disk(p+Z*.606,Z,.834,.303,red,20,.078)
 rack(p+F*.888+X*.437*i+Z*.237,F,.317,.868,.174,red,.078,.041)
 disk(p+Z*1.867,Z,.957,.167,blue,20)
 disk(p+Z*2.209,Z,.626,.711,blue,16,.06)
 disk(p+Z*2.056,Z,.641,.172,red,16)
 ball(p+Z*2.577+X*i*.426,.21,snow,9,5)
for i in [-1,1]:
 q=X*i*2.33+F*3.25+Z*1.5;k0=len(vs)
 p=q+Z*.93
 snowman(p,i)
 # octagon on the belly
 w=p+F*1.36+Z*.12+X*i*.05
 OCT=[(.5/cos(pi/8)*cos(pi/8+k*pi/4),.5/cos(pi/8)*sin(pi/8+k*pi/4)) for k in range(8)]
 slab(w,X,Z,F,[(1.72*a,1.72*b) for a,b in OCT],.15,deep,.03);emblem(w+F*.08,F,1.66,1.66,stop,OCT)
 rescale(k0,q,.92)
 disk(q+Z*.03,Z,.9,.16,snow,14)
part('B4','RoadBlock',O,base)
# B5 • swept storm trails on a continuous carousel
def spiral(p,u,v,w,R,dy,h,t0,span,r,m,k=22):
 rows=[]
 for j in range(k+1):
  f=j/k;t=t0+span*f;d=u*cos(t)+v*sin(t);q=p+d*(R+dy*f)+w*h*f
  a=r*(.023+.977*sin(f*pi)**.65)
  rows.append([q+(d*.63*cos(i*tau/6)-w*sin(i*tau/6))*a for i in range(6)])
 join(rows,m,6)
def star(p,n,r,m,q=6):
 u,v,w=frame(n)
 for j in range(6):
  d=u*cos(pi*j/3)+v*sin(pi*j/3);e=w.cross(d)
  rod(p,p+d*r,.071*r,m,q)
  for k in [-1,1]:rod(p+d*r*.445,p+d*r*.721+k*e*r*.267,.065*r,m,q)
 disk(p,w,r*.219,r*.189,frost,6)
P=Z*8.025
for j in range(3):
 a=tau*j/3+.34
 spiral(P-Z*2.7,X,Y,Z,6.12,.62,3.3,a,2.24,.52,white)
 spiral(P-Z*4.5,X,Y,Z,5.95,.5,3.0,a-.05,2.15,.4,sky)
 d=polar(a+1.35)
 star(P+d*6.25-Z*3.2,(d+Z*.2).normalized(),1.15,white,4)
 star(P+polar(a+.62)*6.1-Z*.75,(polar(a+.62)+Z*.2).normalized(),.8,white,4)
 # a comet of snow cloud on every arm
 for k in range(11):
  f=k/10;t=a+.2+1.62*f;e=sin(pi*(.1+.74*f))**.9;g=(k*7%5)/5
  r_=(.4+.78*e)*(.84+.32*g);h=-.12+.62*f+[0,.26,-.16][k%3]*e
  c=P+polar(t)*(6.25+[-.1,.2,.05][k%3])+Z*h
  ball(c,(r_,r_*.84,r_),[snow,white][k%2],10,6,(polar(t),Z,polar(t+pi/2)))
  if k%4==1:ball(c+Z*r_*.62+polar(t+.09)*.12,(r_*.62,r_*.55,r_*.62),white,8,5,(polar(t),Z,polar(t+pi/2)))
 for k in range(7):
  d=polar(a+.28*k);ball(P+d*random.uniform(5.75,6.291)+Z*(-3.8+.42*k+random.uniform(-.618,.501)),random.uniform(.12,.27),snow,6,3)
part('B5','Whiteout_Spin',P,head)
# B6 • approved Ice Age head, unchanged: mortar, shoulder snowmen, globe, moons, crown
level(13.491,2.162,.505,blue,.103)
level(13.533,2.21,.141,ivory)
level(13.844,1.936,.282,tang)
ball(K,(1.721,1.68,.698),deep,24,10)
lat(K,A,[(.003,1.353),(.52,1.65),(1.467,1.712),(1.853,2.064),(2.192,2.095),(2.275,1.754),(2.074,1.632),(1.351,1.417)],aqua,32,False)
for f,r,h,m in [(.581,1.736,.278,blue),(1.006,1.717,.135,ivory),(1.463,1.875,.234,orange)]:
 disk(K+A*f,A,r,h,m,32)
ring(K+A*2.099,A,1.949,.246,red,36,8,lambda i,j:ivory if (i+2)%9<3 else red)
ring(K+A*2.242,A,1.737,.099,blue,32,6)
for i in range(12):
 u,v,_=frame(A);d=u*cos(tau*i/12)+v*sin(tau*i/12)
 rod(K+A*.654+d*1.677,K+A*1.465+d*1.73,.083,deep,8)
 bolt(K+A*1.867+d*2.07,d,.099,blue)
part('B6','SnowMortar',T,head)
for i in [-1,1]:
 d=X*i;p=d*3.127+Y*.41+Z*13.906
 beam(p-Z*.835,p-d*1.071-Z*1.621,(.562,.568),blue,.051)
 disk(p-Z*.941,Z,1.114,.283,deep,18)
 disk(p-Z*.823,Z,1.079,.175,orange,18)
 snowman(p,i)
part('B6','ShoulderSnowmen',T,head)
# Planet freezer. Ice crust on a world-sized snowball
G=K+A*3.886+Z*2.676+Y*.538
ball(G,2.662,cobalt,36,24)
def point(a,b,r):return G+V((cos(b)*sin(a),-cos(b)*cos(a),sin(b)))*r
# island shelves on a longitude / latitude grid
patches=[(-.838,.667,.622,.458),(-.594,.371,.341,.445),(-1.326,.591,.51,.315),(-.368,-.152,.484,.316),(-.29,-.47,.319,.33),(-.399,-.856,.198,.266),(.576,.037,.464,.47),(.667,-.306,.27,.443),(.672,.468,.528,.266),(1.473,.552,.802,.422),(1.617,.228,.382,.425),(2.18,-.618,.426,.262),(-2.55,.223,.59,.66),(-2.337,-.56,.345,.331)]
# Clip triangles to the coast and extrude just the exposed ice edge.
def coast(a,b):
 return max(abs(b)-1.125-.076*sin(6*a),1+.15*sin(21*a+12*b)+.16*sin(25*b-16*a)-min(((a-x)/w)**2+((b-y)/h)**2 for x,y,w,h in patches))
def vertex(a,b):return V((a,b,coast(a,b)))
N=36
for i in range(2*N):
 for j in range(N):
  v=[vertex((i+x)*pi/N-pi,(j+y)*pi/N-pi/2) for x,y in [(0,0),(1,0),(1,1),(0,1)]]
  for tri in [v[:3],[v[0],v[2],v[3]]]:
   poly=[];edge=[]
   for k,b in enumerate(tri):
    a=tri[k-1]
    if (b.z>=0)!=(a.z>=0):
     t=a.lerp(b,a.z/(a.z-b.z))
     edge.append(len(poly));poly.append(t)
    if b.z>=0:poly.append(b)
   if len(poly)<3:continue
   pts=[point(q.x,q.y,2.731) for q in poly]
   if (pts[1]-pts[0]).cross(pts[2]-pts[0]).length<1e-7:continue
   ix=len(vs);vs.extend(pts)
   face([ix+k for k in range(len(poly))],snow if abs(poly[0].y)>1.01 else mint,[(.5+q.x/tau*.97,.5+q.y/pi*.97) for q in poly])
   if edge:
    a,b=edge
    if b!=a+1:a,b=b,a
    l=len(vs);vs.extend([G+(pts[t]-G)*.964 for t in [a,b]])
    face([l,l+1,ix+b,ix+a],frost)
part('B6','IceAge_Globe',G,head)
n=(Z-X*.194-Y*.191).normalized()
ring(G,n,3.554,.145,orange,44,7)
ring(G,n,3.833,.058,ivory,44,6)
for i in range(4):
 u,v,_=frame(n);d=u*cos(i*pi/2)+v*sin(i*pi/2)
 ball(G+d*3.524,.415 if i%2 else .545,snow,14,8)
orbit=part('B6','Moons_Orbit',G,head)
orient=Z.rotation_difference(n);orbit.data.transform(orient.inverted().to_matrix().to_4x4());orbit.rotation_euler=orient.to_euler()
for j in range(12):
 d=polar(j*tau/12)
 q=K+A*1.974+d*1.977
 crystal(q,(d+Z*(1.016+.52*(j%2))).normalized(),2.499+.674*(j%2),.546)
 crystal(q-Z*.311,(d+Z*.51).normalized(),2.36,.443)
part('B6','GlacierCrown',T,head)
def modules(b,e):
 assert 0<=b<=6 and 0<=e<=6 and min(b,e)<=2
 keep=dict(Core=1,Cap=b<6,Bill=e<3,Gust=1<=b<5,Load=3<=b<6,B3=3<=b<6,E3=3<=e<6)
 for i in [1,2,4,5,6]:keep['B%d'%i]=b>=i;keep['E%d'%i]=e>=i
 return [k for k in keep if keep[k]]
def active(b,e):return [o for k in modules(b,e) for o in parts[k]]
# Ice beam • single target
# E3 • Freeze ray. The bill opens around a ray cannon fed by a reactor on the penguin's back
lat(H,F,[(.5,.62),(.72,.9),(1.05,.98),(1.42,.92),(1.66,.8),(1.7,.6)],orange,32)
forward(1.52,.93,.2,tang,32)
forward(2.75,.7,2.7,cobalt)
for f in [1.98,2.54,3.1,3.66]:
 ring(H+F*f,F,.76,.2,sky+glow,24,8)
 forward(f+.28,.98,.17,indigo,24);forward(f+.28,1.02,.06,orange,24)
for i in [-1,1]:
 d=X*i
 rack(H+d*1.02+F*2.86,d,2.7,.5,.3,blue,.16,.05);rack(H+d*1.18+F*2.86,d,2.2,.2,.09,orange,.08,.03)
lat(H,F,[(3.95,.8),(4.2,1.02),(4.6,1.3),(4.98,1.62),(5.16,1.66),(5.2,1.55),(5.1,1.42),(4.6,1.02),(4.5,.9)],indigo,28,False)
ring(H+F*5.1,F,1.62,.14,orange,32,8);ring(H+F*4.42,F,1.17,.09,ivory,28,6)
forward(4.55,1.0,.1,white+glow,24)
ball(H+F*4.6,(.8,.42,.8),white+glow,18,9)
for j in range(6):
 a=tau*j/6;d=X*cos(a)+Z*sin(a);crystal(H+F*4.85+d*1.5,(F+d*.42).normalized(),1.25,.27)
part('E3','RayCannon',H,gun)
# the beam itself, a short frozen sample. Replace it with the real effect in the engine
BL=6.0
taper([H+F*(4.7+BL*j/14) for j in range(15)],[.46+.05*sin(j*1.9) if j<11 else .46*(1-((j-10)/4.02)**2)**.5+.01 for j in range(15)],white+glow,14)
for k in range(3):
 taper([H+F*(4.75+(BL-.4)*j/40)+(X*cos(k*tau/3+j*.29)+Z*sin(k*tau/3+j*.29))*(.6+.07*sin(j*.7))*(1 if j<30 else 1-(j-30)/14) for j in range(41)],[.03+.13*sin(pi*j/40)**.5 for j in range(41)],[cobalt,sky,cobalt][k]+glow,6)
for f,r in [(6.1,1.05),(7.9,.86)]:ring(H+F*f,F,r,.07,sky+glow,26,6)
part('E3','FX_Beam',H,gun)
# backpack reactor
J3=Z*16.35+Y*3.85
rack(Y*3.0+Z*11.75,Y,2.9,3.1,1.3,blue,.4,.12)
rack(Y*3.62+Z*11.75,Y,2.3,2.4,.2,orange,.3,.05)
for j in range(4):rack(Y*3.75+Z*(11.0+.5*j),Y,1.8,.24,.14,steel,.1,.03)
rod(Y*3.2+Z*12.9,J3-Z*1.7,.72,deep,18,.05,.6)
for z in [13.55,13.95]:ring(Y*lerp(3.2,3.85,(z-12.9)/1.75)+Z*z,Z,.72,.13,orange,20,7)
lat(J3,Z,[(-2.12,.5),(-1.98,1.0),(-1.62,1.42),(-1.2,1.66),(-1.08,1.68),(-1.06,1.5),(-1.4,1.2)],blue,28,False)
ring(J3-Z*1.12,Z,1.66,.12,orange,28,7)
for j in range(4):
 a=tau*j/4+.28;d=polar(a)
 taper([J3+(d*cos(radians(t))+Z*sin(radians(t)))*2.0 for t in range(-36,64,9)],[.2,.24,.26,.27,.27,.26,.24,.22,.19,.16,.12,.05],indigo,8,lambda i,k:orange if k in [1,2] else frost if k>8 else indigo)
for i in [-1,1]:
 d=X*i
 pts=curve(d*1.3+Y*3.1+Z*11.0,d*4.6+Y*3.9+Z*10.6,d*4.9+F*1.2+Z*8.7,d*1.42+F*2.5+Z*9.86,26)
 pipe(pts,.27,tang,10,False,lambda a,j:deep if j%4==0 else tang)
 for k in [0,-1]:ball(pts[k],.42,blue,12,8)
ring(J3,F,2.62,.2,indigo,40,8);ring(J3,F,2.84,.08,orange,40,6)
for j in range(6):
 a=tau*j/6;d=X*cos(a)+Z*sin(a);disk(J3+d*2.66,d,.36,.46,blue,10);crystal(J3+d*2.86,d,.95,.3)
part('E3','Reactor',T,head)
# glowing core with an ice tuft, turns on Z inside the claws
ball(J3,1.6,sky+glow,16,9);crystal(J3+Z*1.36,Z,1.0,.42)
for j in range(5):
 d=polar(j*tau/5+.3);crystal(J3+Z*1.2+d*.6,(Z+d*.7).normalized(),.86,.3)
part('E3','Core_Spin',J3,head)
# E4 • double damage. A comic-book starburst on the port muff, reticle on the spyglass
for i in [-1,1]:
 d=X*i;big=i==-1
 n=(d+F*.55).normalized() if big else d
 q=C+d*3.98+F*.5+Z*.12 if big else C+d*3.428
 u=Z.cross(n);R0,R1=(2.3,1.62) if big else (1.62,1.2)
 rod(C+d*3.2,q,.6,deep,14)
 for k,m,g in [(1.0,red,0),(.87,orange,.1)]:
  slab(q+n*g,u,Z,n,[((R0 if j%2 else R1)*k*cos(tau*j/24+.13),(R0 if j%2 else R1)*k*sin(tau*j/24+.13)) for j in range(24)],.2,m,.04)
 r=1.42 if big else 1.02
 disk(q+n*.2,n,r,.24,deep,28);patch(q+n*.325,n,r*.985,double,28)
p=C+X*2.96+F*(1.75+4.3)+Z*1.42
ring(p,F,.98,.09,red,28,7)
for w in [Z,-Z,X,-X]:rod(p+w*.32,p+w*1.3,.075,red,8)
part('E4','DoubleDamage',T,head)
# E5 • ice bombs. Round, black and lit, with frozen shrapnel already bursting out
for i in [-1,1]:
 d=X*i;q=C+d*2.62+Z*2.98+Y*.35;n=(d*.42+Z).normalized()
 rod(C+d*1.85+Z*1.55+Y*.3,q,.5,blue,14)
 lat(q,n,[(-1.12,.5),(-.98,.86),(-.74,1.06),(-.66,1.0),(-.8,.7)],orange,20,False)
 ball(q,1.12,rub,22,13)
 a,b,_=frame(n)
 disk(q+n*1.08,n,.42,.34,steel,14);disk(q+n*1.24,n,.46,.12,orange,14)
 fuse=curve(q+n*1.2,q+n*2.0,q+n*2.15+F*.5+d*.2,q+n*1.95+F*1.0+d*.55,8);pipe(fuse,.1,rope,7)
 for j in range(9):
  w=(X*cos(j*tau/9)+Z*sin(j*tau/9)+F*(.5 if j%2 else -.1)).normalized();rod(fuse[-1],fuse[-1]+w*(.74 if j%2 else .5),.15,[orange,tang][j%2]+glow,5,0,.012)
 ball(fuse[-1],.2,white+glow,8,6)
 for j in range(9):
  t=tau*j/9+.2;w=(a*cos(t)+b*sin(t)+n*.42);w=(w+Y*.35).normalized()
  if w.dot(F)>.72:continue
  crystal(q+w*.8,w,1.35+.5*(j%2),.36)
 patch(q+F*1.13,F,.54,yellow,18)
part('E5','IceBombs',T,head)
# E6 • levitating absolute-zero halo and giant antipodal focusing blades
J=C+Y*4.097+Z*3.78
rod(C+Y*1.665+Z*.884,J,.739,blue,20)
disk(J,F,1.172,.762,indigo,24,.092)
disk(J+Y*.533,Y,.853,.377,orange,24)
patch(J+Y*.725,Y,.789,num)
part('E6','Dynamo',T,head)
ring(J,F,4.05,.318,indigo,48,8)
ring(J,F,4.372,.142,orange,48,6)
ring(J,F,3.735,.107,frost,48,6)
for j in range(6):
 a=tau*j/6+pi/2;d=X*cos(a)+Z*sin(a);u=F.cross(d)
 rod(J+d*.642,J+d*4.062,.216,deep,8)
 for k in [-1,1]:rod(J+d*2.093,J+d*3.018+u*k*.892,.146,orange,8)
 rod(J+d*2.244,J+d*3.949,.13,ice,8)
 disk(J+d*4.064,d,.576,.869,blue,12)
 disk(J+d*4.291,d,.608,.256,orange,12)
 crystal(J+d*4.326,d,2.589,.654)
 for k in [-1,1]:
  crystal(J+d*4.591+u*k*.206,(d+u*k*1.225).normalized(),1.986,.446)
  disk(J+d*3.967+u*k*.764,u,.383,.234,steel,12)
  w=(d+u*k*.56).normalized()
  crystal(J+w*4.326,w,.912,.352)
part('E6','AbsoluteZero_Spin',J,head)
# E6 • approved beam cage and crosshair prongs, seat of the split lance
forward(.656,.622,.228,orange)
forward(.727,.711,.31,blue)
forward(1.035,.637,.617,steel)
forward(2.183,.518,2.463,cobalt)
forward(2.229,.558,2.31,ice)
for j in range(6):
 a=j*tau/6;d=X*cos(a)+Z*sin(a)
 rod(H+d*.533+F*1.091,H+d*.533+F*3.376,.091,frost,8)
for f in [1.356,1.966,2.576,3.186]:
 forward(f,.727,.215,indigo,16)
 forward(f,.821,.125,deep,16)
for f in [1.035,3.49]:
 forward(f,.878,.26,blue)
 forward(f,.902,.095,orange)
for i in [-1,1]:
 d=X*i
 rack(H+d*.833+F*2.281,d,2.756,.429,.332,blue,.146,.056)
 rack(H+d*1.004+F*2.281,d,2.418,.226,.093,ice,.088,.03)
 for j in range(3):
  bolt(H+d*1.036+F*(1.46+j*.278),d,.079,steel)
lat(H,F,[(3.464,.647),(3.722,.831),(3.962,.849),(4.047,.758),(4.05,.521),(3.935,.463)],indigo,12,False)
ring(H+F*3.956,F,.793,.102,steel,18,6)
forward(3.968,.627,.197,deep)
ball(H+F*4.053,(.481,.239,.481),ice,16,8)
ring(H+F*4.061,F,.51,.041,frost,16,6)
part('E6','BeamCage',H,gun)
for j in range(4):
 a=tau*j/4+pi/4;d=X*cos(a)+Z*sin(a);u=F.cross(d)
 box(H+F*3.784+d*.945,(.26,.314,.746),red,.068,(u,-d,F))
 box(H+F*4.134+d*1.113,(.228,.454,.173),orange,.042,(u,-d,F))
part('E6','Crosshair',H,gun)
# E6 • split lance
for i in [-1,1]:
 d=X*i
 q=H+F*3.026+d*.957
 u=Z.cross(d)
 poly=[(.953*i,-.343),(-.449*i,-.54),(-1.753*i,-.459),(-3.122*i,-.028),(-3.105*i,.113),(-1.576*i,.533),(-.474*i,.612),(.953*i,.326)]
 slab(q+d*.217,u,Z,d,poly[::-1] if i==1 else poly,.435,indigo,.089)
 crystal(H+F*3.626+d*1.206,F,2.916,.384,frost)
 rod(q+d*.463-F*.837,q+d*.463+F*1.466,.124,orange,10)
 disk(q+d*.426,d,.538,.249,blue,18)
 disk(q+d*.568,d,.442,.185,orange,16)
 patch(q+d*.668,d,.386,yellow,16)
 for j in [-1,1]:
  w=(d+j*Z*.708).normalized()
  crystal(H+F*3.457+w*1.07,(F+w*.705).normalized(),1.852,.309)
for f in [4.474,5.391]:
 ring(H+F*f,F,.793,.124,ice,24,6)
 ring(H+F*f,F,.936,.075,orange,24,6)
crystal(H+F*4.018,F,2.146,.532,white)
part('E6','ZeroLance',H,gun)
# export all nodes first, then author collection toggles for the default base view
if 'save' in sys.argv:
 bpy.context.view_layer.update()
 head['Motion']='Yaw • local Z, continuous'
 gun['Motion']='Pitch • local X, -10° to +30° (positive down)'
 parts['B3'][0]['Motion']='Throw • local X, -35° wind-up to +12° release'
 for k in ['B1','B5','B6','E3','E6']:
  for o in parts[k]:
   if 'Rotor' in o.name or 'AbsoluteZero' in o.name:o['Motion']='Spin • local Y'
   elif any(c in o.name for c in ['Whiteout','Globe','Moons','Core_Spin']):o['Motion']='Spin • local Z'
 for k,obs in parts.items():
  for o in obs:o['BaseVisible']=k in modules(0,0)
 bpy.ops.object.select_all(action='SELECT')
 bpy.context.view_layer.objects.active=base
 bpy.ops.export_scene.gltf(filepath=D+'/freezer.glb',use_selection=True,export_yup=True,export_extras=True)
 bpy.ops.object.select_all(action='DESELECT')
 for k in ['Core','Cap','Bill','Gust','Load']+['B'+str(j) for j in range(1,7)]+['E'+str(j) for j in range(1,7)]:
  co=bpy.data.collections.new(k)
  s.collection.children.link(co)
  for o in parts[k]:
   s.collection.objects.unlink(o)
   co.objects.link(o)
  co.hide_render=k not in modules(0,0)
  bpy.context.view_layer.layer_collection.children[k].hide_viewport=co.hide_render
 for area in bpy.context.screen.areas:
  if area.type=='VIEW_3D':
   v=area.spaces.active;v.overlay.show_overlays=False;v.shading.type='SOLID';v.shading.color_type='TEXTURE';v.shading.light='STUDIO';v.shading.show_cavity=True;v.shading.cavity_type='WORLD'
   rv=v.region_3d;rv.view_distance=25;rv.view_location=Z*7.36;rv.view_rotation=V((10,24,-4)).to_track_quat('-Z','Y')
 bpy.ops.wm.save_as_mainfile(filepath=D+'/freezer.blend',compress=True)
