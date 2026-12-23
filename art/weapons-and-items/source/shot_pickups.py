# renders/pickups.png: XP trail, chest shut, chest bursting open with the pick-1-of-3 bubbles
import os;D=os.path.dirname(os.path.abspath(__file__));exec(open(D+'/items.py').read())
begin();collection('w1');shark();collection('w2');beach_ball();collection('w3');ducks();collection('x');xp();collection('l');loot();exec(open(D+'/stage.py').read())
O=bpy.data.objects;setup(exposure=-.34);ALL=[o for o in S.objects if o.name.split('_')[0] in('Shark','ChumBucket','BeachBall','BeachBlaster','DuckDispenser','Duck','XP','LootBox','Seagull')]
fetch_car();fetch_surfers();plant(900,keep=lambda x,y:y>9 or abs(x)>7);b=spray()
def chest(x,y,yaw,clipname,f,s=1):
 r=O['LootBox_Rig'];M=T((x,y,Hh(x,y)),(0,0,yaw),s);track(r,clipname,f);S.frame_set(f);bpy.context.view_layer.update()
 for n in('LootBox_Mesh','LootBox_Shades','LootBox_Bubbles'):
  me=bpy.data.meshes.new_from_object(O[n].evaluated_get(bpy.context.evaluated_depsgraph_get()));inst(me,M)
 return M,[M@r.pose.bones['prize%d'%i].head for i in(1,2,3)]
def lamp(p,e,c,r=.3):l=bpy.data.lights.new('glow','POINT');l.energy=e;l.color=c;l.shadow_soft_size=r;o=bpy.data.objects.new('glow',l);S.collection.objects.link(o);o.location=p
M,_=chest(-2.75,1.0,16,'Loot_Idle',13,1.05);lamp(M@V((0,-.75,.85)),26,(1,.72,.28),.1)
M,pz=chest(2.35,.1,-12,'Loot_Open',61,1.12);lamp(M@V((0,-.05,1.15)),105,(1,.74,.30),.35)
CAMP=V((0,-8.3,3.35+Hh(0,0)))
# what is inside the bubbles
for p,n,s,yaw,dz in((pz[0],'BeachBall_Ball',.62,4,0),(pz[1],'Shark_Mesh',.36,38,-.02),(pz[2],'Duck',.80,-26,-.36)):inst(O[n].data,T((p.x,p.y,p.z+dz*1.12),(0 if n!='Shark_Mesh' else 8,0,yaw),s*1.12))
# god rays out of the chest, sparks, and the shades still in the air
b.mat='glass'
for i in range(9):
 a=radians(-58+116*i/8);c=M@V((0,.02,.80));d=(M.to_3x3()@V((sin(a),-.10,cos(a)))).normalized();u=d.cross(-Y).normalized();L=2.9+.7*(i%2);v0,f0=len(b.v),len(b.f);q=[b.vt(c+u*.10),b.vt(c-u*.10),b.vt(c+d*L-u*.30),b.vt(c+d*L+u*.30)];b.fc(q,'glowgold');b.close(v0,f0,-Y)
b.mat='glow';q=random.Random(8)
for i in range(26):
 a=radians(q.uniform(-75,75));r=q.uniform(1.1,2.9);p=M@V((sin(a)*r,-.2+q.uniform(-.4,.4),.9+cos(a)*r));b.prism(star(q.uniform(.05,.13),.45),.03,'glowgold','orange',.005,aim(p,CAMP-p)@T(r=(0,0,q.uniform(0,70))))
b.mat='paint'
me=bpy.data.meshes.new_from_object(O['LootBox_Shades']);vs=[v.co.copy() for v in me.vertices];c=sum(vs,V())/len(vs);me.transform(Matrix.Translation(-c));inst(me,Matrix.Translation(M@V((1.62,-.75,1.18)))@T(r=(-24,34,8),s=1.12))
# XP: a ribbon of small stars to drive through, two large ones
def xpz(x,y):return Hh(x,y)+.42
for i in range(13):x=-.75+.42*sin(i*.55);y=-3.2+i*1.15;inst(O['XP_Small'].data,T((x,y,xpz(x,y)+.05*sin(i*1.3)),(0,0,-32+27*(i%4)),1.15))
for x,y in((-4.4,-1.9),(-3.7,-2.6),(-4.9,-2.8),(4.6,-2.5),(5.4,-1.6),(-1.9,-3.3),(1.0,-3.4),(6.3,4.5),(-6.6,5.2),(3.6,6.3)):inst(O['XP_Small'].data,T((x,y,xpz(x,y)),(0,0,ran.uniform(-40,40)),1.15))
for x,y,s in((-.35,-1.55,1.0),(-5.3,.7,1.05)):
 Q=T((x,y,Hh(x,y)+.88),(0,0,0),s);inst(O['XP_Large_Star'].data,Q@T(r=(0,0,14)));inst(O['XP_Large_Orbit'].data,Q@T(r=(24,12,0)))
buggy(-.9,13.5,14,.02);pl=[(-.9,13.5,3)]
rq=random.Random(3)
for i in range(700):
 x,y=rq.uniform(-20,20),rq.uniform(9,40);big=rq.random()<.08;m=1.4 if big else .85
 if len(pl)>70 or any(hypot(x-a,y-c)<m+d for a,c,d in pl) or abs(x)>5+.4*y or (abs(x+.5)<1.4 and y<13):continue
 pl.append((x,y,m));actor(x,y,degrees(atan2(-(x+.9),y-13.5)) if y>13 else rq.uniform(140,220),big)
for o in ALL:o.hide_render=True
b.make('Sparkle');camera(CAMP,(0,0,1.32+Hh(0,0)),30,2.8,8.2);output('pickups')
