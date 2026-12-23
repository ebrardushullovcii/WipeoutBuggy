# Big Bang: the tier 6 storm tower strikes a whole road of surfers at once. Runs inside shots.py.
random.seed(42)
bloom(.28,.5,1.5);beach(17,60,420,(26,-26,14),170,44);backdrop(90,60,(9,1,8),75,20,(4,1,4))
lights((.62,-.42,.35),((-10,-20,18),3300,12),((9,4,20),3000,9));s.world.node_tree.nodes['Background'].inputs[1].default_value=.44;s.view_settings.exposure=-.34
TP=V((-11.5,1.5,0));m=tower(6,2,TP,yaw=40,head=0,jaw=7)
coral=col('Salvage','ff562a');cream=col('Snow','fff4c8');mint=col('Wash2','00c9b6')
rd=lambda t:V((-9+t*34,-4.2-t*8.6+1.8*sin(t*3.2),0))     # the road runs away to the right
for side in(-1,1):
 for j in range(46):
  a,b_=rd(j/46),rd((j+1)/46);n_=Z.cross((b_-a).normalized())*side*5.0
  ribbon('Course',[(a+n_*.97+Z*.004,a+n_*1.03+Z*.004),(b_+n_*.97+Z*.004,b_+n_*1.03+Z*.004)],cream if j%2 else coral)
 for j in range(12):
  a=rd(j/11);t=(rd(j/11+.01)-a).normalized();q=a+Z.cross(t)*side*5.4
  cylinder('Bollard',q,q+Z*.85,.10,'Palm bark',.08);cylinder('Cap',q+Z*.62,q+Z*.86,.105,coral if j%2 else mint)
for x,y,h,l in((3,13,9.5,1.5),(13,14,11,-2),(24,14.5,10,-2.5),(-22,12,9,2)):palm(x,y,h,l)
def poses(name,frames):
 with bpy.data.libraries.load(ART+'/surfers/'+name+'.blend') as(a,b):b.objects=a.objects
 for o in b.objects:s.collection.objects.link(o)
 out=[]
 for f in frames:
  s.frame_set(f);dg=bpy.context.evaluated_depsgraph_get();out.append([bpy.data.meshes.new_from_object(o.evaluated_get(dg)) for o in b.objects if o.type=='MESH'])
 for o in b.objects:o.hide_render=True
 return out
kids_=poses('surfer',[1,5,9,13,17]);boss=poses('tower-breaker',[1,8,16])
r_=rng(8);HIT=[]
def actor(p,big=False,tilt=(0,0),yaw=0):
 h=rand(.94,1.06)
 for me in random.choice(boss if big else kids_):
  o=B.new('Surfer',me);s.collection.objects.link(o);o.location=p;o.scale=(h,)*3;o.rotation_euler=(radians(tilt[0]),radians(tilt[1]),radians(yaw-62))
 HIT.append(V(p)+Z*((3.0 if big else 1.75)*h*cos(radians(tilt[0]))))
bigs={(1,2),(3,0),(4,3),(6,1)}
for j in range(9):
 for i in range(4):
  t=.27+j*.072+rand(-.012,.012);a=rd(t);d=(rd(t+.01)-a).normalized();q=a+Z.cross(d)*((i-1.5)*2.25+rand(-.35,.35));big=(j,i) in bigs
  air=0;tl=(rand(-10,10),rand(-7,7))
  if (j*3+i*5)%7==0 and not big:air=rand(.9,2.7);tl=(rand(-60,40),rand(-35,35))
  actor(q+Z*air,big,tl,rand(-22,22))
top_=TP+Z*17.6;cen=TP+Z*21.4
# one strike: a trunk out of the star, limbs to every surfer
def limb(pts,r,name='Strike'):
 start();path(pts,r,1.75,6,taper=.35);o=finish(name,O,None,MATS)
def jagged(a,b,k,j):
 a,b=V(a),V(b);u,v,w=frame(b-a);pts=[a];q=1
 for i in range(1,k):pts.append(a.lerp(b,(i+r_.uniform(-.2,.2))/k)+(u*r_.uniform(.4,1)*q+v*r_.uniform(-.6,.6))*j);q=-q
 return pts+[b]
nodes=[]
hub_=TP+V((9.5,-1.2,15.2));limb(jagged(cen+V((1.6,-.3,-.5)),hub_,6,.75),.34)
for t,h in((.36,9.4),(.52,9.8),(.68,9.2),(.84,8.4)):q=rd(t)+Z*h;limb(jagged(hub_,q,5,.62),.22);nodes.append(q)
for i,h in enumerate(HIT):
 q=min(nodes,key=lambda n:(n-h).length);limb(jagged(q,h,5,.36),.085 if i%3 else .12)
 start();c=h+Z*.05
 for k in range(5):e=V((r_.uniform(-1,1),r_.uniform(-1,1),r_.uniform(-.1,1))).normalized();zap(c,c+e*r_.uniform(.5,1.0),.045,3,.12,r_)
 o=finish('Sparks',O,None,MATS)
for q in nodes[:3]:
 l=B.new('Flash',bpy.data.lights.new('Flash','POINT'));l.data.energy=1500;l.data.color=(.62,.35,1);l.data.shadow_soft_size=1.5;l.location=q-Z*3.5-Y*2;s.collection.objects.link(l)
root.location=(-6.9,-12.6,0);root.rotation_euler.z=radians(58)
shoot('action',(1.6,-37,5.6),(1.6,0,9.9),28.5,False,0)
