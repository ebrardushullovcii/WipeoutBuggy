"""Pictures on the coast map. blender -b -P coast.py -- action|maelstrom|driver [width] [samples]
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
def snap(loc,tgt,lens,h=.625):st.shoot(OUT+NAME+'.png',loc,tgt,lens,(WID,int(WID*h)),S)
face=lambda p,q:atan2(q[1]-p[1],q[0]-p[0])+pi/2          # turn a model at p toward q
with D.libraries.load(ART+'/more-weapons/surfer-actions.blend') as(x,y):y.actions=[n for n in x.actions if n in('Surfer_Swirled','Surfer_Flushed')]
def normal(c,r):x=on(c.x+r,c.y)-on(c.x-r,c.y);y=on(c.x,c.y+r)-on(c.x,c.y-r);return x.cross(y).normalized()
def pool(c,R,kind='X_Whirl',spin=.7,lift=.06):
 'lays the pool on the slope and returns its matrix'
 k=R/(18. if kind=='X_Maelstrom' else 5.);n=normal(c,R*.8);q=V((0,0,1)).rotation_difference(n).to_matrix().to_4x4();hs=[(on(c.x+R*1.05*cos(i*tau/16),c.y+R*1.05*sin(i*tau/16))-c).dot(n) for i in range(16)]
 M=Matrix.Translation(c+n*(max(max(hs),0)*.75+lift))@q@Matrix.Diagonal((k,k,k**.5,1))
 for n_ in('_Water','_Rim','_Hole'):
  o=D.objects.new('W',g['P'][kind+n_].data);S.collection.objects.link(o);o.matrix_world=M@(Matrix.Rotation(-spin,4,'Z') if n_=='_Water' else Matrix())
 return M@Matrix.Diagonal((1/k,1/k,1/k**.5,1))
def noboard(me,o):
 g_=next((q.index for q in o.vertex_groups if q.name=='board'),None)
 for v in o.data.vertices:
  if any(q.group==g_ and q.weight>.5 for q in v.groups):me.vertices[v.index].co=(0,0,0)
 me.update();return me
def rider(M,r,an,f,look):
 'the same as at the black hole drain: circles with its front to the hole'
 q=M@V((r*cos(an),r*sin(an),.62));d=(M@V((0,0,.4)))-q;key=(look,'sw',f)
 if key not in C:C[key]=noboard(cs.skinned(arm,O[look,0],'Surfer_Swirled',f),O[look,0])
 return cs.put(C[key],q,atan2(d.y,d.x)+pi/2+.3)
def road_near(c,k):q=line(k);j=min(range(len(q)),key=lambda j:(q[j]-c).length);return q,j
if NAME=='action':
 c,a=square(21);q,j=road_near(c,3);e=on(*q[j].xy);yaw=degrees(face(c,e))-10;p,sh,hi=moves.pose(g,'Stir',.35);st.tower(g,2,0,c-V((0,0,.02)),yaw,p,sh,hi)
 RP=6.5;M=pool(e,RP)
 for i in range(12):r=RP*sqrt(.16+.60*(i+.5)/12);an=i*2.4;rider(M,r,an,1+(i*5)%24,LOOK[i%6])
 m=M@V((0,0,.45));k_='kip';C['fl']=noboard(cs.skinned(arm,O[k_,0],'Surfer_Flushed',10),O[k_,0]);cs.put(C['fl'],m,1.)
 dr=(q[min(j+6,len(q)-1)]-q[j-6]);dr.z=0;dr.normalize();sd=V((dr.y,-dr.x,0));sd=sd if (c-e).dot(sd)<0 else -sd
 for i in range(42):
  s_=9.5+i*.62;w=e-dr*s_+sd*R.uniform(-3.4,3.4);w=(w.x,w.y);surfer(w,face(w,e)+R.uniform(-.2,.2),'Run',1+R.randrange(18),R.choice(LOOK),1)
 cp=e+dr*9.3+sd*1.2;car=buggy(on(cp.x,cp.y),0);rl=cp-e;v=V((rl.y,-rl.x,0));an=atan2(v.y,v.x)+pi/2;car.rotation_euler=(Matrix.Rotation(an-.45,3,'Z')@Matrix.Rotation(radians(5),3,'Y')).to_euler()
 cam=on(*(e+sd*18.5+dr*15.5).xy);cam.z=e.z+10.5;t_=e.lerp(c,.45)+dr*1.5;snap(cam,(t_.x,t_.y,c.z+3.0),24)
if NAME=='maelstrom':
 c,a=square(20);q,j=road_near(c,2);dr=(q[min(j+8,len(q)-1)]-q[j-8]);dr.z=0;dr.normalize();sd=V((dr.y,-dr.x,0));sd=sd if (c-q[j]).dot(sd)<0 else -sd;e0=q[j]+sd*9.5;e=on(e0.x,e0.y);yaw=degrees(face(c,e))
 p,sh,hi=moves.pose(g,'Laugh',.1);st.tower(g,6,0,c-V((0,0,.02)),yaw,p,sh,hi);M=pool(e,18.,'X_Maelstrom',.4)
 for i in range(86):r=18*sqrt(R.uniform(.06,.86));an=i*2.4;rider(M,r,an,1+(i*5)%24,LOOK[i%6])
 cp=e+sd*21.5+dr*5;car=buggy(on(cp.x,cp.y),0);v=-dr;an=atan2(v.y,v.x)+pi/2;car.rotation_euler=(Matrix.Rotation(an+.4,3,'Z')).to_euler()
 cam=on(*(e+sd*42+dr*20).xy);cam.z=e.z+24;t_=e.lerp(c,.35);snap(cam,(t_.x,t_.y,c.z+6.0),25)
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
 p,sh,hi=moves.pose(g,'Laugh',.12);st.tower(g,0,0,c-V((0,0,.02)),degrees(a),p,sh,hi)
 pos=on(*line(k)[j].xy);an=face(pos,c);car=buggy(pos,an);hd=V((sin(an),-cos(an),0));f1,f0=on(*(pos+hd*1.6).xy),on(*(pos-hd*1.6).xy);car.rotation_euler=(Matrix.Rotation(an,3,'Z')@Matrix.Rotation(-atan2(f1.z-f0.z,3.2)*-1 if 0 else atan2(f0.z-f1.z,3.2),3,'X')).to_euler();bpy.context.view_layer.update()
 nana=[o for o in b['_car'][0].objects if o.name.startswith('Nana seated')];P_=[v.co for o in nana for v in o.data.vertices];top=max(v.z for v in P_);hd_=[v for v in P_ if v.z>top-.42];eye=V((0,sum(v.y for v in hd_)/len(hd_),top-.16))
 for o in nana:o.hide_render=True
 for i_ in range(16):
  s=.42+.5*i_/16;w=pos.lerp(c,s);w=(w.x+R.uniform(-5,5),w.y+R.uniform(-5,5))
  if hypot(w[0]-c.x,w[1]-c.y)>6:surfer(w,face(w,c),'Run',1+R.randrange(18),R.choice(LOOK),1)
 snap(car.matrix_world@eye,(c.x,c.y,c.z+5.5),21,.5625)
