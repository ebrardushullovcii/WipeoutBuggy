def poses(name,frames):
 objs=loadasset('surfers/'+name);poses=[]
 for frame in frames:
  s.frame_set(frame)
  dg=bpy.context.evaluated_depsgraph_get()
  poses.append([data.meshes.new_from_object(o.evaluated_get(dg)) for o in objs if o.type=='MESH'])
 for o in objs:data.objects.remove(o,do_unlink=True)
 return poses
kids=poses('surfer',[1,4,7,10,13,16,19]);boss=poses('tower-breaker',[1,6,12,18,24])
ran.seed(19)
for j in range(10):
 for k in range(4):
  a=-43.3+(k-1.5)*2.54+rand(-.45,.43)+max(0,(-j+4)*.46)
  v=-55.6-j*2.72+rand(-.72,.76)
  big=(j,k) in [(1,1),(2,3),(4,0),(6,2),(8,1)]
  rot=pi+rand(-.31,.17)-.09;size=rand(.96,1.05)
  meshes=pick(boss if big else kids)
  lowpts=[pt.co for me in meshes for pt in me.vertices if pt.co.z<.42]
  lev=max([height(a+size*(x*cos(rot)-y*sin(rot)),v+size*(x*sin(rot)+y*cos(rot)))-size*z for x,y,z in lowpts],default=height(a,v))
  for me in meshes:obj("Breaker" if big else "Rider",me,actor,(a,v,lev-.027),rot,size)
