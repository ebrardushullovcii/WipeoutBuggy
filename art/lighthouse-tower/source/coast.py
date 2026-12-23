# Pictures on the real coast map: blender -b -P coast.py -- action|seat|seat-high-noon [percent] [samples] [folder]. The map and the helpers of more-weapons are only read.
import sys,os,time;H=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,H);import towers
A=sys.argv[sys.argv.index('--')+1:]
if ',' in A[0]:
 import subprocess,bpy
 for n in A[0].split(','):print('RESULT',n,subprocess.run([bpy.app.binary_path,'-b','--factory-startup','-noaudio','-t','6','--python-exit-code','1','-P',__file__,'--',n,*A[1:]],stdout=open(f'{H}/work/coast-{n}.log','w'),stderr=subprocess.STDOUT).returncode,flush=True)
 sys.exit()
MINE=os.path.dirname(H);MW=os.path.dirname(MINE)+'/more-weapons/source';__file__=MW+'/shot.py';exec(open(MW+'/kit.py',encoding='utf8').read())
ART=os.path.dirname(MINE);D=bpy.data;NAME=A[0];PCT=int(A[1]) if len(A)>1 else 40;SPP=int(A[2]) if len(A)>2 else 12;OUT=H+'/'+(A[3] if len(A)>3 else 'work');CUT=H+'/work/place.blend';SITE=(-59,-35)
if not os.path.exists(CUT):                      # a light working copy of this corner of the map
 bpy.ops.wm.open_mainfile(filepath=ART+'/map-coast/map-coast.blend',load_ui=False);q=V((*SITE,0));gone=[]
 for o in D.objects:
  if o.type!='MESH':continue
  c=sum((o.matrix_world@V(k) for k in o.bound_box),V((0,0,0)))/8;r=max(o.dimensions)/2;l=(c-q).xy.length-r
  if l>(60 if r<1.2 else 90 if r<2.5 else 170 if r<8 else 420):gone.append(o)
 D.batch_remove(gone);D.orphans_purge(do_recursive=True);bpy.ops.wm.save_as_mainfile(filepath=CUT,compress=False)
else:bpy.ops.wm.open_mainfile(filepath=CUT,load_ui=False)
S=bpy.context.scene;T0=time.time();S.render.fps=24;ran=random.Random(7);U=ran.uniform;ARGS=A;materials();collection('Shot');ACT=COL;GR=D.objects['Sunbreak • ground']
_s=open(MW+'/shot.py',encoding='utf8').read();exec(_s[_s.index('def height('):_s.index('SPOTS_={}')])
P_=[p.co.to_3d() for p in D.objects['SurferPath_01'].data.splines[0].points];I0=min(range(len(P_)),key=lambda i:(P_[i]-V((*SITE,0))).xy.length)
sq=min((o for o in D.objects if abs(o.matrix_world.translation.x-SITE[0])<1 and abs(o.matrix_world.translation.y-SITE[1])<1),key=lambda o:-o.matrix_world.translation.z,default=None);zg=height(*SITE);base=V((*SITE,zg));print('RESULT square',sq and sq.name,round(zg,2),'nearest road point',I0,'of',len(P_),[round(x,1) for x in P_[I0]])
if NAME=='action':
 i=I0;p,d,n=road(1,i);side=1 if (base-p).dot(n)>0 else -1;n=n*side       # n points from the road to the tower
 hit=on(p-d*6.5-n*3.2,.03)
 Tw=towers.tower(ACT,(3,2),Matrix.Translation(base)@Matrix.Rotation(0,4,'Z'),'burning',hit,('S3_FX_Beam','S3_FX_Focus'))
 X_=towers.tower(ACT,(0,0),Matrix.Translation(hit)@tilt(hit.x,hit.y),extra=('GL_FX_Spot',))
 for k,o in X_.items():o.hide_render=o.hide_viewport=k!='GL_FX_Spot'
 X_['GL_FX_Spot'].scale=(.95,)*3;burn=X_['GL_FX_Burn'].data
 surfers([('Surfer_HotFeet',f) for f in(1,4,7,10)],big=(1,8,15))
 def hot(q,a,k):
  M=Matrix.Translation(on(q))@T(r=(0,0,a));put(ACTS['Surfer_HotFeet',k],M);o=D.objects.new('Burn',burn);ACT.objects.link(o);o.matrix_world=M@Matrix.Translation((0,.30,.78))@Matrix.Rotation(radians(U(0,360)),4,'Z')@Matrix.Scale(.9,4)
 for a,s_,r,k in((-.6,1.9,30,1),(1.6,.9,200,4),(-2.3,-.4,110,7),(1.2,-2.0,-60,10),(-1.1,-2.6,150,1),(3.0,-.4,60,7),(-3.4,1.6,-20,4),(2.6,2.5,100,10)):hot(hit+d*a+n*s_,yaw(d)+r,k)
 crowd(p-d*12,-d,64,3.6,22,bigs=.07);crowd(p+d*1.5,-d,9,3.4,3.5,keep=lambda q:(q-hit).xy.length>4.4,bigs=0)
 car=on(p+d*4.2-n*1.0);buggy(car,yaw(d)+4);tracks([on(p+d*x-n*(1.0+.10*(4.2-x))) for x in range(-18,4)])
 camera(on(p)+d*7.5-n*21+Z*6.2,on(p)-d*2.2+n*6+Z*8.0,24.5)
if NAME.startswith('seat'):
 mix=(6,0) if 'noon' in NAME else (0,6) if 'eye' in NAME else (0,0)
 i=min(range(I0),key=lambda k:abs((P_[k]-base).xy.length-60+0*k)+(0 if k<I0 else 99));p,d,n=road(1,i);t=(base-p).normalized();t.z=0;t.normalize();h=(d*.45+t*.55).normalized();car=on(p)
 towers.tower(ACT,mix,Matrix.Translation(base)@Matrix.Rotation(radians(-62),4,'Z'),'watching',tuple(car+Z*1.2));print('RESULT car to tower',round((car-base).xy.length,1),'m')
 surfers(big=(1,8));crowd(p+d*22,d,16,3.2,26,bigs=.1);buggy(car,yaw(h));z=car.z;c=car-h*6.6;camera(V((c.x,c.y,max(z+2.9,height(c.x,c.y)+1.7))),V((car.x,car.y,z+2.6))+h*9,22.2)
render()
