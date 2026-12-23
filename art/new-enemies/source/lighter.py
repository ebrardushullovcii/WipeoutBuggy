# Two lighter versions of a mesh for the distance, on the same skeleton with the same clips. From super-weapons/source/package.py
def islands(bm):
 seen=set();out=[]
 for v in bm.verts:
  if v in seen:continue
  st=[v];seen.add(v);g=[]
  while st:
   a=st.pop();g.append(a)
   for e in a.link_edges:
    b=e.other_vert(a)
    if b not in seen:seen.add(b);st.append(b)
  out.append(g)
 return out
def lighter(o,n,share):
 # small loose bits go first, then the rest is thinned. Same skeleton, weights and materials
 want=int(tris(o)*share) if share<1 else int(share);me=o.data.copy();ob=bpy.data.objects.new(o.name.replace('_Mesh','')+'_LOD%d'%n,me);o.users_collection[0].objects.link(ob);ob.parent=o.parent;ob.matrix_local=o.matrix_local.copy()
 dg=[max(o.dimensions)*{0:.012,1:.028}.get(n,.075)][0];bm=bmesh.new();bm.from_mesh(me);gone=[]
 for g in islands(bm):
  d=[max(v.co[k] for v in g)-min(v.co[k] for v in g) for k in range(3)]
  c_=sum((v.co for v in g),V((0,0,0)))/len(g)
  if max(d)<dg:gone+=g
 if len(gone)<len(bm.verts)*.8:bmesh.ops.delete(bm,geom=gone,context='VERTS')
 bm.to_mesh(me);bm.free();bpy.context.view_layer.objects.active=ob;r=want/max(1,tris(ob))
 if r<1:
  # faces and a few signature parts keep more of their points
  gn=[g.name for g in ob.vertex_groups];kp=globals().get('KEEP',())+('eyes','eye_L','eye_R','brow','brows','face','lids','mouth');thin=ob.vertex_groups.new(name='thin')
  for v in me.vertices:
   d_=gn[max((a for a in v.groups if a.group<len(gn)),key=lambda a:a.weight).group] if len(v.groups) else '';thin.add([v.index],.12 if d_ in kp else 1,'REPLACE')
  m=ob.modifiers.new('d','DECIMATE');m.vertex_group='thin';m.ratio=r;m.use_collapse_triangulate=True;bpy.ops.object.modifier_apply(modifier='d');ob.vertex_groups.remove(ob.vertex_groups['thin'])
 bm=bmesh.new();bm.from_mesh(me);bmesh.ops.dissolve_degenerate(bm,dist=1e-4,edges=bm.edges[:]);bmesh.ops.triangulate(bm,faces=bm.faces[:]);bmesh.ops.delete(bm,geom=[f for f in bm.faces if f.calc_area()<1e-7],context='FACES_ONLY');bm.to_mesh(me);bm.free();me.validate(clean_customdata=False)
 for v in me.vertices:   # thinning blends weights, so clean them up: four at most, adding up to one
  g=sorted(((a.weight,a.group) for a in v.groups),reverse=True);k=g[:4];t=sum(w for w,_ in k) or 1
  for w,i in g[4:]:ob.vertex_groups[i].remove([v.index])
  for w,i in k:ob.vertex_groups[i].add([v.index],w/t,'REPLACE')
 me.polygons.foreach_set('use_smooth',[True]*len(me.polygons));me.set_sharp_from_angle(angle=radians(55))
 a=o.find_armature()
 if a:q=ob.modifiers.new('Rig','ARMATURE');q.object=a
 ob.hide_render=True;ob.hide_set(True);return ob
