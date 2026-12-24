# view.py: how much of the driver's view each weapon covers at its worst, in percent of the picture and of the road ahead (6 m wide, 6 to 40 m in front).
# The camera stands 8.4 m behind the car, 4.7 m up, 90 degrees wide. Sizes and times are the ones from the game's code, and the crowd is made up. -> prints a table
import os;exec(open(os.path.dirname(os.path.abspath(__file__))+'/kit.py').read())
import numpy as np;from PIL import Image,ImageDraw
WX,WY=960,540;EYE=V((0,8.4,4.7));LOOK=(V((0,-6,.7))-EYE).normalized();R_=V((-1,0,0));U_=R_.cross(LOOK).normalized();ran=random.Random(3)
if U_.z<0:U_=-U_
def pixels(P):
 q=np.asarray(P)-np.array(EYE);d=q@np.array(LOOK);x=q@np.array(R_);y=q@np.array(U_);f=WX/2;return np.stack([WX/2+f*x/np.maximum(d,.05),WY/2-f*y/np.maximum(d,.05)],-1),d
def paint(im,P,F):
 s,d=pixels(P);D_=ImageDraw.Draw(im)
 for t in F:
  if min(d[i] for i in t)>.1:D_.polygon([tuple(s[i]) for i in t],fill=255)
ROAD=Image.new('L',(WX,WY));paint(ROAD,[(-3,-6,0),(3,-6,0),(3,-40,0),(-3,-40,0)],[(0,1,2,3)]);ROAD=np.asarray(ROAD)>0
def load(file):
 bpy.ops.wm.open_mainfile(filepath=ROOT+'/%s.blend'%file,load_ui=False);return {o.name:o for o in bpy.data.objects}
def shape(r,clip=None,f=1):
 o=[x for x in r.children_recursive if x.type=='MESH' and '_LOD' not in x.name]
 for a in (r,*r.children_recursive):
  if a.animation_data:
   for t in a.animation_data.nla_tracks:t.mute=t.name!=clip
 s=bpy.context.scene;s.frame_set(f);bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get();inv=r.matrix_world.inverted();P=[];F=[]
 for x in o:
  e=x.evaluated_get(dg);m=e.to_mesh();m.calc_loop_triangles();k=len(P);M=inv@x.matrix_world;P+=[(M@v.co)[:] for v in m.vertices];F+=[tuple(k+i for i in t.vertices) for t in m.loop_triangles];e.to_mesh_clear()
 return np.array(P),F
def at(S_,M):P,F=S_;m=np.array(M);return P@m[:3,:3].T+m[:3,3],F
def toward(d,p,s=(1,1,1)):y=-V(d).normalized();x=y.cross(Z).normalized();z=x.cross(y);return Matrix.Translation(V(p))@Matrix((x,y,z)).transposed().to_4x4()@Matrix.Diagonal((*s,1))
def cover(L):
 im=Image.new('L',(WX,WY))
 for P,F in L:paint(im,P,F)
 a=np.asarray(im)>0;return 100*a.mean(),100*(a&ROAD).sum()/ROAD.sum()
def row(n,make,times=12):r=[cover(make()) for _ in range(times)];print('RESULT %-34s picture %4.1f, at worst %4.1f   road %4.1f, at worst %4.1f'%(n,np.mean([a for a,_ in r]),max(a for a,_ in r),np.mean([b for _,b in r]),max(b for _,b in r)))
def spots(n,arc,reach,near=5):return [V((r*sin(a),-r*cos(a),1)) for r,a in ((ran.uniform(near**2,reach**2)**.5,radians(ran.uniform(-arc/2,arc/2))) for _ in range(n))]
LOOK_=(.45,.58,.72,.86,1);grown=lambda l,s:s+(1-s)*LOOK_[l]
W=load('popcorn-cannon');cart=shape(W['Popcorn_Cart']);cob=shape(W['Popcorn_Cob'],'Cob_Fire',4);ker=shape(W['Kernel'],'Kernel_Fly',1);pop=[shape(W['Pop_Burst'],'Pop_Burst',f) for f in(3,7,11)];tub=shape(W['Movie_Tub'],'Tub_Wait',5);tb=[shape(W['Movie_Tub'],'Tub_Burst',f) for f in(5,8,11)]
N=(3,4,5,6,8);RAD=(1,1,1.2,1.4,1.5);INT=(.55,.5,.45,.45,.4);REACH=(20,22,24,26,28);ARC=(30,34,38,42,48);TOP_=V((0,1.88,1.505))
def popcorn(l,near=5):
 k=LOOK_[l];L=[at(cart,Matrix.Translation(TOP_)@T(s=k)),at(cob,Matrix.Translation(TOP_+Z*.36*k)@T(s=k))];n=min(14,round(N[l]*.625/INT[l]))
 for q in spots(n,ARC[l],REACH[l],near):L.append(at(ran.choice(pop),Matrix.Translation(q)@T(s=RAD[l]*.62)))
 for q in spots(N[l],ARC[l],REACH[l],near):p=(TOP_+Z*.5).lerp(q,ran.uniform(.1,1));L.append(at(ker,toward(q-TOP_,p,(1.35*grown(l,.65),)*3)))
 return L
for n,p in(('roof',(0,.35,2.18)),('hood',(0,-1.02,1.045)),('left rear fender',(1.06,1.31,1.34)),('left running board',(1.62,0,.42)),('rear wing',(0,1.88,1.505)),('rear bumper',(0,2.5,.5))):row('popcorn cart alone, '+n,lambda:[at(cart,Matrix.Translation(p)),at(cob,Matrix.Translation(V(p)+Z*.36))],1)
for l in range(5):row('popcorn cannon, level %d'%(l+1),lambda:popcorn(l))
row('Movie Night, the tub 12 m ahead',lambda:popcorn(4)+[at(tub,Matrix.Translation(V((0,-12,0)))@T(r=(0,0,180),s=.85))])
row('Movie Night, it pops',lambda:popcorn(4)+[at(ran.choice(tb),Matrix.Translation(V((0,-12,0)))@T(r=(0,0,180),s=.85))])
W=load('squirt-gun');st=shape(W['Squirt_Stand']);gu=shape(W['Squirt_Gun'],'Gun_Fire',4);je=shape(W['Water_Jet'],'Jet_Run',3);sp=shape(W['Jet_Splash'],'Splash_Loop',5);FO=V((1,1.35,1.3));RE=(18,20,23,26,29)
def squirt(l,side=0):
 k=LOOK_[l];L=[at(st,Matrix.Translation(FO)@T(s=k)),at(gu,Matrix.Translation(FO+Z*.27*k)@T(r=(0,0,0),s=k))];nz=FO+Z*.45*k;w=.45+.85*k
 for j in range(2 if l==4 else 1):
  q=spots(1,60,9,5)[0];d=(q-nz).normalized();end=nz+d*RE[l];L.append(at(je,toward(d,nz,(w,RE[l]/10,w))))
  for i in range(5):L.append(at(sp,toward(-d,nz+d*ran.uniform((q-nz).length,RE[l]),(.8*grown(l,.6),)*3)))
 return L
for l in range(5):row('squirt gun, level %d'%(l+1),lambda:squirt(l))
def hose():
 a=radians(ran.uniform(-60,60));q=V((11*sin(a),-11*cos(a),.5));p=FO+Z*.45;return squirt(4)[:2]+[at(je,toward(q-p,p,(2.4,(q-p).length/10,2.4)))]
row('Fire Drill, while it swings',hose,24)
W=load('flip-flop-launcher');bo=shape(W['Shoe_Box']);ce=shape(W['Centipede'],'Pede_Throw',5);fl=shape(W['FlipFlop_1']);sl=[shape(W['Slap_Star'],'Slap_Hit',f) for f in(3,6)];so=[shape(W['Sole_Mates'],'Mates_Clap',f) for f in(8,14)];CN=(1,1,2,2,3)
def flop(l):
 k=LOOK_[l];p=V((-1.08,1.31,1.34));L=[at(bo,Matrix.Translation(p)@T(s=k)),at(ce,Matrix.Translation(p)@T(s=k))]
 for q in spots(CN[l]*2 if l>1 else 1,60,16,5):L.append(at(fl,Matrix.Translation(q)@T(r=(ran.uniform(0,360),0,ran.uniform(0,360)),s=1.4*grown(l,.6))))
 for q in spots(CN[l]*2,60,16,5):L.append(at(ran.choice(sl),Matrix.Translation(q+Z*.25)@T(r=(0,0,180),s=.75*grown(l,.6))))
 return L
for l in range(5):row('flip-flop launcher, level %d'%(l+1),lambda:flop(l))
row('Sole Mates, the pair 9 m ahead',lambda:flop(4)+[at(ran.choice(so),Matrix.Translation(V((0,-9,0)))@T(r=(0,0,180),s=.8))])
W=load('drive-in');dc=shape(W['Drive_Cart']);dw=shape(W['Drive_Crew'],'Crew_Throw',5);cf=shape(W['Corn_Flop_1']);sc=shape(W['Drive_Screen'],'Screen_Film',30)
def drivein(n=12):
 L=[at(dc,Matrix.Translation(TOP_)),at(dw,Matrix.Translation(TOP_+Z*.168))]
 for q in spots(n,300,26,5):L.append(at(ran.choice(pop),Matrix.Translation(q)@T(s=1.5)))
 for q in spots(14,300,26,5):L.append(at(cf,Matrix.Translation(q)@T(r=(0,0,ran.uniform(0,360)),s=1.35)))
 return L
row('Drive-in',drivein,24)
row('Drive-in, a film 27 m away, beside the road',lambda:drivein()+[at(sc,Matrix.Translation(V((8,-26,0)))@T(r=(0,0,180-17)))])
W=load('fire-brigade');en=shape(W['Brigade_Engine']);bg=shape(W['Brigade_Gun'],'Brigade_Fire',4);fm=shape(W['Brigade_Flame'],'Spark_Fire',4);fj=shape(W['Fire_Jet'],'Fire_Run',3);cl=[shape(W['Steam_Burst'],'Steam_Puff',f) for f in(3,6,10)]
def brigade():
 M=Matrix.Translation(FO+Z*.30);L=[at(en,Matrix.Translation(FO)),at(bg,M),at(fm,M@T((-.172,.09,.205)))];nz=FO+Z*.45;w=.8;R=34
 for j in range(2):
  q=spots(1,200,12,5)[0];d=(q-nz).normalized();sd=d.cross(Z).normalized()*.16
  for o,s in((je,1),(fj,-1)):p=nz+sd*s*.4;e=nz+d*R+sd*s;L.append(at(o,toward(e-p,p,(w,R/10,w))))
  for i in range(4):L.append(at(sp,toward(-d,nz+d*ran.uniform((q-nz).length,R),(.6,)*3)))
  if ran.random()<.7:L.append(at(ran.choice(cl),Matrix.Translation(q-Z*.6)@T(s=1.2 if abs(q.x)<4.5 else 2.2)))
 return L
row('Fire brigade',brigade,24)
