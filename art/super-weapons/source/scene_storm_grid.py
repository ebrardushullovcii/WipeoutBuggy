# The storm cat jumps at the red dot, and her wool ties the towers together. Run by shot.py
GR=ROOT_+'/storm-grid.blend';stretch(3,450,back=11.0,side=3.2,up=7.0,look=(14,1.0,4.0));q=random.Random(4);HERO=[];HOLES=[]
def tower(f,keep_,M):
 for n,o in lib(AR+'/'+f).items():
  if o.type=='MESH' and n.startswith(keep_) and 'LOD' not in n and not o.hide_render:place(o.data,M@o.matrix_world)
FZ_=('Core_','Cap_','Bill_');TW=[(27,-13,'lightning-tower/lightning-tower.blend','LW_'),(30,14,'freezer/freezer.blend',FZ_),(58,-15,'freezer/freezer.blend',FZ_),(60,15,'lightning-tower/lightning-tower.blend','LW_')];TP=[]
for m,s_,f,k in TW:p=road(m,s_)[0];tower(f,k,facing(p,CAM));TP.append(p+Z*4.6);HOLES.append((m,s_,3.5));HERO.append((p+Z*4,3))
DOT=road(12.0,3.4)[0];FR_=int(os.getenv('FR','23'));place(still(GR,'RedDot_Mesh','Dot_Jitter',3),lay(DOT,CAM-DOT)@Matrix.Translation(Z*.12)@Matrix.Scale(1.15,4));HOLES.append((12.0,3.4,3.0))
c=road(24,-3.0)[0];d=DOT-c;d.z=0;M=Matrix.Translation(DOT)@Matrix.Rotation(math.atan2(d.y,d.x)+pi/2,4,'Z');me=still(GR,'StormCat_Mesh','Storm_Pounce',FR_);place(me,M);cc=sum((M@v.co for v in list(me.vertices)[::50]),V((0,0,0)))/len(list(me.vertices)[::50]);HERO.append((cc,4.4))
w=road(17,8.4)[0]+Z*1.45;place(still(GR,'WoolBall_Mesh','WoolBall_Roll',5),facing(w,CAM));HOLES.append((17,8.4,2.2));HERO.append((w,1.6))
def wool(a,b,j=0):
 L=(b-a).length;n=max(1,round(L/8));s_=(b-a)/n;R_=s_.to_track_quat('-Y','Z').to_matrix().to_4x4()
 for i in range(n):place(lib(GR)['Wool_'+'ABC'[(i+j)%3]].data,Matrix.Translation(a+s_*i)@R_@Matrix.Rotation(i*2.1+j,4,'Y')@Matrix.Diagonal((1.1,s_.length/8,1.1,1)))
SPOT_=CM@Matrix.Translation((0,.30,2.18));place(still(GR,'LaserCat_Mesh','LaserCat_Zap',1),SPOT_);CAR=SPOT_@V((0,.40,1.05))
E_=[(CAR,TP[0]),(TP[0],TP[1]),(TP[0],TP[3]),(TP[1],TP[2]),(TP[2],TP[3]),(TP[0],TP[2]),(TP[1],TP[3]),(w,TP[1])];XR=AR+'/last-weapons/surfer-last.blend'
for j,(a,b) in enumerate(E_):
 wool(a,b,j)
 for g in range(7 if j==0 else 5 if (a-CAM).length<40 else 2):
  t=q.uniform(.3,.9);z=a.lerp(b,t);z=on(z.x+q.uniform(-1,1),z.y+q.uniform(-1,1),q.uniform(.05,.5))
  if (z-CAM).length>12 and (z-CM.translation).length>4.5 and (z-DOT).length>3.2 and not hides(z+Z,HERO,-1.2):
   MM=facing(z,CAM,yaw=q.uniform(-40,40))
   if g%2:
    for n in('XRay_Surfer_Body','XRay_Surfer_Bones'):place(still(XR,n,'Surfer_Zapped',2+3*(g%3)),MM)
   else:kid(MM,'Surfer_Blasted',1+q.randrange(12))
a=SPOT_@V((0,-.52,.375));place(lib(GR)['Laser_Line'].data,Matrix.Translation(a)@(DOT-a).to_track_quat('-Y','Z').to_matrix().to_4x4()@Matrix.Diagonal((1,(DOT-a).length,1,1)))
crowd(175,HOLES,HERO,near=9,far=62);views('storm-grid',ex=-.32)
