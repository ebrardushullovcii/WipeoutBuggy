import bpy,os,sys,math,random
from mathutils import Vector as V,Matrix
from math import *
SRC=os.path.dirname(os.path.abspath(__file__))
D=os.path.dirname(SRC)
os.chdir(SRC)
sys.path.insert(0,SRC)
from tiers import *
bpy.ops.wm.open_mainfile(filepath=os.path.abspath('../../water-cannon/water-cannon.blend'))
s=bpy.context.scene
bpy.context.preferences.filepaths.save_version=0
base,head,gun=sorted(s.objects,key=lambda o:o.name)
M=base.data.materials[0]
# Riptide's mesh and atlas helpers, adapted from the approved source
X=V((1,0,0));Y=V((0,1,0));Z=V((0,0,1));F=-Y;O=V((0,0,0));H=Z*12.02;T=Z*8.41
aqua,orange,red,ivory,blue,rub,steel,gold,wood,rope,deep,water,yellow,badge,dial,danger=range(16)
random.seed(43)
def frame(d):
 w=V(d).normalized();u=(Y if abs(w.x)>.93 else X);v=w.cross(u).normalized();return v.cross(w),v,w
def polar(a):return X*cos(a)+Y*sin(a)
def start():
 global vs,fs,uvs,sm,mi;mi=[]
 vs=[];fs=[];uvs=[];sm=[]
def face(ids,m,uv=None,smooth=True):
 fs.append(ids);sm.append(smooth);mi.append(max(0,m-15));m=m if m<16 else 0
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
tilt=bpy.data.objects.new('RT_Tilt_X',None);s.collection.objects.link(tilt);tilt.parent=head;tilt.location=H-T
gun.parent=tilt;gun.location=O
tilt['aim']='-18 to +26 degrees local X. Positive looks down.'
bpy.context.view_layer.update()
# Additional finishes share the same geometry helpers with the atlas.
pink,bub,foam,surf,sky,hot,lit,sun,amber,peach,glint,sea=range(16,28)
mats=[M]
for title,hexcol,e,metal in [('Bubblegum','ff3383',.16,0),('Suds','ffacf8',.28,0),('Whitecap','edffff',.19,0),('Lagoon','04e4ec',.24,0),('Pacific','0070d7',.18,0),('Furnace','ff2b04',1.25,0),('Core','fff09a',4,0),('Solar','ff8b00',2.3,0),('Trident','ffb11a',.1,.4),('Glass','ff682b',.31,.21),('Glint','ffffff',.5,0),('Blueback','0860aa',0,.12)]:
 mat=bpy.data.materials.new('RT • '+title);mat.use_nodes=True
 nd=mat.node_tree.nodes['Principled BSDF']
 mat.diffuse_color=nd.inputs['Base Color'].default_value=nd.inputs['Emission Color'].default_value=tuple((c/255)**2.2 for c in bytes.fromhex(hexcol))+(1,)
 nd.inputs['Roughness'].default_value=.25;nd.inputs['Metallic'].default_value=metal;nd.inputs['Emission Strength'].default_value=e
 mats.append(mat)
def part(name,pivot=H,parent=tilt):
 used=sorted(set(mi));o=finish(name,pivot,parent)
 for i in used:
  if i:o.data.materials.append(mats[i])
 ids=[([0]+[v for v in used if v]).index(i) for i in mi];o.data.polygons.foreach_set('material_index',ids)
 o['module']=name.split('_')[0]
 start();return o
S=(-1,1)
def pt(x,y,z):return H+X*x+F*y+Z*z
def taper(pts,rs,c,n=10):
 rows=[]
 for i,p in enumerate(pts):
  w=(pts[min(len(pts)-1,i+1)]-pts[max(0,i-1)]).normalized()
  if not i:u,v,w=frame(w)
  else:v=w.cross(u).normalized();u=v.cross(w)
  rows.append([p+rs[i]*(u*cos(tau*j/n)+v*sin(tau*j/n)) for j in range(n)])
 join(rows,c,n)
def disc(p,d,r,h,m,n=20,b=.035):rod(p-d*h*.5,p+d*h*.5,r,m,n,min(h*.25,b))
def rim(p,R,n=32):
 ring(p,F,R*.9,R*.131,red,n,7,lambda i,j:ivory if (i+1)%(n//4)<n//12 else red)
def slit(p,w,h,outer=red):
 # trumpet, flattened in section
 rows=[]
 for dep,a,b in [(-.85,1.64,1.34),(-.67,2,1.22),(-.24,w-.31,h-.16),(-.19,w-.08,h),(-.02,w,h),(.075,w-.13,h-.13),(.075,w-.41,h-.38),(-.16,w-.53,h-.46)]:
  rows.append([p+F*dep+X*x+Z*z for x,z in rect(a,b,min(b*.41,.36))])
 join(rows,outer,12,True,False,False,lambda i,j:[blue,orange,ivory,outer,outer,outer,blue][j])
 box(p-F*.16,(w-.41,h-.36,.13),deep,.04,(X,Z,F),.17)
 box(p-F*.074,(w-.74,h-.68,.12),surf,.033,(X,Z,F),.12)
 for k in range(-3,4):
  x=w*k*.111
  box(p+X*x,(.092,h-.28,.18),gold,.025,(X,Z,F))
 for i in S:
  for j in S:
   bolt(p+X*i*(w*.5-.32)+F*.077+Z*j*(h*.5-.114),F,.066,ivory)
def stretch(p,L):
 lat(p,F,[(0,.83),(.21,1),(.38,.93),(.45,.74),(L-.4,.586),(L-.27,.77),(L,.77)],steel,24)
 for y,r,h,c in [(.22,1.042,.17,orange),(.66,.785,.19,deep),(L-.55,.688,.21,blue),(L-.14,.82,.26,red),(L,.717,.098,ivory)]:
  disc(p+F*y,F,r,h,c,24)
 for j in range(6):
  d=X*cos(tau*j/6)+Z*sin(tau*j/6)
  rod(p+F*.38+d*.82,p+F*(L-.22)+d*.646,.09,orange,8)
 disc(p+F*(L+.04),F,.614,.15,deep,24);disc(p+F*(L+.115),F,.429,.07,water)
 ring(p+F*(L+.16),F,.428,.05,surf,20,6)
# first fittings use the existing bell as the socket
slit(pt(0,6.59,0),6.35,1.49);part('F1_Fan')
stretch(pt(0,5.61,0),3.65);part('P1_Lance')
stretch(pt(0,5.61,0),2.83);slit(pt(0,9.23,0),6.35,1.49);part('FP_ExtendedFan')
for side in S:
 d=X*side
 p=d*3.075+F*1.89
 lat(p,Z,[(1.37,.56),(1.48,.77),(1.8,.87),(4.67,.87),(4.96,.8),(5.19,.57),(5.28,.39),(5.57,.38)],pink,20)
 disc(p+Z*1.64,Z,.91,.28,deep);disc(p+Z*1.87,Z,.882,.168,ivory)
 disc(p+Z*5.43,Z,.532,.47,aqua);disc(p+Z*5.97,Z,.251,.74,steel)
 box(p+Z*6.32,(1.21,.72,.34),ivory,.094,radius=.21)
 pipe([p+Z*6.31,p+F*.831+Z*6.31,p+F*1.011+Z*6.092],.127,ivory)
 for z in [1.63,4.739]:
  rod(p+Z*z,p-d*1.044+Z*z,.407,deep,12)
  disc(p+Z*z,Z,.899,.209,blue if z<2 else ivory)
 box(p+Z*1.227,(1.467,1.291,.427),blue,.081,radius=.256)
 beam(p+Z*1.078,p-d*.819+Z*.379,(.507,.626),gold,.059)
 q=p+Z*3.47;v=(F+d*.28).normalized()
 disc(q+v*.814,v,.701,.191,ivory);disc(q+v*.918,v,.596,.06,aqua)
 for x,z,r in [(-.14,-.13,.29),(.24,.22,.149),(-.19,.32,.084)]:
  pp=q+Z*z+Z.cross(v)*x+v*.952
  ball(pp,(r,r,.084),bub,10,5,frame(v));ball(pp+v*.078+Z*r*.35,.23*r,glint,7,4)
 pipe([p+Z*2.45,p+Z*2.45+Y*1.39,p+Z*2.76+Y*1.89-d*.41],.188,aqua)
 for x,y,z,r in [(.2,.05,4.98,.31),(.52,.36,5.27,.25),(.42,.28,5.89,.154),(.28,.7,6.56,.34),(-.34,.51,6.98,.205),(.62,.08,7.31,.16)]:
  a=p+d*x+Z*z+F*y
  ball(a,r,bub,10,6);ball(a+V((-.41,.0,.44))*r+F*.706*r,.249*r,glint,7,4)
part('F2_Suds',O,base)
for side in S:
 d=X*side;p=H+d*4.13
 lat(p,Z,[(-2.33,.36),(-2.18,.61),(-1.88,.81),(1.08,.81),(1.46,.703),(1.72,.43),(1.82,.26)],red,20)
 for h,r,l,c in [(-2.17,.674,.22,blue),(-1.55,.854,.24,gold),(-1.26,.822,.16,ivory),(.97,.858,.354,blue),(1.27,.81,.136,ivory),(1.88,.376,.312,steel),(2.14,.223,.326,blue)]:
  disc(p+Z*h,Z,r,l,c,16)
 wheel(p+Z*2.36,Z,.54)
 disc(p-d*.76,d,.707,.69,deep)
 v=(F+d*.42).normalized()
 disc(p+v*.716,v,.84,.294,blue)
 disc(p+v*.895,v,.77,.164,amber)
 sticker(p+v*.984,v,1.39,1.39,dial,True)
 pipe([p-Z*1.61,p-Z*1.61+F*.78,p-Z*1.89+F*.99-d*.32,p-Z*2.19+F*.97-d*1.58],.162,orange)
part('P2_Overpressure',T,head)
# Sculpted torpedo shells, cream belly, sweeping brows
def hull(c):
 n=32
 profile=[(-4.29,.39,.32,.58),(-4.04,.84,.78,.59),(-3.54,1.32,1.34,.59),(-2.86,1.62,1.7,.53),(-1.6,1.82,1.97,.52),(-.35,1.89,2.15,.52),(.97,1.89,2.15,.55),(1.76,1.82,2.04,.61),(2.48,1.61,1.81,.67),(2.96,1.32,1.389,.72),(3.25,.83,.91,.67),(3.37,.406,.472,.63)]
 rows=[[pt(w*cos(tau*i/n),y,z+h*sin(tau*i/n)) for i in range(n)] for y,w,h,z in profile]
 join(rows,c,n,True,True,False,lambda i,j:ivory if 18<=i<=29 else (blue if i in [17,30] else c))
 for side in S:
  d=X*side

  q=pt(side*1.71,-1.49,.58)
  for j in range(3):
   a=q+Y*j*.453-d*j*.084
   taper([a+F*.16+Z*.84-d*.114,a+Z*.561,a+Y*.12,a+Y*.034-Z*.418-d*.09],[.063,.136,.14,.056],blue,7)
  v=(d*.91+Z*.408+Y*.188).normalized()
  q=pt(side*1.585,-1.968,1.54)
  disc(q,v,.554,.246,blue);sticker(q+v*.126,v,1.07,1.07,yellow,True)
 disc(pt(0,-4.14,.58),Y,.68,.34,blue);disc(pt(0,-4.36,.58),Y,.539,.19,gold)
 pins(pt(0,-4.46,.58),Y,.419,6,.075,blue)
def eyes(isFlood,final=False):
 for side in S:
  d=X*side
  v=(d*.499+F*.77+Z*.32).normalized();u=Z.cross(v).normalized();w=v.cross(u)
  a=pt(side*1.377,2.13,1.886)
  if final:a+=Z*(.398 if isFlood else .194)
  ax=(u,w,v)
  for h,r,c in [(0,(1.065,1.05,.604),blue),(.213,(.948,.941,.599),ivory)]:
   ball(a+v*h,r,c,20,10,ax)
  q=a+v*.764-u*side*.133-w*.084
  ball(q,(.56,.61,.166),deep if not final else amber if isFlood else hot,16,9,ax)
  ball(q+v*.065,(.455,.51,.158),rub,16,9,ax)
  if final:
   ring(q+v*.216,v,.299,.056,surf if isFlood else sun,16,5)
   if isFlood:ball(q+v*.217,(.088,.26,.064),surf,8,5,ax)
   else:
    for f in [u,w]:rod(q+v*.243-f*.4,q+v*.243+f*.4,.042,lit,6)
  else:
   ball(q+v*.178+u*.146+w*.178,.134,glint,10,6)
   ball(q+v*.208-u*.12-w*.109,.059,glint,8,5)
  slope=.52 if final else .39
  e=u*side*cos(slope)+w*sin(slope);g=-u*side*sin(slope)+w*cos(slope)
  a+=w*(.533 if not final else .433)+v*.547
  curvepts=curve(a-e*1.14-v*.22,a-e*.45+v*.33,a+e*.68+v*.229,a+e*1.4-v*.53+g*.096,9)
  taper(curvepts,[.126,.29,.37,.39,.39,.393,.35,.29,.199,.052],amber if final else red if isFlood else blue,10)
  taper([p-g*.205 for p in curvepts],[.104,.166,.215,.222,.241,.264,.235,.149,.105,.037],blue if isFlood else deep,8)
def crownfin(y,z,h,c):
 poly=[(0,0),(.27,h*.35),(.65,h*.66),(1.21,h*.884),(1.93,h*1.02),(2.09,h*.98),(1.84,h*.64),(1.82,h*.34),(2.21,-.23)]
 slab(pt(0,y,z),Y,Z,X,poly[::-1],.536,c,.085,True)
# Flood twin blowholes
hull(sea)
crownfin(.15,2.458,1.42,red)
for side in S:
 d=X*side
 # twin hydraulic branches, inboard to the fork
 p=H+d*1.634+Z*.183
 pipe([pt(side*.59,1.55,.19),pt(side*1.09,2.23,.19),p+F*3.06,p+F*4.71],.946,deep,16)
 for y,r,h,c in [(3.14,1.059,.48,orange),(3.428,1.073,.168,ivory),(4.029,.994,1.059,aqua),(4.49,1.103,.252,gold)]:
  disc(p+F*y,F,r,h,c)
 for j in range(10):
  v=X*cos(tau*j/10)+Z*sin(tau*j/10)
  rod(p+v*.993+F*3.41,p+v*.993+F*4.52,.084,ivory if j%2 else blue,7)
 # swept tail flukes on rear bottle
 a=pt(0,-3.7,1.27)
 if side==1:taper([a,a+Y*.51+Z*.49,a+Y*.831+Z*.97,a+Y*.862+Z*1.29],[.598,.56,.452,.391],sea,12)
 poly=[(-.14,.88),(.54,.72),(1.54,.91),(2.43,1.45),(3.047,2.298),(3.026,2.421),(2.039,2.291),(1.019,2.058),(.259,1.644),(-.06,1.341)]
 slab(a+Y*.86,d,Z,F*side,poly,.593,sea,.117,True)
 # fork-to-fork bridge
 if side==1:box(pt(0,3.63,.144),(2.08,.686,.539),blue,.089)
part('F3_Whale')
def mouths(up=False):
 for side in S:
  d=X*side;p=H+d*1.634+Z*.183
  R=1.465 if up else 1.224;L=6.37 if up else 5.41
  lat(p,F,[(4.54,1.04),(4.81,1.156),(L-.35,R),(L-.117,R),(L+.061,R*.911),(L+.088,R*.76),(L-.292,R*.68)],amber if up else red,28,False)
  disc(p+F*(L-.36),F,R*.882,.192,blue,28)
  rim(p+F*(L-.122),R)
  ring(p+F*(L+.126),F,R*.787,.113,blue,24,6)
  ring(p+F*(L+.151),F,R*.709,.052,amber if up else steel,24,6)
  ball(p+F*(L-.22),(R*.705,R*.705,.314),water,20,6,(X,Z,F))
  for i in range(3):
   path=[]
   for j in range(12):
    a=i*tau/3+j*.156;r=R*(.632-.038*j)
    path.append(p+F*(L-.099+.193*sin(j*.161+.178))+r*(X*cos(a)+Z*sin(a)))
   pipe(path,.047,surf if up else foam,5)
  if up:
   for j in range(10):
    d=X*cos(j*tau/10)+Z*sin(j*tau/10)
    rod(p+F*4.72+d*1.131,p+F*5.998+d*1.426,.131,amber if j%2 else deep,7)
   pins(p+F*(L+.233),F,R*.783,10,.074,amber)
eyes(True);mouths();part('F35_Bells')
for side in S:
 p=pt(side*1.634,5.18,.183)
 stretch(p,3.35)
part('PR_TwinLances')
# Water plumes with bright streaks
def plume(points,radii,c,flash,n=12):
 taper(points,radii,c,n)
 for a in [0,2.19,4.1]:
  track=[]
  for i,p in enumerate(points):
   t=(points[min(i+1,len(points)-1)]-points[max(i-1,0)]).normalized()
   if not i:u,v,t=frame(t)
   else:v=t.cross(u).normalized();u=v.cross(t)
   track.append(p+(u*cos(a+i*.098)+v*sin(a+i*.098))*radii[i]*.945)
  taper(track,[r*.132 for r in radii],flash,5)
for h,r,c in [(2.25,.98,blue),(2.57,.782,ivory),(2.732,.834,red)]:
 disc(pt(0,-2.37,h),Z,r,.29,c)
part('F4_Blowhole')
for side in S:
 d=X*side
 a=pt(0,-2.37,2.73)
 q=curve(a,a+Z*4.64+d*.35,a+Z*5.22+d*2.32,a+Z*3.13+d*2.68,13)
 plume(q,[.507,.435,.371,.341,.364,.43,.57,.618,.63,.573,.472,.344,.27,.045],water,surf)
 for j in range(5,13):
  ball(q[j]+Z*.426+F*.046,.267+.205*sin(j-5)**2,foam,9,5)
 for j in range(5):
  ball(a+d*(2.91+random.uniform(-.41,.38))+Z*random.uniform(1.83,3.14)+F*random.uniform(-.44,.43),(.156,.166,.299),surf if j%2 else foam,8,5)
for v in vs:v.x*=.796
part('F4_FX_Spout')
# Broad combers wrap around the shoulder, with whitewater at the rolling lip
def breaker(a,d,k,slim=1.,thin=1.):
 # slim and thin: how wide and how thick a comber is, for the same height
 spine=[(0,0),(.78,.24),(1.39,.69),(1.831,1.504),(2.02,2.405),(1.955,3.21),(1.676,3.864),(1.07,4.29),(.417,4.326),(-.188,4.055),(-.466,3.59),(-.427,3.151),(-.156,2.92),(.161,3.119)]
 spine=[(x*slim,z) for x,z in spine]
 widths=[.22,.49,.78,.821,.749,.696,.69,.738,.667,.61,.481,.379,.257,.058]
 rows=[]
 for i,(x,z) in enumerate(spine):
  t=V(spine[min(i+1,len(spine)-1)])-V(spine[max(0,i-1)]);t.normalize()
  u=d*t.y-Z*t.x;v=Z.cross(d)
  rows.append([a+(d*x+Z*z+(u*thin*cos(tau*j/14)+v*1.03*sin(tau*j/14))*widths[i])*k for j in range(14)])
 join(rows,water,14,True,True,False,lambda i,j:(sky if i in [0,13] else surf if i in [4,5,6,7,8,9] else water))
 for i in [1,6,9,12]:
  taper([r[i] for r in rows],[w*k*.097 for w in widths],foam if i in [6,9] else surf,6)
 for i in range(5,13):
  x,z=spine[i]
  for j in [0,1]:
   ball(a+(d*(x+(.395*slim if i<7 else -.31*slim))+Z*(z+(.53 if i<10 else .05))+F*(j-.5)*.59)*k,random.uniform(.269,.51)*k,foam,9,5)
 for x,z,r in [(2.31,4.41,.136),(1.67,5.23,.233),(.839,5.54,.133),(-.94,4.26,.211),(-.636,2.57,.172)]:
  ball(a+(d*x*slim+Z*z)*k,k*r,surf,8,4)
for side in S:
 d=X*side;a=pt(side*2.78,0,1.56)
 pipe([H+d*2.74,H+d*2.74+Z*1.73],.446,deep)
 disc(a,Z,.643,.426,orange);disc(a+Z*.28,Z,.534,.213,ivory)
part('F5_Pumps',T,head)
for side in S:
 a=pt(side*2.74,0,1.94)
 plume(curve(a,a+Z*.391,a+X*side*.66,a+X*side*1.363+Z*.159),[.382]*9,water,surf,8)
 breaker(pt(side*3.99,0,2.04),X*side,1.13)
part('FW_FX_Rollers',T,head)
for side in S:
 a=pt(side*2.74,0,1.94)
 plume(curve(a,a+Z*.463,a+X*side*.91,a+X*side*1.809+Z*.213),[.454]*9,water,surf,8)
 breaker(pt(side*4.25,0,2.107),X*side,1.75,.635,.78)      # two of these stand 18 m apart, so a side must stay under 9 m
for v in vs:v.x+=copysign(min(1,max(0,(v.z-15)/3))*1.124,v.x)
part('F6_FX_KingTide',T,head)
eyes(True,True);mouths(True)
# Poseidon's three-pronged crest
a=pt(0,-.49,3.43)
disc(a-Z*.63,Z,.972,.652,blue)
disc(a-Z*.36,Z,1.081,.343,amber)
disc(a-Z*.113,Z,.974,.27,red)
for i in range(9):
 d=polar(tau*i/9)
 ball(a-Z*.109+d*.917,.115,surf,8,4)
def fork(q,h,w):
 poly=[(-.23,-.15),(.23,-.15),(.219,h*.59),(.51,h*.515),(.56,h*.576),(.045,h),(-.045,h),(-.56,h*.576),(-.51,h*.515),(-.219,h*.59)]
 slab(q,X*w,Z,F,poly,.46,amber,.052)
 slab(q+F*.238,X*w,Z,F,[(0,h*.644),(.178,h*.654),(0,h*.925),(-.178,h*.654)],.053,ivory,.014)
fork(a,9.563,2.012)
for side in S:
 d=X*side
 path=curve(a+Z*1.65,a+Z*1.96+d*1.38,a+Z*1.57+d*2.294,a+Z*3.676+d*2.294,10)
 pipe(path,.339,amber,10)
 pipe([p+F*.31 for p in path],.061,ivory,6)
 fork(path[-1],4.296,1.82)
for v in [F,Y]:
 q=a+Z*2.106
 disc(q+v*.21,v,.913,.452,amber,24)
 disc(q+v*.445,v,.682,.18,blue,24)
 ball(q+v*.531,(.572,.572,.282),surf,14,6,frame(v))
for i in S:
 path=[a+Z*(.25+6*j/34)+(X*cos(j*.271)+Y*sin(j*.271))*i*(.595+sin(j/34*pi)*.79) for j in range(35)]
 taper(path,[.229*(1-j/36) for j in range(35)],surf,7)
for i in range(8):
 d=polar(i*pi/4)
 q=pt(0,.26,2.495)
 poly=[(-.611,0),(.611,0),(.21,.521),(.027,1.32),(-.03,1.32),(-.21,.521)]
 slab(q+d*1.416,Z.cross(d),Z,d,poly,.235,amber,.041)
 ball(q+d*1.416+Z*1.32,.166,red,8,4)
disc(pt(0,.26,2.635),Z,1.566,.337,amber,28)
part('F6_SeaKing')
# A choppy standing wave at the foot of the tower
n=96
rows=[]
for i in range(n):
 a=tau*i/n
 d=polar(a);u=Z.cross(d)
 crest=(.5+.5*sin(a*6-.82))**2
 lip=1.001+1.087*crest+.167*sin(a*12)
 rake=.582*crest
 rows.append([d*r+Z*z+u*dx for r,z,dx in [(3.41,.053,0),(3.77,.069,0),(3.884,.243,0),(3.815,lip*.46,0),(3.707,lip*.82,rake*.4),(3.739,lip,rake),(3.642,lip+.13,rake),(3.373,lip-.044,rake*.91),(3.239,lip*.64,rake*.17),(3.218,.339,0),(3.41,.053,0)]])
join([row[:-1] for row in reversed(rows)],water,10,True,False,True,lambda i,j: [sky,water,sky,water,surf,foam,foam,surf,water,sky,sky][i])
for j in range(6):
 for i in range(8):
  q=rows[(16*j+i+1)%n][5]
  ball(q+Z*.042,(.191,.185,.11+.12*sin(pi*i/7)),foam,8,4)
 for i in [0,1,2,3]:
  q=rows[16*j+5+i][5]
  ball(q+Z*(.41+.203*sin(i*3.89)),(.083,.09,.14),surf if i%2 else foam,7,4)
 path=[rows[(16*j+i)%n][3]+polar(tau*(16*j+i)/n)*.037+Z*.149*cos(.622*i) for i in range(16)]
 taper(path,[.019+.078*sin(pi*i/15) for i in range(16)],surf,6)
part('F6_FX_Surge',O,base)
# Pressure. A mako in a bad mood
hull(red)
for side in S:
 d=X*side
 # hammer fins, gold racing trim
 poly=[(-1.05,0),(-.34,-.019),(1.19,.44),(2.17,1.087),(2.27,1.343),(1.46,1.206),(.73,1.254),(-.43,1.62)]
 slab(pt(side*1.356,.599,1.197),Y,Z,X,poly,.526,orange,.092,True)
 for j in range(3):
  p=pt(side*(1.58-j*.16),-.82-j*.49,1.962)
  rod(p,p+Y*.611+Z*.302,.093,ivory,8)
# inlet to open jaws
q=pt(0,2.435,.306)
lat(q,F,[(0,1.433),(.32,1.658),(.65,1.728),(1.05,1.709),(1.26,1.551),(1.27,1.364),(.93,1.21)],red,32,False,lambda i,j:blue if j in [4,5] else ivory if 16<=i<32 else red)
disc(q+F*.89,F,1.489,.278,rub,28)
for j in range(18):
 a=tau*(j+.5)/18;d=X*cos(a)+Z*sin(a)
 p=q+d*1.509+F*1.264
 lat(p,F*.217-d,[(0,.157),(.106,.224),(.283,.144),(.61 if j%3==0 else .469,.019)],ivory,8)
part('P3_Jaws')
crownfin(.722,2.461,3.75,red)
for side in S:
 d=X*side
 slab(pt(.271*side,.722,2.461),Y,Z,X,[(.662,1.61),(1.776,1.22),(1.799,1.658),(.873,1.963)],.035,ivory)
part('PF_Dorsal')
eyes(False)
q=pt(0,0,.306)
lat(q,F,[(3.317,.804),(3.593,.93),(4.1,.748),(7.53,.491),(7.69,.64),(8.7,.52),(8.92,.386)],blue,24)
for y,r,h,c in [(3.941,.856,.34,gold),(4.392,.791,.433,deep),(4.721,.716,.17,steel),(7.11,.684,.421,orange),(7.876,.754,.312,red),(8.258,.648,.162,ivory),(8.84,.577,.31,blue),(9.04,.462,.141,amber),(9.15,.344,.114,rub),(9.217,.221,.05,surf)]:
 disc(q+F*y,F,r,h,c)
for i in range(7):
 disc(q+F*(4.864+i*.317),F,.683,.144,surf,16)
for side in S:
 d=X*side
 box(q+d*.759+F*5.799,(.462,3.57,.752),amber,.081)
 box(q+d*1.009+F*5.754,(.068,2.847,.431),blue,.028)
 box(q+d*1.05+F*5.791,(.031,2.63,.167),surf,.012)
 for k in S:
  p=q+d*.731+F*(5.751+k*1.26)
  box(p,(.644,.305,.932),red,.064)
  bolt(p+d*.341,d,.104,ivory)
 # long upper/lower bayonets
 poly=[(-.67,.611),(1.452,.526),(2.109,.764),(2.207,.942),(.321,.918),(-.061,1.164),(-.607,1.15)]
 slab(q+F*7.13,F,Z*side,-X*side,poly,.423,red,.048)
part('P35_Cutter')
slit(pt(0,9.93,.306),5.73,1.42);part('FR_Fan')
# Boiler with twin smokestacks and orange hot bands
for side in S:
 d=X*side
 a=pt(side*2.186,-4.396,2.714)
 path=[a-d*1.64-Z*1.749+F*1.682,a-d*1.39-Z*1.749+F*.471,a-d*.71-Z*1.749,a-d*.29-Z*1.591,a-d*.092-Z*1.353,a-Z*.982,a]
 pipe(path,.48,blue,12)
 lat(a,Z,[(-.53,.656),(-.323,.713),(.04,.728),(.219,.669),(2.61,.611),(2.83,.891),(3.239,.922),(3.296,.699),(2.701,.546)],deep,20,False,lambda i,j:[gold,red,red,blue,steel,red,gold,rub][j])
 for j in range(5):disc(a+Z*(.411+j*.43),Z,.713-j*.011,.162,hot if j%2==0 else orange,16)
 disc(a+Z*2.796,Z,.58,.203,sun,16)
 ring(a+Z*3.193,Z,.825,.092,ivory,20,6)
 # heat exchanger
 pipe([a+Z*1.68,a+Z*1.68+d*.753,a+Z*1.311+d*.976,a+d*.976-Z*.42,a+d*.724-Z*.81,a-Z*.81],.126,orange)
for i in range(3):
 disc(pt(0,-3.454-i*.273,.58),Y,1.417-i*.206,.131,hot)
part('PH_Boilers')
for side in S:
 a=pt(side*2.186,-4.396,5.688)
 for j in range(10):
  t=j/9;v=a+Z*(t*3.39)+Y*t*1.913+X*side*(t*.631+.36*sin(t*7))
  r=.43+t*.799
  ball(v,r,foam,11,6)
  if j%2:ball(v+X*(r*.815*side)+Z*.385,r*.581,foam,9,5)
part('P4_FX_Steam')
# Oversized telescopic sight with calibrated lens
def scope():
 for y in [-1.311,.625]:
  box(pt(0,y,2.98),(1.263,.656,1.86),blue,.138)
  box(pt(0,y,2.837),(1.398,.811,.289),amber,.063)
 a=pt(0,0,4.543)
 lat(a,F,[(-3.894,.712),(-3.57,1.106),(-2.8,1.106),(-2.312,.727),(1.436,.73),(2.55,1.527),(3.891,1.527),(4.105,1.354),(4.161,1.109),(3.851,1.03)],blue,28,False)
 disc(a+Y*3.744,Y,.823,.34,red)
 for y,r,h,c in [(-3.34,1.16,.351,amber),(-2.824,1.128,.191,ivory),(-1.307,.83,.62,red),(.62,.871,.625,red),(2.762,1.579,.336,orange),(3.131,1.546,.24,ivory),(3.624,1.604,.344,red)]:
  disc(a+F*y,F,r,h,c,24)
 disc(a+Z*.878,Z,.45,.523,steel)
 disc(a+Z*1.213,Z,.557,.311,red)
 q=a+F*4.061
 ball(q-F*.19,(1.146,1.146,.329),peach,24,8,(X,Z,F))
 ring(q+F*.21,F,1.256,.116,amber,28,7)
 ring(q+F*.244,F,.705,.067,lit,24,6)
 for d in [X,-X,Z,-Z]:
  rod(q+F*.267+d*.262,q+F*.267+d*1.305,.084,blue,8)
 ball(q+F*.191,.124,lit,10,6)
 ball(q+F*.078+X*.453+Z*.64,(.213,.12,.057),ivory,9,5,(X,Z,F))
scope();part('P5_Bullseye')
# Boss Melter. Rotary magnetic nozzle and miniature solar furnace
eyes(False,True)
a=pt(0,0,.306)
lat(a,F,[(3.259,.776),(4.18,.831),(4.43,1.017),(4.93,1.188),(7.61,1.148),(7.82,1.387),(8.144,1.387),(8.73,1.063),(9.62,.857),(10.016,.861),(10.16,.656),(10.12,.5),(9.63,.442)],blue,28,False)
for y,r,h,c in [(4.12,.894,.36,steel),(4.491,1.16,.31,amber),(4.88,1.264,.341,blue),(6.08,1.222,2.171,hot),(7.563,1.264,.225,steel),(5.435,1.352,.32,blue),(7.95,1.421,.411,red),(8.251,1.378,.161,ivory),(8.581,1.232,.25,amber),(9.12,1.021,.255,hot),(9.64,1.053,.467,red),(9.93,.987,.183,amber),(9.862,.683,.428,sun)]:
 disc(a+F*y,F,r,h,c,24)
ring(a+F*10.147,F,.718,.069,sun,28,7)
ball(a+F*10.022,(.494,.494,.217),lit,16,7,(X,Z,F))
for i in range(7):
 disc(a+F*(5.164+i*.349),F,1.273,.138,deep,24)
pins(a+F*8.161,F,1.376,12,.081,amber)
# high-voltage connections from sun to jaws
for i in S:
 d=X*i
 q=pt(i*3.07,.027,4.36)
 path=curve(q,q+d*1.84+F*1.539-Z*2.731,q+F*3.156-Z*4.141,pt(i*.79,4.296,.335),12)
 pipe(path,.139,blue,9)
 for j in (1,3,8,10):disc(path[j],(path[j+1]-path[j-1]).normalized(),.186,.16,amber,9)
sunc=pt(0,-.042,7.243)
disc(pt(0,0,2.843),Z,1.024,.809,deep,22)
disc(pt(0,0,3.262),Z,1.217,.377,amber,22)
for side in S:
 d=X*side
 path=[sunc+Z*(-4.12*cos(t))+d*4.12*sin(t) for t in [j*1.667/16 for j in range(17)]]
 pipe(path,.381,red,10)
 pipe([p+F*.328 for p in path],.152,amber,7)
 for j in range(2,16,3):disc(path[j],(path[j+1]-path[j-1]).normalized(),.465,.244,blue,12)
 for r,l,h,c in [(.702,.764,4.12,blue),(.596,.46,4.62,amber),(.488,.173,4.911,red),(.352,.112,5.036,sun),(.453,.407,3.61,amber)]:
  disc(sunc+d*h,d,r,l,c,16)
 # fins on supports
 for i in range(3):
  q=path[8+i*2]
  poly=[(-.132,-.17),(.486,-.27),(1.697,.316),(2.47,.995),(2.449,1.196),(.698,.699),(-.16,.38)]
  slab(q,d,Z,F*side,poly,.491,orange if i%2 else red,.071)
part('P6_SolarLance')
# Spinning collar
for i in range(6):
 v=X*cos(i*pi/3)+Z*sin(i*pi/3);u=F.cross(v)
 p=a+v*1.642+F*6.65
 box(p,(.621,.319,2.971),blue,.087,(u,-v,F))
 box(p+v*.23,(.442,.157,2.781),amber,.047,(u,-v,F))
 for j in range(4):box(p+v*.312+F*(j*.587-.89),(.298,.087,.424),lit,.022,(u,-v,F))
 for j in S:box(p+F*j*1.215,(.823,.653,.411),red,.081,(u,-v,F))
for y in [5.435,7.865]:ring(a+F*y,F,1.688,.136,amber,24,6)
part('P6_Rotor',a+F*6.65)
# Solar lens suspended between gimbal pins
ring(sunc,X,3.27,.174,amber,36,8)
ring(sunc,X,3.025,.117,hot,36,7)
ring(sunc,F,3.263,.213,blue,40,8)
ring(sunc,F,3.308,.096,amber,40,6)
for i in range(12):
 d=X*cos(tau*i/12)+Z*sin(tau*i/12);u=d.cross(F)
 p=sunc+d*3.22
 box(p,(.723,.602,.513),red,.089,(u,d,F))
 bolt(p+F*.261,F,.148,amber)
part('P6_Gimbal',sunc)
ball(sunc,1.876,sun,28,14)
for i in range(4):
 path=[sunc+1.894*(Z*sin(t)+cos(t)*(X*cos(i*1.57+t*2)+Y*sin(i*1.57+t*2))) for t in [j*pi/24-pi/2 for j in range(25)]]
 pipe(path,.136,lit,7)
for i in range(14):
 d=X*cos(tau*i/14)+Z*sin(tau*i/14);u=F.cross(d)
 a=sunc+d*1.686
 path=curve(a,a+u*.522+d*.433,a+u*.357+d*.556,a+d*(1.191 if i%2 else .887)+u*.209,7)
 taper(path,[.381,.369,.323,.287,.233,.151,.086,.014],hot,8)
 taper([p+F*.186 for p in path],[.262,.249,.219,.161,.115,.089,.035,.011],sun,7)
part('P6_Core',sunc)
for side in S:
 a=pt(side*2.186,-4.396,5.688)
 for j in range(5):
  d=X*side
  p=a+F*.22*(j-2)
  path=curve(p,p+Z*1.88,p+Z*1.672+d*1.3+Y*1.17,p+Z*(3.633+.68*sin(j*4))+d*(1.966+j*.414)+Y*2.77,11)
  taper(path,[.626,.607,.553,.557,.521,.617,.536,.452,.367,.214,.154,.02],[hot,sun,lit,sun,hot][j],9)
part('P6_FX_Afterburn')
slit(pt(0,10.87,.306),6.35,1.42,amber);part('FR6_Fan')
# Thermometer columns on the boiler dock
for side in S:
 p=X*side*3.362

 beam(p+Z*1.412,p+Z*6.289,(.591,.687),blue,.113)
 for z in [1.587,6.086]:
  rod(p+Z*z,p+Y*.998+Z*z-X*side*.719,.318,deep,12)
  disc(p+Z*z,Z,.525,.457,amber,12)
 for i in range(8):
  box(p+F*.322+Z*(2.129+i*.49),(.502,.211,.362),hot if i>4 else sun if i>1 else lit,.061)
 for z in [1.554,6.114]:
  bolt(p+Z*z+F*.518,F,.159,blue)
part('P6_Heat',O,base)
exec(open('count.py').read())
if 'save' in sys.argv:exec(open('package.py').read())
