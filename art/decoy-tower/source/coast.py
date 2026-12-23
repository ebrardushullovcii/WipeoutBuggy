"""Pictures on the coast map. blender -b -P coast.py -- fans|topple|driver [width] [samples]
Uses the map, the crowd and the buggy with their own helpers and never changes them."""
import sys,os,importlib.util
HERE=os.path.dirname(os.path.abspath(__file__));ART=os.path.dirname(os.path.dirname(HERE));A_=sys.argv[sys.argv.index('--')+1:];NAME=A_[0];WID=int(A_[1]) if len(A_)>1 else 800;SPP=int(A_[2]) if len(A_)>2 else 12
sys.dont_write_bytecode=True;BOSS=ART+'/bosses/source';sys.path.insert(0,BOSS)
sp=importlib.util.spec_from_file_location('crowd_stage',ART+'/surfers/crowd/source/stage.py');cs=importlib.util.module_from_spec(sp);sp.loader.exec_module(cs)
sys.argv=sys.argv[:sys.argv.index('--')+1]+['van','100','8','work'];t=open(BOSS+'/shots.py',encoding='utf8').read();t=t[:t.index("exec(open(os.path.join(ROOT, 'source', 'scenes.py'))")];b={'__name__':'boss','__file__':BOSS+'/shots.py'};exec(compile(t,'boss','exec'),b)
sys.path.remove(BOSS)
for m in('kit','anim','tiers','stage','sheet','moves'):sys.modules.pop(m,None)
sys.path.insert(0,HERE)
import stage as st,moves,bpy,random
from mathutils import Vector as V,Matrix
from math import *
D=bpy.data;S=b['S'];on,at,line,height,buggy=b['on'],b['at'],b['line'],b['height'],b['buggy']
arm,O=cs.load();[setattr(o,'hide_viewport',True) for o in O.values()];g=st.model();st.gpu(S,SPP);R=random.Random(4);C={};LOOK=cs.LOOKS
OUT=HERE+('/../renders/' if WID>=1600 else '/../work/')
def surfer(p,ang,clip,f,look,lod=0,pitch=0,z=None):
 k=(look,lod,clip,f)
 if k not in C:C[k]=cs.skinned(arm,O[look,lod],clip,f)
 q=on(p[0],p[1]) if z is None else V((p[0],p[1],z));return cs.put(C[k],q,ang,pitch)
def square(i):o=D.objects['TowerSquare_%02d'%i];m=o.matrix_world;return m.translation.copy(),m.to_euler().z
def snap(loc,tgt,lens,h=.625):st.shoot(OUT+('action' if NAME=='fans' else NAME)+'.png',loc,tgt,lens,(WID,int(WID*h)),S)
face=lambda p,q:atan2(q[1]-p[1],q[0]-p[0])+pi/2          # turn a model at p toward q
if NAME=='fans':
 c,a=square(4);yaw=degrees(a)-16;p,sh,hi=moves.pose(g,'Wave',.15);st.tower(g,3,0,c-V((0,0,.02)),yaw,p,sh,hi)
 F=lambda ang,r:(c.x+r*sin(radians(ang+yaw)),c.y-r*cos(radians(ang+yaw)));spots=[]
 for ring,(r0,n) in enumerate(((6.6,13),(8.6,17),(10.9,18),(13.6,15))):
  for i in range(n):
   an=-105+210*(i+.5)/n+R.uniform(-3.5,3.5)
   if ring<2 and abs(an)<9:continue
   q=F(an,r0+R.uniform(-.5,.5));near=sorted(range(len(spots)),key=lambda j:hypot(spots[j][0]-q[0],spots[j][1]-q[1]))[:4];L=[k for k in LOOK if k not in{spots[j][2] for j in near}];k=R.choice(L);spots.append((*q,k))
   clip='Cheer' if R.random()<.72-.12*ring else 'Idle';surfer(q,face(q,c)+R.uniform(-.2,.2),clip,1+R.randrange(0,24),k,0 if ring else 1)
 q=line(3);Q=min(range(len(q)),key=lambda j:(q[j]-c).length)      # more of them leave the road
 for i in range(26):
  s=i/25;e=q[max(0,Q-60)];u=V((c.x-15*cos(.5),c.y-6,0)).lerp(V((e.x,e.y,0)),s);u+=V((R.uniform(-2.2,2.2),R.uniform(-2.2,2.2),0));w=(u.x,u.y)
  surfer(w,face(w,c)+R.uniform(-.2,.2),'Run',1+R.randrange(18),R.choice(LOOK),1)
 cam=on(c.x-12.5,c.y-28);cam.z=c.z+4.4;snap(cam,(c.x+6.2,c.y,c.z+9.3),23)
if NAME=='topple':
 c,a=square(5);yaw=degrees(a)+20;ph=-62;p,sh,hi=moves.pose(g,'Topple',.60,ph);st.tower(g,0,2,c-V((0,0,.02)),yaw,p,sh,hi);dirv=lambda an,r:(c.x+r*sin(radians(an+yaw)),c.y-r*cos(radians(an+yaw)));hit=dirv(ph,9)
 n=0
 for i in range(150):
  an=ph+R.uniform(-55,55);r=R.uniform(5.2,18);w=dirv(an,r)
  if any(hypot(w[0]-x,w[1]-y)<1.35 for x,y in C.get('s',[])):continue
  C.setdefault('s',[]).append(w);under=abs(an-ph)<24 and r<14;away=degrees(atan2(w[1]-c.y,w[0]-c.x));surfer(w,face(w,c)+(pi if under or r>11 else 0)+R.uniform(-.5,.5) if under else face(w,c)+R.uniform(-.3,.3),'Run' if under else 'Cheer',1+R.randrange(18),R.choice(LOOK));n+=1
  if n>46:break
 back=dirv(ph+180,6.3);car=buggy(on(*back),face(back,c));car.rotation_euler=(Matrix.Rotation(face(back,c),3,'Z')@Matrix.Rotation(radians(6),3,'X')).to_euler()
 m=dirv(ph+90,31);cam=on(*dirv(ph+64,33));cam.z=c.z+4.0;t_=dirv(ph,3.2);snap(cam,(t_[0],t_[1],c.z+6.0),27)
if NAME=='driver':
 best=[];G=D.objects['Sunbreak • ground'];dg=bpy.context.evaluated_depsgraph_get()
 for i in range(1,36):
  c,a=square(i)
  for k in range(1,5):
   q=line(k)
   for j in range(12,len(q)-12,5):
    p=q[j];dv=c-p;dv.z=0
    if not 57<dv.length<63:continue
    d=q[j+8]-q[j-8];d.z=0;off=degrees(d.normalized().angle(dv.normalized()));off=min(off,180-off);fr=degrees(V((sin(a),-cos(a),0)).angle((-dv).normalized()))
    if off>16 or fr>50:continue
    e=on(p.x,p.y,1.55);clear=0
    for z in(1.5,4,8,12):
     w=c+V((0,0,z));v=w-e;ok,loc,n_,ix,ob,_=S.ray_cast(dg,e+v.normalized()*4,v.normalized(),distance=v.length-9);clear+=not ok
    best.append((-clear,round(off+fr*.4,1),i,k,j,round(dv.length,1),round(off),round(fr)))
 best.sort();print('BEST',best[:6],flush=True);_,_,i,k,j,*_=best[0];c,a=square(i)
 p,sh,hi=moves.pose(g,'Wave',.15);st.tower(g,0,0,c-V((0,0,.02)),degrees(a),p,sh,hi)
 pos=on(*line(k)[j].xy);an=face(pos,c);car=buggy(pos,an);hd=V((sin(an),-cos(an),0));f1,f0=on(*(pos+hd*1.6).xy),on(*(pos-hd*1.6).xy);car.rotation_euler=(Matrix.Rotation(an,3,'Z')@Matrix.Rotation(-atan2(f1.z-f0.z,3.2)*-1 if 0 else atan2(f0.z-f1.z,3.2),3,'X')).to_euler();bpy.context.view_layer.update()
 nana=[o for o in b['_car'][0].objects if o.name.startswith('Nana seated')];P_=[v.co for o in nana for v in o.data.vertices];top=max(v.z for v in P_);hd_=[v for v in P_ if v.z>top-.42];eye=V((0,sum(v.y for v in hd_)/len(hd_),top-.16))
 for o in nana:o.hide_render=True
 for i_ in range(16):
  s=.42+.5*i_/16;w=pos.lerp(c,s);w=(w.x+R.uniform(-5,5),w.y+R.uniform(-5,5))
  if hypot(w[0]-c.x,w[1]-c.y)>6:surfer(w,face(w,c),'Run',1+R.randrange(18),R.choice(LOOK),1)
 snap(car.matrix_world@eye,(c.x,c.y,c.z+5.5),21,.5625)
