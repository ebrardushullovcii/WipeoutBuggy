# The sign of sleep for every tower: nightcap and ZZZ. The cap's opening is 1 m in radius and the biggest letter about 1 m tall, the game scales both
import os;exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'kit.py')).read())
from regions import SLEEP
REG=SLEEP
def sleep_material():
 def img(n,cs='sRGB'):i=bpy.data.images.load(SRC+'/maps/'+n+'.png',check_existing=True);i.colorspace_settings.name=cs;i.pack();return i
 m=bpy.data.materials.new('M_Sleep');m.use_nodes=True;m.use_backface_culling=True;t=m.node_tree;b=t.nodes['Principled BSDF'];MAT['paint']=m
 a=t.nodes.new('ShaderNodeTexImage');a.image=img('Sleep');a.location=(-700,300);t.links.new(a.outputs[0],b.inputs['Base Color']);t.links.new(a.outputs[0],b.inputs['Emission Color']);b.inputs['Emission Strength'].default_value=.10
 o=t.nodes.new('ShaderNodeTexImage');o.image=img('Sleep_ORM','Non-Color');o.location=(-700,-50);s=t.nodes.new('ShaderNodeSeparateColor');s.location=(-380,-50);t.links.new(o.outputs[0],s.inputs[0]);t.links.new(s.outputs[1],b.inputs['Roughness'])
# middle line of the cap, and how wide it is there
LINE=[((0,0,.16),.97),((0,0,.42),.95),((.02,0,.72),.87),((.08,0,1.02),.76),((.20,0,1.30),.64),((.42,0,1.52),.53),((.72,0,1.62),.44),((1.03,0,1.55),.36),((1.27,0,1.33),.29),((1.41,0,1.03),.23),((1.46,0,.70),.17),((1.47,0,.40),.11)]
BOBBLE=V((1.47,0,.10))
CAP={'cap_root':((0,0,0),(0,0,.3),None),'cap_body':((0,0,.3),(.05,0,.9),'cap_root'),'cap_fold':((.20,0,1.30),(.72,0,1.62),'cap_body'),'cap_tip':((1.03,0,1.55),(1.41,0,1.03),'cap_fold'),'cap_bobble':((1.47,0,.40),(1.47,0,.0),'cap_tip'),'cap_tag':((-1.05,-.52,.16),(-1.05,-.52,-.30),'cap_root')}
def cap_w(i,n):
 # how much every ring follows each bone
 K=[(0,{'cap_root':1}),(1.2,{'cap_root':.5,'cap_body':.5}),(2.6,{'cap_body':1}),(4,{'cap_body':.5,'cap_fold':.5}),(5.4,{'cap_fold':1}),(7,{'cap_fold':.5,'cap_tip':.5}),(8.6,{'cap_tip':1}),(11,{'cap_tip':.6,'cap_bobble':.4})]
 for (a,p),(b,q) in zip(K,K[1:]):
  if a<=i<=b:t=(i-a)/(b-a);w={k:p.get(k,0)*(1-t)+q.get(k,0)*t for k in{*p,*q}};return {k:x for k,x in w.items() if x>.01}
 return {'cap_tip':.6,'cap_bobble':.4}
def nightcap(d,rig):
 b=B();n=(36,16,9)[d];sm=(3,1,1)[d];ids=[i/sm for i in range(11*sm+1)];P=catmull([V(p) for p,r in LINE],sm);R_=[a if isinstance(a,float) else a for a in catmull([V((r,0,0)) for p,r in LINE],sm)];R_=[a.x for a in R_]
 if d==2:keep=[0,2,4,5,7,9,11];P=[P[i] for i in keep];R_=[R_[i] for i in keep];ids=keep
 if d==1:keep=[0,1,2,3,4,5,6,7,8,9,11];P=[P[i] for i in keep];R_=[R_[i] for i in keep];ids=keep
 rows=[]
 for i,(p,r) in enumerate(zip(P,R_)):
  t=(P[min(i+1,len(P)-1)]-P[max(i-1,0)]).normalized();u=V((0,1,0));w=u.cross(t).normalized()
  # soft folds where the cap bends over
  f=1+(.035*sin(ids[i]*4.6)*smoothstep(2,4,ids[i])*(1-smoothstep(8,10,ids[i])) if d==0 else 0);rows.append((p,u*r*f,w*r*f))
 g=ids[-1];b.loft(rows,'sock',n,False,ws=[cap_w(i,g) for i in ids],uv=lambda a,c:(a,ids[round(c*(len(ids)-1))]/g))
 # the fluffy cuff, thicker in some places than in others
 b.bone='cap_root';m=(30,16,9)[d];rr=lambda i:.235+(.022*sin(i*2.1)+.016*sin(i*5.3+1) if d<2 else 0);b.tube([(cos(tau*i/m)*1.0,sin(tau*i/m)*1.0,.20+(.012*sin(i*3.7) if d==0 else 0)) for i in range(m)],[(rr(i),rr(i+3)*1.02) for i in range(m)],'fluff',(12,7,4)[d],up=Z,closed=True)
 b.disc((0,0,.10),(0,0,-1),.96,'inside',(16,10,6)[d])
 b.bone='cap_bobble'
 if d==0:
  r=random.Random(4);v0=len(b.v);b.ball(BOBBLE,.40,'bobble',18,11)
  for i in range(v0,len(b.v)):q=b.v[i]-BOBBLE;b.v[i]=BOBBLE+q*(1+r.uniform(-.055,.075))
 else:b.ball(BOBBLE,.40,'bobble',(0,11,6)[d],(0,7,4)[d])
 # do not disturb
 b.bone='cap_tag'
 if d<2:
  with b.on(T((-1.09,-.62,.16),(0,0,-52))):
   if d==0:b.tube([(-.055,.02,.02),(-.05,-.03,-.10),(0,-.035,-.17),(.05,-.03,-.10),(.055,.02,.02)],.016,'cord',4,up=Y)
   w,h=.23,.40;b.prism([(-w,-h),(w,-h),(w,h),(-w,h)] if d else [(-w,-h+.05),(-w+.05,-h),(w-.05,-h),(w,-h+.05),(w,h-.05),(w-.05,h),(-w+.05,h),(-w,h-.05)],.03,'zside',None,.008 if d==0 else 0,frame(X,Z,-Y,(0,-.02,-.55)),art=('tag',-w,-h,w,h))
 return b.make('nightcap_LOD%d'%d,None,rig=rig)
ZPTS=[(-.46,.50),(.46,.50),(.46,.19),(-.02,-.20),(.48,-.20),(.48,-.50),(-.48,-.50),(-.48,-.19),(0,.20),(-.46,.20)]
def grown(P,g):
 # outline moved outwards by g
 o=[];n=len(P);p=[V((a[0],a[1])) for a in P]
 if sum(p[i].x*p[(i+1)%n].y-p[(i+1)%n].x*p[i].y for i in range(n))<0:p.reverse()
 for i in range(n):
  e,f=(p[i]-p[i-1]).normalized(),(p[(i+1)%n]-p[i]).normalized();m=V((e.y+f.y,-e.x-f.x)).normalized();o.append(p[i]+m*g/max(.6,m.dot(V((e.y,-e.x)))))
 return [tuple(q) for q in o]
LIFE=90                                                                     # frames until the pattern repeats
def zpath(t):
 # one letter's way up: place, size and tilt at t from 0 to 1
 s=.40+.85*t;pop=smoothstep(0,.13,t)*(1-smoothstep(.87,1,t));return V((-.10-1.15*t+.26*sin(t*tau*1.5),0,.25+4.3*t)),max(.001,s*pop),13*sin(t*tau*1.5+.9)
REST=[1/6,3/6,5/6]
ZZZ={'zzz_root':((0,0,0),(0,0,.3),None),**{'zzz_%d'%(i+1):(zpath(t)[0],zpath(t)[0]+V((0,0,.3)),'zzz_root') for i,t in enumerate(REST)}}
def zzz(d,rig):
 b=B()
 for i,t in enumerate(REST):
  p,s,a=zpath(t);b.bone='zzz_%d'%(i+1)
  with b.on(T(p,(0,-a,0),s)@frame(X,Z,-Y)):
   b.prism(grown(ZPTS,.095),.26,'zside','zside',.035 if d==0 else 0);[b.prism(ZPTS,.07,'zface','zface',.02 if d==0 else 0,T((0,0,z))) for z in((.145,) if d==2 else (-.145,.145))]
 return b.make('zzz_LOD%d'%d,None,rig=rig)
# ---------------------------------------------------------------- moves, 30 pictures a second
def swing(rig,a,b,up=0,tag=0,fwd=0,lift=0,spin=0,k=1):
 rest(rig);shift(rig,'cap_root',(0,0,lift));turn(rig,'cap_root',fwd,0,spin);rig.pose.bones['cap_root'].scale=(k,)*3
 shift(rig,'cap_body',(0,0,up*.45));shift(rig,'cap_fold',(0,0,up*.55));turn(rig,'cap_fold',b*.35,a*.45,0);turn(rig,'cap_tip',b*.6,a*.8,0);turn(rig,'cap_bobble',b,a,0);turn(rig,'cap_tag',tag,0,tag*.4)
def cap_sleep(rig,f):
 # breathing: the cap swells and the bobble swings along
 t=tau*(f-1)/LIFE;swing(rig,9*sin(t-.9),7*sin(2*t),.075*sin(t),6*sin(t-.5))
def cap_on(rig,f):
 # falls from above, lands on frame 13, wobbles and goes over into sleeping
 q=smoothstep(26,45,f);a0,b0,u0,g0=9*sin(-.9),0,0,6*sin(-.5)
 if f<=13:t=(f-1)/12;swing(rig,-46*(1-t*.5),0,.30,34,-14*(1-t),3.6*(1-t*t),70*(1-t))
 else:
  t=(f-13)/30;e=exp(-4.2*t);w=cos(t*tau*2.6);swing(rig,a0*(1-e)+52*e*w,b0+16*e*sin(t*tau*2),-.34*e*cos(t*tau*3.1),g0*(1-e)-40*e*w)
def cap_off(rig,f):
 # a jump and off it flies, turning, until it is gone
 if f<=6:t=smoothstep(1,6,f);swing(rig,9*sin(-.9)+30*t,0,-.30*t,-3+20*t)
 else:t=(f-6)/22;swing(rig,-60*sin(t*pi),30*t,.35*(1-t),-60*t,35*t,4.6*t-1.6*t*t,520*t,max(.001,1-smoothstep(.62,1,t)))
def zz(rig,f,k=1):
 rest(rig)
 for i,t in enumerate(REST):
  n='zzz_%d'%(i+1);p,s,a=zpath((t-REST[0]+(f-1)/LIFE)%1);q,s0,a0=zpath(t);shift(rig,n,p-q);turn(rig,n,0,-(a-a0),0);rig.pose.bones[n].scale=(max(.001,s/s0*k),)*3
def zz_end(rig,f):t=(f-1)/12;zz(rig,1,(1+.55*sin(min(1,t*2)*pi/2)) if t<.5 else 1.55*(1-smoothstep(.5,1,t)))
CAPCLIPS={'Cap_On':(46,cap_on),'Cap_Sleep':(LIFE+1,cap_sleep),'Cap_Off':(28,cap_off)}
ZCLIPS={'Zzz_Loop':(LIFE+1,zz),'Zzz_End':(13,zz_end)}
def sign():
 sleep_material();a=armature('nightcap',CAP);z=armature('zzz',ZZZ);return a,z,[nightcap(d,a) for d in range(3)],[zzz(d,z) for d in range(3)]
