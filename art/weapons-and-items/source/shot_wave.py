# renders/personal-wave.png: the starting weapon from the game camera
import os;D=os.path.dirname(os.path.abspath(__file__));exec(open(D+'/weapons.py').read())
begin();collection('wave');W=personal_wave();exec(open(D+'/stage.py').read())
setup();fetch_car();fetch_surfers();plant(650)
W.rotation_euler.z=pi;W.location=(0,0,Hh(0,0)+.01);buggy(0,0,180,.02,0,0)
S.frame_set(5);bpy.context.view_layer.update()
WM=W.matrix_world.copy()
b=spray()
# riders on the wave: (side, position along it, how far down the face, pose, size)
def spot(tag,i):return (WM@bpy.data.objects['RideSpot_%s%d'%(tag,i)].matrix_local).translation
for tag,i,pose,yaw,by,dz in(('L',1,2,58,-30,0),('L',2,1,40,-14,.0),('L',3,0,62,-38,0),('R',1,0,-62,34,0),('R',2,3,-44,18,0),('R',3,1,-58,42,0)):
 p=spot(tag,i);sd=1 if p.x>0 else -1;M=T((p.x,p.y+.1,p.z+dz),(-13,sd*9,-by*1.0));rider(M,pose,yaw)
 burst(b,(p.x+sd*.1,p.y-.72,p.z-.10),.24,7,.6,seed=i+(5 if sd>0 else 0),arc=(pi,2*pi))
# taps feeding the wave, wheels skimming
for s in(-1,1):
 p=V((s*1.99,-.02,1.16+Hh(0,0)));b.tube([p,p-Z*.22+X*s*.03,p-Z*.5+X*s*.10],[.10,.10,.14],'aqua',9);b.tube([p+Y*.05,p-Z*.3+Y*.10,p-Z*.55+Y*.12],[.05,.05,.07],'foam',6);burst(b,p-Z*.45+X*s*.08,.20,8,.6,seed=3+s)
 burst(b,(s*1.05,-1.55,.02+Hh(0,0)),.42,9,.75,seed=8+s,arc=(pi*1.05,pi*1.95));drops(b,(s*1.1,-2.0,.55+Hh(0,0)),(.25,.4,.25),22,seed=4+s)
puddle(b,0,-.3,1.5,2.0,4,.025)
# surfers thrown off the front, others jogging in to get on
for x,y,z,p,r in((-1.6,6.2,2.4,4,(70,30,20)),(2.4,7.0,3.1,4,(120,-25,190)),(4.9,4.0,2.9,4,(35,-60,80))):
 M=T((x,y,z+Hh(x,y)),r);inst(RIDERS[p],M);inst(DECK,T((x+.9,y+.5,z+.7+Hh(x,y)),(r[1],r[0]*.6,r[2]+50),1.1));drops(b,(x,y-.2,z-.3+Hh(x,y)),(.5,.4,.45),12,seed=int(z*10))
rq=random.Random(21);pl=[]
for i in range(900):
 y=rq.uniform(8.5,46);x=rq.uniform(-1,1)*(5.4+.10*y)+3.2*sin(y*.028)*smoothstep(18,60,y);big=rq.random()<.10;m=1.5 if big else .82
 if any(hypot(x-a,y-c)<m+d for a,c,d in pl) or len(pl)>125:continue
 pl.append((x,y,m));actor(x,y,degrees(atan2(x,y))*-.9+rq.uniform(-14,14),big,s=rq.uniform(.95,1.07))
b.make('Water effects')
camera((0,-8.9,4.75+Hh(0,0)),(0,3.9,1.02+Hh(0,0)),25)
output('personal-wave')
