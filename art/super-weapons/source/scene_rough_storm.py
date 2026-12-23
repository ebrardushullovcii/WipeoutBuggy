# Rough look at Storm grid: a thundercloud cat after the red dot
RO=ROOT_+'/work/rough.blend';stretch(3,450,back=11.0,side=3.2,up=7.0,look=(14,1.0,4.2));q=random.Random(4);HERO=[];HOLES=[]
def tower(f,keep_,M):
 for n,o in lib(AR+'/'+f).items():
  if o.type=='MESH' and n.startswith(keep_) and 'LOD' not in n and not o.hide_render:place(o.data,M@o.matrix_world)
TW=[(27,-13,'lightning-tower/lightning-tower.blend','LW_'),(30,14,'freezer/freezer.blend',('Core_','Cap_','Bill_')),(58,-15,'freezer/freezer.blend',('Core_','Cap_','Bill_')),(60,15,'lightning-tower/lightning-tower.blend','LW_')]
TP=[]
for m,s_,f,k in TW:p=road(m,s_)[0];tower(f,k,facing(p,CAM));TP.append(p+Z*4.2);HOLES.append((m,s_,3.5));HERO.append((p+Z*4,3))
DOT=road(12.5,2.4)[0];dot=lay(DOT,CAM-DOT);place(still(RO,'RedDot'),dot@Matrix.Translation(Z*.12)@Matrix.Scale(.72,4));HOLES.append((12.5,2.4,2.6))
c=road(22.5,-1.5)[0];M=facing(c+Z*1.4,DOT)@Matrix.Rotation(radians(6),4,'X')@Matrix.Scale(1.05,4);place(still(RO,'StormCat'),M);HERO.append((c+Z*5.5,5.0));HOLES.append((21,-1,3.0))
w=road(17,8.2)[0]+Z*1.6;place(still(RO,'WoolBall'),facing(w,CAM));HOLES.append((17,8.2,2.2));HERO.append((w,1.7))
def wool(a,b,j=0):
 L=(b-a).length;n=max(1,round(L/8));s_=(b-a)/n;R_=s_.to_track_quat('-Y','Z').to_matrix().to_4x4()
 for i in range(n):place(still(RO,'WoolBolt_%d'%((i+j)%3)),Matrix.Translation(a+s_*i)@R_@Matrix.Rotation(i*2.1+j,4,'Y')@Matrix.Diagonal((1.25,s_.length/8,1.25,1)))
CAR=CM@V((0,.6,2.5));E_=[(CAR,TP[0]),(CAR,TP[1]),(TP[0],TP[1]),(TP[0],TP[3]),(TP[1],TP[2]),(TP[2],TP[3]),(TP[0],TP[2]),(TP[1],TP[3]),(w,TP[1])]
for j,(a,b) in enumerate(E_):
 wool(a,b,j)
 for g in range(4 if (a-CAM).length<40 else 2):
  t=q.uniform(.3,.9);z=a.lerp(b,t);z=on(z.x+q.uniform(-1,1),z.y+q.uniform(-1,1),q.uniform(.1,.9))
  if (z-CAM).length>13 and (z-CM.translation).length>5:kid(facing(z,CAM,yaw=q.uniform(-50,50)),'Surfer_Blasted',1+q.randrange(12))
a=CM@V((.1,-.5,2.75));place(still(RO,'LaserPointer'),Matrix.Translation(a)@(DOT-a).to_track_quat('-Y','Z').to_matrix().to_4x4()@Matrix.Scale(1.3,4));place(still(RO,'Beam'),Matrix.Translation(a)@(DOT-a).to_track_quat('-Y','Z').to_matrix().to_4x4()@Matrix.Diagonal((.8,(DOT-a).length,.8,1)))
LL=AR+'/last-weapons/lightning-link.blend';LH=AR+'/more-weapons/laser-headlights.blend';place(still(LL,'Cat_Mesh','Cat_Zap',3),CM@Matrix.Translation((0,.75,2.1))@Matrix.Rotation(pi,4,'Z')@Matrix.Scale(1.15,4))
for n,x in(('Ant_L_Mesh',-.32),('Ant_R_Mesh',.42)):place(still(LH,n,n[:5]+'_Aim',5),CM@Matrix.Translation((x,-.15,2.1))@Matrix.Scale(.75,4))
crowd(170,HOLES,HERO,near=9,far=62);views('rough-storm',ex=-.32)
