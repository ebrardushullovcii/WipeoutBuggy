# renders/race-items.png: item boxes and all four items in use. The pack races towards the camera (-Y).
import os;D=os.path.dirname(os.path.abspath(__file__));exec(open(D+'/items.py').read())
begin();fns=[item_box,water_balloon,banana,mini_wave,seagull]
for f in fns:collection(f.__name__);f()
exec(open(D+'/stage.py').read());O=bpy.data.objects;setup(True,-.33);ALL=[o for c in bpy.data.collections if c.name in [f.__name__ for f in fns] for o in c.objects]
fetch_car();plant(260,trees=95);b=spray();z0=lambda x,y:Hh(x,y)
def rival(k,name,x,y,yaw,z=0,tilt=(0,0),clipname='RideLoop',frame=1,eject=None):
 with bpy.data.libraries.load(ART+'/rivals/'+k+'.blend') as (a,c_):c_.collections=[name]
 c=c_.collections[0];S.collection.children.link(c);g=next(o for o in c.objects if '_Grid' in o.name);g.location=(x,y,z0(x,y)+z);g.rotation_euler=(radians(tilt[0]),radians(tilt[1]),radians(yaw))
 arm=next(o for o in c.objects if o.type=='ARMATURE')
 for t in arm.animation_data.nla_tracks:
  t.mute=clipname not in t.name
  if not t.mute:t.strips[0].use_animated_time=True;t.strips[0].strip_time=frame
 if eject:arm.location,arm.rotation_euler=eject[0],[radians(a) for a in eject[1]]
 return g
S.frame_set(1)
# sidelines
for i in range(16):
 y=-4+i*4.6
 for s in(-1,1):
  x=s*8.4
  put('Course stake',x,y,1.1,0,0)
  if i%3==1:put('Sail %d'%(i%3),x+s*.9,y,1.05,0,0 if s<0 else pi)
  if i%4==2:put('Drum %d'%(i%2),x+s*.8,y+1.2,1.0)
GX=lambda n,M,f=1,c=None:frozen(O[n],M,f,c)
def ibox(x,y,yaw,s=1,q=True):
 M=T((x,y,z0(x,y)+.98*s),(9,-7,yaw),s);inst(O['ItemBox_Frame'].data,M);inst(O['ItemBox_Panels'].data,M);inst(O['ItemBox_Question'].data,T((x,y,z0(x,y)+.98*s),(0,0,yaw*.4),s))
ibox(-4.02,-2.55,22,1.0)
# the buggy has just burst a box
buggy(3.0,-.6,-9,.05,-3,2);c0=V((3.05,-3.2,1.15+z0(3,-3)));q=random.Random(6)
for sx in(-1,1):
 for sy in(-1,1):
  for sz in(-1,1):d=V((sx*1.25+q.uniform(-.2,.2),sy*.6-.4,sz*.75+.35+q.uniform(-.1,.2)));inst(O['ItemBox_Corner'].data,Matrix.Translation(c0+d)@Matrix.Diagonal((sx,sy,sz,1))@T(r=[q.uniform(-35,35) for _ in range(3)],s=.92))
b.mat='glow'
for i in range(16):a=tau*i/16;d=V((cos(a),-.25,sin(a)));p=c0+d*q.uniform(1.2,2.0);b.prism(star(q.uniform(.07,.15),.45),.04,'glowgold','orange',.006,aim(p,(-.2,-1,.3)))
b.mat='paint'
# banana board: Ria's jetboard has slid out on it
bx,by=-1.35,.7;inst(O['BananaBoard_Deck'].data,T((bx,by,z0(bx,by)),(0,0,24),1.3))
for n in('Front','Rear'):o=O['BananaBoard_Wheels_'+n];inst(o.data,T((bx,by,z0(bx,by)),(0,0,24),1.3)@Matrix.Translation(o.location))
rival('dart','Ria_07',-2.3,3.0,-62,.85,(-26,30),'Wipeout',5,((.15,-.35,1.15),(-28,20,18)))
for i in range(3):b.tube([V((bx+.5*sin(t*2+i),by+.7+i*.22+t*.9,.06+z0(bx,by)))+X*(.3*i-.3) for t in(0,.3,.6,.9,1.2)],[.0,.05,.05,.04,0],'cream',5,sm=2)
# water balloons: one in the air, one gone off on Tug's hull
g=rival('tug','Tug_90',3.3,7.0,-8,0,(0,-4),'RideLoop',15);sp=V((3.25,5.0,2.55+z0(3.3,5)));burst(b,sp-Z*.5,1.0,16,1.0,seed=11);drops(b,sp,(1.0,.4,.8),46,(.03,.10),seed=6)
wb=V((1.15,1.6,3.75+z0(1,1)));inst(O['WaterBalloon_Mesh'].data,Matrix.Translation(wb)@T(r=(6,-20,-12),s=1.75));tr=[wb+V((.10-.55*t,.4+.2*t,.35-.12*t-.75*t*t)) *1 for t in(0,.4,.8,1.2,1.6)]
for k in(-.22,0,.22):b.tube([wb+V((.45+.75*t+k*.2,-.55*t,.05+k-.5*t*t)) for t in(0,.35,.7,1.05)],[.05,.045,.03,0],('aqua','foam','aqua')[round(k/.22)+1],6,sm=2)
for i in range(4):inst(O['WaterBalloon_Scrap'].data,T((3.2+q.uniform(-1.3,1.3),4.8,3.2+q.uniform(-.5,.9)),(q.uniform(0,180),q.uniform(0,90),q.uniform(0,180)),1.2))
# mini wave rolling through with a flamingo kart stuck on top
mx,my=-4.5,6.6;inst(O['MiniWave_Mesh'].data,T((mx,my,z0(mx,my)),(0,0,16),1.75));rival('float','Jett_44',mx+.35,my+1.15,34,1.95,(-14,14),'RideLoop',9);burst(b,(mx,my-1.4,.1+z0(mx,my)),.55,14,.6,seed=4,arc=(pi,2*pi));drops(b,(mx,my-.6,1.3+z0(mx,my)),(1.6,.5,.8),40,(.03,.09),seed=9)
# seagull making off with Squall's item
rival('tug','Squall_99',.1,12.4,6,0,(0,0),'RideLoop',30)
r=O['Seagull'];track(r,'Gull_Fly',7);S.frame_set(7)
for n in('Seagull_Mesh','Seagull_Swag'):me=bpy.data.meshes.new_from_object(O[n].evaluated_get(bpy.context.evaluated_depsgraph_get()));inst(me,T((-2.55,1.9,4.55+z0(0,2)),(4,-10,-16),1.5))
S.frame_set(1)
for x,y in((5.9,18),(-3.4,19),(2.6,23)):ibox(x,y,20,1.1)
# dust off the back wheels
for i in range(60):
 s=q.choice((-1,1));t=q.uniform(0,1);b.ball((3.05+s*1.05+q.gauss(0,.2)+.25*t,1.0+2.3*t,.12+z0(3,2)+q.uniform(0,.5)*t),q.uniform(.03,.10)+.05*t,('cream','cocolt')[i%4==0],6,4)
for o in ALL:o.hide_render=True
b.make('Race effects');camera((-1.6,-9.3,3.0+z0(0,-9)),(-.05,2.3,1.95+z0(0,0)),25);output('race-items')
