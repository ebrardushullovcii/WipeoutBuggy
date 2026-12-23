"""Render-only beach launch and boost effects."""
rng=random.Random(771)
rand=rng.uniform
X,Y,Z=V((1,0,0)),V((0,1,0)),V((0,0,1))
chase=view=='chase'
sg=-1 if view=='crumbs' else 1
root.rotation_euler.y=radians((12 if chase else 14)*sg)
root.location.z=.022
cam.rotation_euler.rotate_axis('Z',radians(2 if chase else -5*sg))
s.render.use_motion_blur=True;s.render.motion_blur_shutter=.30 if chase else .34
f=s.frame_current
if chase:
 stage.scale.y=2.65
 s.view_settings.exposure-=.28
 # Only the approved beach and the approved surfer are used as scenery
 sc=scene('../surfers/surfer')
 for o in sc.objects:s.collection.objects.link(o)
 poses=[]
 for j in [1,6,11,16]:
  s.frame_set(j);dg=bpy.context.evaluated_depsgraph_get()
  poses.append([bpy.data.meshes.new_from_object(o.evaluated_get(dg)) for o in sc.objects if o.type=='MESH'])
 for o in sc.objects:o.hide_render=True
 s.frame_set(f)
 spots=[(-2.63,.17),(-1.83,-1.78),(1.8,1.18),(1.72,-1.91),(2.78,-.89),(-2.81,-2.48),(.87,-3.76),(2.5,-3.2),(4.26,-2.41)]
 for j in range(3):
  for i in range(8):
   spots.append((i*1.51-4.47+rand(-.32,.32),-4.82-j*1.41+rand(-.31,.31)))
 for i,(x,y) in enumerate(spots):
  heading=pi+atan2(x*.68,1+abs(y))+.09*sin(4*i)
  z=rand(.78,.99)
  for me in poses[i%4]:
   o=bpy.data.objects.new('Incoming',me);s.collection.objects.link(o)
   o.rotation_euler.z=heading;o.scale=(z,z,z)
   for dt in [-1,0,1]:
    o.location=(x,y+dt*.143,0);o.keyframe_insert('location',frame=f+dt)
 for ob in [bpy.data.objects['Beach'],bpy.data.objects['Tidal flat']]:
  print(ob.name,ob.dimensions[:],ob.location[:])
for dt in [-1,0,1]:
 stage.location=V((.09,.87 if not chase else .52,0))*dt;stage.keyframe_insert('location',frame=f+dt)
 for key in ['FrontWheel','RearWheel']:
  o=bike.objects[key];o.rotation_euler.x=dt*(1.55 if not chase else .86);o.keyframe_insert('rotation_euler',frame=f+dt)
s.frame_set(f)
bpy.context.view_layer.update()
palette=[]
def color(name,rgb,pow=0):
 m=bpy.data.materials.new(name);m.use_nodes=True
 b=m.node_tree.nodes.get('Principled BSDF')
 b.inputs[0].default_value=(*rgb,1)
 if pow:
  tree=m.node_tree
  emission=tree.nodes.new('ShaderNodeEmission')
  emission.inputs[0].default_value=(*rgb,1);emission.inputs[1].default_value=pow
  tree.links.new(emission.outputs[0],tree.nodes.get('Material Output').inputs[0])
 palette.append(m)
for name,rgb,pwr in [('Burnt sugar',(.125,.025,.013),0),('Cherry',(1,.008,.001),1.2),('Fire',(1,.076,.001),2.05),('Amber',(1,.31,.003),3.5),('Plasma',(1,.78,.135),5.7),('Smoke',(.62,.32,.105),0),('Sand',(.89,.62,.32),0),('Shell',(1,.84,.53),0)]:
 color(name,rgb,pwr)
vs=[];fs=[];cs=[]
def stitch(rows,mats):
 n=len(rows[0]);base=len(vs)
 for j,row in enumerate(rows):
  vs.extend(row)
  if j:
   for i in range(n):
    a=base+(j-1)*n+i;b=base+(j-1)*n+(i+1)%n
    fs.append((a,b,b+n,a+n));cs.append(mats[j-1])
def finish(name):
 me=bpy.data.meshes.new(name);me.from_pydata(vs,[],fs);me.update()
 o=bpy.data.objects.new(name,me);s.collection.objects.link(o)
 for m in palette:me.materials.append(m)
 me.polygons.foreach_set('material_index',cs);me.polygons.foreach_set('use_smooth',[True]*len(fs))
 vs.clear();fs.clear();cs.clear()
 return o
def spark(p,v,r,c):
 pts=[p+v*t for t in [-1,0,1]]
 stitch([[q+X*cos(a)*w+Z*sin(a)*w for a in [0,1.57,3.14,4.71]] for q,w in zip(pts,[.0002,r,.0002])],[c,c])
def light(p,size,power):
 l=bpy.data.lights.new('Firelight','POINT');l.color=(1,.12,.008);l.energy=power;l.shadow_soft_size=size
 o=bpy.data.objects.new('Firelight',l);s.collection.objects.link(o);o.location=p
def flame(p,u,r,wobble,core=False):
 a=u.cross(X).normalized();b=u.normalized().cross(a)
 rows=[]
 for t,w,k in [(-.1,.08,0),(.07,.77,.13),(.28,.86,-.18),(.51,.65,-.37),(.68,.44,-.27),(.83,.22,.29),(1,.003,.83)]:
  mid=p+u*t+wobble*(r*k)
  rows.append([mid+(a*cos(x)+b*sin(x))*w*r*rand(.85,1.12)for x in [i*tau/9 for i in range(9)]])
 stitch(rows,[4,4,4,3,3,2] if core else [4,4,3,3,2,1])
for d in [-1,1]:
 u=V((d*.072,1,.326)).normalized()
 start=root.matrix_world@(V((d*.401,.365,.662))+u*.945)
 u=root.matrix_world.to_3x3()@u
 flame(start,u*(.45 if chase else .83),.101,Z*1.23)
 for i in range(9):
  q=X*cos(i*2.4)+Z*sin(i*2.4)
  flame(start+q*.076,u*rand(.23,.67 if chase else .92)+q*rand(.05,.14),rand(.018,.041),q)
 for i in range(53):
  t=rand(.07,1.52)
  spark(start+t*u+V((rand(-.23,.23),0,rand(-.16,.18)))*t,u*rand(.018,.092),rand(.002,.01),rng.choice([2,3,4]))
 light(start+u*.14,.17,18)
for j in range(66):
 t=j/16
 p=V((.156*t*t,.97+t,.008))
 amplitude=.81+.23*sin(j*.62)+.17*sin(j*.27)
 row=[]
 for side in [-1,1]:
  loc=p+X*side*rand(.11,.36)
  flame(loc,Y*rand(.35,.77)+Z*rand(.14,.49)*amplitude,rand(.063,.143),X*rand(-1.2,1.2))
  if rng.random()<.24:flame(loc+side*X*.12,Y*rand(.32,.79)+Z*rand(.28,.82)*amplitude,.106,Z)
  flame(loc+side*X*.12,Y*.39+Z*rand(.07,.31)*amplitude,.068,X*.67,True)
  for i in range(3):
   spark(loc+V((rand(-.21,.21),rand(-.1,.19),rand(.07,.73))),V((.006,rand(.018,.066),.023)),rand(.002,.013),rng.choice([1,2,3]))
 if j%11==0:light(p+Z*.32,.39,58)
 if chase and j%2==0:flame(p+Z*.018,Y*.54+Z*(.11+.1*sin(j*7)),.096,X*.23,True)
flames=finish('Fire trail')
for dt in [-1,0,1]:
 flames.location=(0,dt*.19,dt*.032);flames.keyframe_insert('location',frame=f+dt)
for j in range(46):
 t=j/13
 p=V((.156*t*t,.95+t,.004))
 w=rand(.245,.39)*min(1,.36+j*.14)
 stitch([[p+X*(w*k)+Z*.003+Y*y for k in [-1,1]] for y in [-.064,.1]],[0])
finish('Scorch')
for d in [-1,1]:
 for i in range(260):
  t=rand(.02,1.48)
  p=V(((.177+t*rand(.12,.78))*d,.96+t*rand(.38,1.8),.027+max(0,t*(rand(.08,1.18)-t*.45))))
  r=rand(.004,.029)*(1-.31*t)
  spark(p,Y*r*1.6+Z*.006,r,rng.choice([5,6,7]))
spray=finish('Roost')
for dt in [-1,0,1]:
 spray.location=(0,dt*.18,dt*.045);spray.keyframe_insert('location',frame=f+dt)
s.frame_set(f)
