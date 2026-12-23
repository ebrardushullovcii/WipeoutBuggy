rng=random.Random(494)
sandverts=[];sandfaces=[]
for d in [-1,1]:
 for j in range(210):
  t=rng.uniform(.08,1.2);h=rng.uniform(.13,1.23)
  x=d*(rng.uniform(.92,1.24)+t*rng.uniform(-.07,.96))
  y=1.26+t*rng.uniform(.6,1.8)
  z=.008+max(0,(h*t-.6*t*t))
  center=V((x,y,z));r=rng.uniform(.004,.032)*(1.1-.56*t)
  if j%11==0:r*=2.1
  base=len(sandverts)
  sandverts.extend([center+v*r for v in [X,-X,Y*1.72,-Y*1.72,Z,-Z]])
  for a,b in [(0,2),(2,1),(1,3),(3,0)]:
   sandfaces.extend([(base+a,base+b,base+4),(base+b,base+a,base+5)])
sand=bpy.data.meshes.new('Sand spray');sand.from_pydata(sandverts,[],sandfaces)
spray=bpy.data.objects.new('Spray',sand);sc.collection.objects.link(spray)
for rgb in [(.93,.61,.3,1),(.67,.39,.15,1),(1,.83,.56,1)]:
 m=bpy.data.materials.new('Coquina');m.diffuse_color=rgb;sand.materials.append(m)
for poly in sand.polygons:poly.material_index=poly.index//8%3;poly.use_smooth=True
for dt in [-1,0,1]:
 spray.location=V((0,.17,.027))*dt
 spray.keyframe_insert('location',frame=sc.frame_current+dt)
sc.frame_set(sc.frame_current)
