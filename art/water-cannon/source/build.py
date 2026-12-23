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
M=bpy.data.materials.new('Riptide | sunburnt enamel & salt • PBR')
M.use_nodes=True
nodes=M.node_tree.nodes;link=M.node_tree.links.new;bs=nodes['Principled BSDF']
for i,f in enumerate(['Enamel','Salt']):
 t=nodes.new('ShaderNodeTexImage');t.image=bpy.data.images.load(os.path.join(SRC,'work/'+f+'.png'));t.image.pack();t.location=(-810,260-i*400)
 if not i:link(t.outputs[0],bs.inputs[0])
 else:
  t.image.colorspace_settings.name='Non-Color'
  sep=nodes.new('ShaderNodeSeparateColor');sep.location=(-400,-120);link(t.outputs[0],sep.inputs[0])
  link(sep.outputs[1],bs.inputs['Roughness']);link(sep.outputs[2],bs.inputs['Metallic'])
X=V((1,0,0));Y=V((0,1,0));Z=V((0,0,1));F=-Y;O=V((0,0,0));H=Z*12.02;T=Z*8.41
aqua,orange,red,ivory,blue,rub,steel,gold,wood,rope,deep,water,yellow,badge,dial,danger=range(16)
random.seed(43)
def frame(d):
 w=V(d).normalized();u=(Y if abs(w.x)>.93 else X);v=w.cross(u).normalized();return v.cross(w),v,w
def polar(a):return X*cos(a)+Y*sin(a)
def start():
 global vs,fs,uvs,sm
 vs=[];fs=[];uvs=[];sm=[]
def face(ids,m,uv=None,smooth=True):
 fs.append(ids);sm.append(smooth)
 if uv is None:uv=[(.5+.46*cos(tau*i/len(ids)),.5+.46*sin(tau*i/len(ids))) for i in range(len(ids))]
 uvs.extend([((m%4+.009+.982*u)/4,(3-m//4+.009+.982*v)/4) for u,v in uv])
def finish(name,origin,parent=None):
 me=bpy.data.meshes.new(name);me.from_pydata([p-origin for p in vs],[],fs)
 me.materials.append(M);me.polygons.foreach_set('use_smooth',sm)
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
start()
# plinth and vertical accumulator
level(.215,2.19,.43,blue,.09,24);level(.5,1.96,.22,steel)
level(.81,1.81,.44,deep,.06)
lat(O,Z,[(.83,1.46),(1,1.64),(1.37,1.81),(1.72,1.84),(5.95,1.84),(6.46,1.78),(6.87,1.48),(7.1,1.1)],aqua,40)
for z,r,h,c in [(1.48,1.88,.16,blue),(1.67,1.87,.14,gold),(2.02,1.851,.24,ivory),(5.69,1.852,.14,ivory),(6,1.875,.34,orange),(6.32,1.872,.22,blue),(7.2,1.26,.62,steel)]:level(z,r,h,c,min(.04,h*.19),40)
# square array of dock piles, broad sloping shoulders
for i in range(4):
 d=polar(pi/4+i*pi/2);u=Z.cross(d)
 q=d*3.19
 box(q+Z*.18,(1.27,1.34,.36),blue,.075)
 box(q+Z*.42,(1.13,1.18,.21),steel,.046)
 for a in [-1,1]:
  for b in [-1,1]:bolt(q+X*a*.438+Y*b*.45+Z*.522,Z,.083,blue)
 def timber(z):return d*(3.25-z*.119)+Z*z
 rod(timber(.36),timber(7.66),.499,wood,12,0,.395)
 for z,r,h,c in [(.75,.571,.56,deep),(1.03,.565,.111,gold),(2.08,.511,.25,red),(5.8,.477,.31,blue),(7.2,.52,.58,deep)]:
  rod(timber(z-h/2),timber(z+h/2),r,c,12,.028)
  if h>.23:bolt(timber(z)+d*(r-.02),d,.091)
 for z in [1.37,1.47,1.57,6.31,6.42,6.53]:ring(timber(z),Z-d*.119,.49 if z<2 else .445,.061,rope,12,6)
 for a in [-1,1]:
  beam(timber(5.82),d*2.36+u*a*1.56+Z*7.52,(.28,.29),wood,.032)
 for z in [2.08,5.8]:beam(timber(z),d*1.64+Z*z,(.38,.33),blue)
# vertical external feed plumbing
for side in [-1,1]:
 d=X*side
 def pt(a,b):return d*a+Z*b
 path=[pt(1.28,.88),pt(2.06,.88)]+[pt(2.06+.64*sin(t),1.52-.64*cos(t)) for t in [j*pi/12 for j in range(1,7)]]+[pt(2.7,5.78)]+[pt(2.06+.64*cos(t),5.78+.64*sin(t)) for t in [j*pi/12 for j in range(1,7)]]+[pt(1.28,6.42)]
 pipe(path,.374,orange,16)
 for z in [1.82,5.46]:
  rod(pt(2.7,z-.163),pt(2.7,z+.163),.46,blue,16,.04)
  rod(pt(2.7,z-.052),pt(2.7,z+.052),.473,steel,16)
  rod(pt(1.7,z),pt(2.64,z),.14,blue)
 for z in [2.18,2.31,5.09]:rod(pt(2.7,z-.038),pt(2.7,z+.038),.382,ivory,16)
 p=pt(2.7,3.33)
 rod(p-Z*.34,p+Z*.34,.45,deep,16,.05);v=(F*.811+d*.585).normalized();rod(p+v*.26,p+v*.65,.184,gold,12,.026);wheel(p+v*.71,v,.49)
 for z in [2.87,3.79]:
  rod(pt(2.7,z-.055),pt(2.7,z+.055),.442,steel,16,.021)
  pins(pt(2.7,z+.055),Z,.406,8,.043,blue)
# ID plates, access hatch
for d in [F,Y]:
 p=d*1.87+Z*4.19;u=Z.cross(d)
 box(p,(2.03,2.31,.24),blue,.05,(u,Z,d),.22)
 sticker(p+d*.123,d,2,2.28,badge)
 p=d*1.86+Z*1.53
 rod(p-d*.42,p+d*.18,.824,blue,24,.07);rod(p+d*.17,p+d*.244,.706,steel,24,.024)
 pins(p+d*.246,d,.626,10,.059,blue)
 rod(p+d*.22,p+d*.305,.527,deep,24,.032);rod(p+d*.26,p+d*.526,.135,gold);wheel(p+d*.595,d,.374)
# inspection ladder at right front
d=polar(-pi*.375);u=Z.cross(d)
for i in [-1,1]:
 p=d*3.42+u*i*.343
 rod(p+Z*.49,p+Z*8.078,.055,steel,8)
 pipe([p+Z*7.99,p+Z*8.32,p+Z*8.46-d*.035,p+Z*8.565-d*.132,p+Z*8.565-d*.285,p+Z*8.46-d*.425,p+Z*8.031-d*.425],.055,orange,8)
 for z in [1.92,3.68,5.66,7.42]:
  rod(p+Z*z,p+Z*z-d*1.985+u*(.94-i*.29),.052,blue,8)
  rod(p+Z*(z-.067),p+Z*(z+.067),.078,orange,8)
for i in range(25):
 p=d*3.42+Z*(.62+i*.312)
 rod(p-u*.352,p+u*.352,.045,steel if i%5 else orange,8)
# catwalk
level(7.51,3.06,.24,blue,.047);level(7.74,3.23,.28,orange)
level(7.92,3.25,.13,ivory,.025);level(8.015,3.15,.077,deep,.02)
level(8.187,2.13,.283,rub);level(8.339,2.01,.142,steel,.019)
for j in range(20):
 d=polar(tau*j/20)
 bolt(d*3.224+Z*7.744,d,.068,blue)
for j in range(16):
 t=tau*j/16;d=polar(t);u=Z.cross(d)
 if j==13:continue
 p=d*3
 rod(p+Z*8,p+Z*8.895,.051,blue,8);rod(p+Z*8.01,p+Z*8.18,.093,gold,8)
for j in [-7,37]:
 d=polar(tau*j/48)
 rod(d*3+Z*8,d*3+Z*8.875,.061,blue,8)
 rod(d*3+Z*8.02,d*3+Z*8.171,.094,gold,8)
 ball(d*3+Z*8.865,.088,orange,8,5)
for z,r,c in [(8.864,.068,orange),(8.455,.031,steel)]:
 pipe([polar(tau*j/48)*3+Z*z for j in range(-7,38)],r,c,8)
# service placard
p=polar(-pi*.75)*3.375+Z*3.16;d=polar(-pi*.75);u=Z.cross(d)
box(p,(1.137,.74,.12),blue,.038,(u,Z,d));sticker(p+d*.061,d,1.11,.712,danger)
# throwable flotation ring and beckets
d=polar(-pi*.75);u=Z.cross(d);p=d*3.287+Z*4.645
ring(p,d,.637,.178,red,40,9,lambda i,j:ivory if (i+2)%10<4 else red)
pipe([p+(u*cos(t)+Z*sin(t))*(.794+.116*abs(sin(t*2))) for t in [tau*j/48 for j in range(48)]],.032,rope,6,True)
for j in range(4):
 t=pi*j/2;v=cos(t)*u+sin(t)*Z
 ring(p+v*.647,d.cross(v),.181,.034,rope,12,6)
rod(p-d*.788,p-d*.13,.183,blue)
box(p-Z*.622-d*.274,(.24,.59,.257),gold,.048,(u,-d,Z))
box(p+Z*.622-d*.274,(.24,.68,.237),gold,.048,(u,-d,Z))
base=finish('01 • Dock and accumulator',O)
start()
# rotating pedestal
level(8.53,2.07,.24,blue)
level(8.755,1.93,.26,aqua)
level(8.945,1.82,.144,gold,.025)
level(9.13,1.605,.28,blue)
for j in range(16):
 d=polar(tau*j/16);box(d*1.922+Z*8.738,(.179,.066,.146),ivory,0,(Z.cross(d),-d,Z))
for side in [-1,1]:
 d=side*X;u=Z.cross(d)
 # flared wishbones
 p=d*2.228
 poly=[(-1.24,8.85),(1.24,8.85),(1.39,9.26),(1.07,12.19),(.8,12.63),(-.8,12.63),(-1.07,12.19),(-1.39,9.26)]
 slab(p,u,Z,d,poly,.56,deep,.086)
 box(d*1.69+Z*9.095,(2.5,1.67,.529),blue,.084,(u,-d,Z),.22)
 box(d*1.77+Z*9.387,(2.37,1.46,.16),gold,.046,(u,-d,Z),.148)
 # pipe from base via rotary side union
 path=[d*1.89+Z*9.13,d*2.349+Z*9.13]+[d*(2.349+.635*sin(t))+Z*(9.765-.635*cos(t)) for t in [i*pi/14 for i in range(1,8)]]+[d*2.984+Z*11.52]
 pipe([pp+Z*.197 for pp in path],.343,aqua,16)
 for z,c in [(10.065,blue),(10.24,ivory),(10.81,gold)]:
  rod(d*2.984+Z*(z-.069),d*2.984+Z*(z+.069),.396,c,16,.029)
 p=H
 for a,b,r,c in [(1.505,2.159,.822,steel),(2.146,2.599,1.212,orange),(2.585,2.741,1.064,ivory),(2.72,3.219,.953,blue),(3.16,3.344,.792,gold),(3.326,3.398,.711,deep)]:
  rod(p+d*a,p+d*b,r,c,32,.033)
 for j in range(10):
  a=tau*j/10;bolt(p+d*2.593+1.128*(u*cos(a)+Z*sin(a)),d,.067,blue)
 sticker(p+d*3.4,d,1.395,1.395,dial,True)
 # lift struts
 for k in [-1,1]:
  a=d*2.426+Y*k*.931+Z*9.34;b=d*2.429+Y*k*.64+Z*11.33
  rod(a-Z*.12,a+Z*.113,.189,blue,10,.02);rod(a,b,.101,steel,10);rod(a,a.lerp(b,.59),.156,red,10,.029);rod(a.lerp(b,.56),a.lerp(b,.642),.182,blue)
# striped bumper
for side in [-1,1]:
 p=Y*side*1.589+Z*9.074
 box(p,(1.64,.29,.496),deep,.074)
 for i in [-2,-1,0,1,2]:
  q=p+Y*side*.187+X*i*.277
  box(q,(.132,.089,.312),orange,0,(X*.94-Z*.341,Y,X*.341+Z*.94))
head=finish('02 • Slew carriage [Z]',T,base)
start()
def barrel(pr,c,n=40,cap=True,cols=None):lat(H,F,pr,c,n,cap,cols,-pi/2)
def band(y,r,h,c,b=.04,n=40):
 rod(H+F*(y-h/2),H+F*(y+h/2),r,c,n,b)
# gold pressure bottle, racing livery
shell=[(-3.79,.495),(-3.734,.896),(-3.57,1.259),(-3.265,1.54),(-2.836,1.728),(-2.364,1.801),(-.86,1.82),(.66,1.768),(1.39,1.658),(1.89,1.43),(2.21,1.18),(2.345,.994)]
barrel(shell,orange,48)
def R(y):
 for (a,r),(b,t) in zip(shell,shell[1:]):
  if a<=y<=b:return r+(t-r)*(y-a)/(b-a)
 return 1
def stripe(a,b,c,st=-3.57,en=2.21):
 yy=[st]+[y for y,r in shell if st<y<en]+[en];k=math.ceil((b-a)*10)
 for y,z in zip(yy,yy[1:]):
  for i in range(k):
   idx=len(vs)
   for t,f in [(i,y),(i+1,y),(i+1,z),(i,z)]:
    t=a+(b-a)*t/k;vs.append(H+F*f+(X*cos(t)+Z*sin(t))*(R(f)+.016))
   face([idx,idx+1,idx+2,idx+3],c,[(i/k,.08),((i+1)/k,.08),((i+1)/k,.92),(i/k,.92)])
for a,b,c in [(-.238,.238,aqua),(-.268,-.238,blue),(.238,.268,blue),(-.317,-.268,ivory),(.268,.317,ivory)]:stripe(pi/2+a,pi/2+b,c)
stripe(pi*1.5-.792,pi*1.5+.792,ivory)
for y,r,h,c in [(-2.68,1.854,.257,red),(-2.418,1.834,.083,ivory),(-3.708,.959,.181,blue),(-3.841,.78,.185,steel),(-3.93,.676,.103,deep)]:band(y,r,h,c,min(.03,h*.24))
pins(H+Y*3.994,Y,.535,8,.072,gold)
# dorsal surf fin
poly=[(-.86,1.704),(-1.095,1.935),(-1.42,2.226),(-1.98,2.563),(-2.604,2.767),(-2.659,2.699),(-2.43,2.147),(-2.441,1.725)]
# front to back in Y
poly=[(-a,b) for a,b in poly][::-1]
slab(H,Y,Z,X,poly,.245,red,.051)
# recessed racing roundel on crown
p=H+F*.052+Z*1.856
n=(Z+F*.034).normalized();v=n.cross(X)
rod(p-n*.27,p,.787,blue,40,.022)
rod(p,p+n*.026,.728,ivory,40,.009)
q=p+n*.028-X*.22
p0=rect(.489,.782,.205);p1=rect(.206,.511,.096)
for i in range(len(p0)):
 idx=len(vs)
 for arr,j in [(p0,i-1),(p0,i),(p1,i),(p1,i-1)]:
  x,y=arr[j];vs.append(q+X*x+v*y)
 face(list(range(idx,idx+4)),blue,[(.1,.1),(.9,.1),(.9,.9),(.1,.9)])
idx=len(vs)
pts=[(.225,-.387),(.413,-.387),(.413,.382),(.224,.382),(.055,.235),(.136,.098),(.225,.154)]
for a,b in pts:vs.append(q+(.22+a)*X+b*v)
face(list(range(idx,len(vs))),blue)
# feed neck
barrel([(1.91,1.293),(2.09,1.39),(2.235,1.39),(2.31,1.28),(2.51,1.26),(2.612,1.158),(3.858,1.003),(4.39,1.145)],blue)
band(2.215,1.426,.156,ivory)
band(2.559,1.313,.179,steel)
barrel([(2.641,1.14),(2.743,1.191),(3.964,1.103),(4.254,1.179)],aqua)
for y,r in [(2.804,1.202),(3.11,1.189),(3.42,1.169),(3.728,1.148),(4.024,1.153)]:band(y,r+.023,.099,deep,.022,32)
# longitudinal raised vanes and cream pinstripe
for j in range(8):
 a=tau*(j+.5)/8;d=X*cos(a)+Z*sin(a);u=F.cross(d)
 box(H+d*1.172+F*3.351,(.218,.183,1.413),orange if j%2 else ivory,.042,(u,-d,F))
# flared bell with lifebuoy collar and recessed vortex
barrel([(4.029,1.064),(4.168,1.265),(4.28,1.289),(4.425,1.241),(4.649,1.255),(5.07,1.523),(5.24,1.57),(5.55,1.53),(5.696,1.443),(5.714,1.161),(5.63,1.075),(5.19,.996),(4.98,.784)],red,48,False)
band(4.286,1.326,.165,blue)
band(4.507,1.275,.108,ivory,.027)
barrel([(4.89,1.431),(5.026,1.53),(5.074,1.541)],ivory,48,False)
ring(H+F*5.451,F,1.443,.213,red,48,10,lambda i,j:ivory if (i+2)%12<4 else red)
barrel([(5.605,1.272),(5.714,1.301),(5.834,1.245),(5.854,1.086),(5.77,.995),(5.269,.938),(5.082,.786)],blue,48,False)
ring(H+F*5.838,F,1.116,.049,steel,48,6)
pins(H+F*5.85,F,1.208,12,.052,gold)
barrel([(5.682,.997),(5.278,.952),(5.205,.829),(5.06,.795)],deep,40,False)
ring(H+F*5.438,F,.906,.073,aqua,40,7)
band(5.164,.881,.097,water,.021)
# eyes and cheek vents
for side in [-1,1]:
 d=X*side;u=Z.cross(d)
 for j in range(3):
  q=H+Y*(1.319+j*.361)+Z*.29+d*1.773
  a=.279;ax=(u*cos(a)-Z*sin(a)*side,u*sin(a)*side+Z*cos(a),d)
  box(q,(.299,1.063,.154),red,.034,ax,.145)
  box(q+d*.082,(.198,.911,.069),blue,.025,ax,.096)
 # torpedo eyes inset in metal goggles
 n=(d*.849+F*.419+Z*.31).normalized()
 U=Z.cross(n).normalized();W=n.cross(U).normalized();p=H+F*1.337+d*1.361+Z*.625
 ax=(U,W,n)
 ball(p,(.686,.696,.307),blue,24,12,ax)
 ball(p+n*.128,(.609,.611,.277),ivory,24,12,ax)
 q=p+n*.359-U*side*.183-W*.113
 ball(q,(.353,.383,.124),deep,20,10,ax)
 ball(q+n*.054,(.303,.337,.112),rub,20,10,ax)
 ball(q+n*.157+U*.073+W*.103,.084,ivory,10,6)
 # visor
 a=-side*.316
 e=U*cos(a)-W*sin(a);g=U*sin(a)+W*cos(a)
 ball(p+W*.455+n*.191,(.769,.21,.385),red,24,10,(e,g,n))
 # rear service roundel
 p=H+Y*1.805+Z*1.042+d*1.371
 n=(d*.86+Z*.51).normalized()
 rod(p-n*.078,p+n*.127,.408,blue,24,.035)
 sticker(p+n*.129,n,.76,.76,yellow,True)
# loaded water meniscus and foam clinging to lip
barrel([(5.322,.847),(5.516,.916),(5.654,.846),(5.725,.696),(5.799,.423),(5.814,.061)],water,36)
for j in range(3):
 a=j*tau/3
 pts=[H+(X*cos(t+a)+Z*sin(t+a))*(.835-.349*t)+F*(5.668+.157*sin(1.04*t)) for t in [k/9 for k in range(16)]]
 pipe(pts,.033,ivory,6)
for x,y,z,r in [(-.39,5.696,-.755,.163),(-.23,5.797,-.79,.201),(.075,5.656,-.797,.139),(.385,5.631,-.793,.115),(.544,5.74,-.65,.086),(-.507,5.745,-.703,.096)]:
 ball(H+X*x+F*y+Z*z,r,water,10,6)
pipe([H+F*y+Z*z-X*.218 for y,z in [(5.612,-.734),(5.873,-.824),(5.969,-.967),(5.993,-1.139),(5.993,-1.328)]],.105,water,10)
ball(H+F*5.996-Z*1.381-X*.218,(.146,.152,.18),water)
gun=finish('03 • Riptide nozzle [X]',H,head)
print('TOTAL',sum(len(o.data.loop_triangles) for o in [base,head,gun]),flush=True)
head["Yaw axis"]="Local Z, continuous"
gun["Elevation"]="Forward -Y. Local X from -18 degrees (up) to +26 degrees (down)"
gun["Outlet from axle (m)"]=[0.,-5.854,0.]
for area in bpy.context.screen.areas:
 if area.type=='VIEW_3D':
  v=area.spaces.active;v.overlay.show_overlays=False;v.shading.type='SOLID';v.shading.color_type='TEXTURE';v.shading.light='STUDIO';v.shading.show_cavity=True;v.shading.cavity_type='WORLD'
  rv=v.region_3d;rv.view_distance=24;rv.view_location=Z*7.36;rv.view_rotation=V((-13,19,-4)).to_track_quat('-Z','Y')
if 'save' in sys.argv:
 bpy.ops.object.select_all(action='SELECT')
 bpy.context.view_layer.objects.active=base
 bpy.ops.wm.save_as_mainfile(filepath=D+'/water-cannon.blend',compress=True)
 bpy.ops.export_scene.gltf(filepath=D+'/water-cannon.glb',use_selection=True,export_yup=True,export_extras=True)
