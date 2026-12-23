# The title picture: Nana bursts out of a huge wave, surfers fall off it and the tank watches. Reads the art folders, writes only to OUT.
# LAYER=all|back|car PCT=30 SPP=16 OUT=/tmp blender -b -t 3 -P title.py
# back = everything except the car (its shadow stays), car = only the car and its spray on transparent. The page moves them separately.
import os,sys
HERE=os.path.dirname(os.path.abspath(__file__));ART_=os.path.abspath(HERE+'/../..')
__file__=ART_+'/water-tank/source/shoot.py'
exec(open(ART_+'/water-tank/source/build.py').read())
exec(open(SRC+'/stage.py').read())
from mathutils import Euler
LAYER=os.getenv('LAYER','all')
I4=Matrix.Identity(4)
def T(p=(0,0,0),r=(0,0,0),s=1):return Matrix.Translation(V(p))@Euler([radians(a) for a in r]).to_matrix().to_4x4()@Matrix.Scale(s,4)
w_=open(ART_+'/weapons-and-items/source/stage.py').read()
exec(w_[w_.index('def world_turn'):w_.index('def actor')]);exec(w_[w_.index('def rider'):w_.index('# ---- render-only')])
show(1);gog.rotation_euler.z=radians(-13);baylights()
for e in [o for o in OBJ if '_Eye_' in o.name]:e.rotation_euler.x=radians(12)
CAMX,CAMY=-9,-62
CAMS+=[(CAMX,CAMY,-3,0,17),(CAMX,CAMY,-46,0,10)]
plant(1700,(-10,-45,70))
fetch_surfers((1,5,9,13,17),(1,8,15,22))
q=random.Random(8);U=q.uniform
# ---- the wave. Runs along X, breaks towards the camera (-Y)
start()
hd=V((0,-1,0));sd_=V((1,0,0));Y0=-44.6
def H(x):
 # crest height: low on the left under the menu, a dip behind the car so the tank can look over it, a big curl on the right
 a=.8+2.0*sstep(-40,-17,x);b=.75*exp(-((x+14.5)/3.6)**2);c=4.6*sstep(-3.5,4.5,x);d=.35*sin(x*.9)+.2*sin(x*2.1+1)
 return float(a+b+c+d)
def lead(x):return float(1.6*sin(x*.16+.6)+.35*sin(x*.8)-.02*(x+8)**2*.35)
PW=catmull([(-6.0,.0),(-4.4,.25),(-2.9,.95),(-1.6,2.0),(-.45,2.85),(.65,3.1),(1.55,2.75),(1.95,2.15),(1.65,1.95),(1.15,2.2),(.55,1.95),(.22,1.35),(.3,.72),(.85,.28),(1.9,.08),(3.4,.0)],3)
XS=np.linspace(-46,20,133);n=len(PW);b=len(vs)
def wp(x,p,k=1):h=H(x)/3.1;return V((x,Y0,0))+hd*(p.x*(.55+.45*h)*k+lead(x))+Z*(p.y*h+.02)
for x in XS:
 for p in PW:vs.append(wp(x,p))
for i in range(len(XS)-1):
 u=(i%12)/12
 for j in range(n-1):A_=b+i*n+j;B=A_+n;face([A_,A_+1,B+1,B],wsurf,[(j/n,u),((j+1)/n,u),((j+1)/n,u+1/12),(j/n,u+1/12)])
lip=max(range(n),key=lambda j:PW[j].x if PW[j].y>1.9 else -9)
row=lambda j,dz=0:[vs[b+i*n+j]+Z*dz for i in range(len(XS))]
sweep(row(lip),[.10+.055*H(x)*(1+.45*sin(i*2.1)+.25*sin(i*.9)) for i,x in enumerate(XS)],foam,8)
sweep(row(lip-3,.02),[.03+.03*H(x)*(1+.5*sin(i*1.3)) for i,x in enumerate(XS)],foam,6)
sweep(row(n-3,.03),[.10+.05*H(x)*(1+.5*sin(i*1.7)) for i,x in enumerate(XS)],foam,7)
# foam veins running down the inside of the curl
for i in range(3,len(XS)-3,2):
 j0=lip+2;j1=q.randrange(n-14,n-6);path=[];x=XS[i]
 for k in range(j0,j1):
  xx=x+.35*sin((k-j0)*.5+i);path.append(wp(xx,PW[k])+hd*.03)
 if len(path)>4:sweep(path,[(.02+.02*H(x))*(1-m/len(path))+.012 for m in range(len(path))],foam,5)
for i in range(520):
 x=q.uniform(-34,12);h=H(x);p=wp(x,PW[lip])+V((U(-.4,.4),-U(-.2,1.6),U(-1.6,.9)*h*.28));ball(p,U(.03,.05+.024*h),foam,12,7)
finish('Title wave')
# ---- the car
BX,BY,BZ=-6.75,-53.3,1.0
PIT,ROL,YAW=float(os.getenv('PIT','5')),-8,-27
car=buggy(BX,BY,YAW,BZ,PIT,ROL)
CM=T((BX,BY,BZ),(PIT,ROL,YAW))
start()
fw=V((sin(radians(YAW)),-cos(radians(YAW)),0));sw=V((-fw.y,fw.x,0))
def fan(o_,d_,L,h,r,m,k=9):sweep([o_+d_*L*j/k+Z*(h*(j/k)*(2.4-2.4*j/k)) for j in range(k+1)],[r*(1-j/k)**.65+.012 for j in range(k+1)],m,7)
for s in(-1,1):
 for wy,cnt in((1.25,15),(-1.2,9)):
  o_=CM@V((s*1.05,wy,.18))
  for k in range(cnt):
   d_=(sw*s*U(.5,1.25)-fw*U(-.35,1.0)).normalized();fan(o_+V((U(-.25,.25),U(-.25,.25),-.1)),d_,U(1.0,2.7),U(.5,1.75),U(.06,.17),(wjet,foam,wjet)[k%3])
  for k in range(46):ball(o_+V((U(-1,1)*1.5+s*.7,U(-1,1)*1.2,U(-.5,1.5))),U(.02,.075),foam,14,8)
finish('Title spray')
start();splat(V((BX,BY+.2,.02)),4.6,q,wsurf,30,.035);splat(V((BX-3,BY-1.6,.02)),2.2,q,wsurf,24,.03);splat(V((BX+4.2,BY-1.2,.02)),2.4,q,wsurf,24,.03);finish('Title puddle')
# ---- surfers. On the wave: position along it, pose, turn, lean
def on(x,pose,yaw,roll,k=None,s=1.12):
 p=wp(x,PW[k if k is not None else lip-4]);rider(T((p.x,p.y-.05,p.z+.05),(18,roll,yaw),s),pose,-yaw*.55)
on(-16.9,0,64,-8,None,1.2);on(-14.6,1,48,6,lip-3,1.3);on(-12.3,2,-58,10,None,1.2);on(1.6,3,-52,-10,lip-3,1.25)
# falling off: place, turn, pose
for p,r,ps,s in[((-1.7,-50.4,5.2),(118,-28,205),4,1.2),((-3.2,-55.2,3.9),(38,-64,70),4,1.0),((-10.05,-55.2,1.75),(float(os.getenv('RX','-20')),float(os.getenv('RY','-55')),float(os.getenv('RZ','-10'))),4,.92)]:
 inst(RIDERS[ps],T(p,r,s))
for p,r,s in[((-.5,-51.3,6.4),(-35,40,110),1.25),((-9.75,-54.2,2.95),(60,-30,75),.95)]:inst(DECK,T(p,r,s))
for me in BOSS[1]:inst(me,T((2.9,-50.0,3.4),(62,34,28),1.0))
# a crowd at the tank, small and far
for i in range(150):
 x,y=U(-30,24),-U(17,36)
 if hypot(x,y)<17:continue
 for me in ran.choice(BOSS if U(0,1)<.1 else KIDS):inst(me,T((x,y,H1(x,y)),(0,0,degrees(atan2(-x,y))+U(-14,14)),U(.95,1.08)))
# ---- light, camera, layers
area((CAMX-4,CAMY+2,5.0),(BX,BY,2.4),420,2.6,(1,.93,.8));area((BX-1.6,BY-2.4,3.1),(BX-.4,BY,2.4),26,.7,(1,.9,.78))
S.render.resolution_x=2560;S.render.resolution_y=1440
S.cycles.max_bounces=5
camera((CAMX,CAMY,float(os.getenv('CZ','2.5'))),(-14.6,0,float(os.getenv('AZ','11.6'))),25.5,float(os.getenv('FSTOP','2.8')),11)
isc=lambda o:o==car or o.name.startswith('Title spray')
if LAYER=='back':
 for o in S.objects:
  if o.name.startswith('Title spray'):o.visible_camera=False
 for o in CAR.all_objects:o.visible_camera=False
 car.visible_camera=False
if LAYER=='car':
 S.render.film_transparent=True;S.compositing_node_group=None;S.render.image_settings.color_mode='RGBA'
 for o in S.objects:
  if not isc(o) and o.type in('MESH','EMPTY') :o.visible_camera=False
S.render.threads_mode='FIXED';S.render.threads=3
S.render.filepath=os.getenv('OUT','/tmp')+'/title-'+LAYER+'.png';bpy.ops.render.render(write_still=True)
