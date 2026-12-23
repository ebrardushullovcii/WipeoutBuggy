# Builds one super weapon file: package.py <name> -> <name>.blend with the full and two lighter meshes, plus <name>.glb, <name>-lod1.glb and <name>-lod2.glb
import os,sys;D=os.path.dirname(os.path.abspath(__file__));SET=sys.argv[-1];exec(open(D+'/%s.py'%SET.replace('-','_'),encoding='utf8').read())
begin();globals()['build_'+SET.replace('-','_')]();s=bpy.context.scene;s.frame_start=1;s.frame_end=60;s.frame_set(1)
DEL=list(bpy.data.collections);LODS=globals().get('LODS',{})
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
FACE=lambda c:c.y<-.22 and abs(c.x)<.36 and 1.35<c.z<1.95     # the surfer's face, in his own space
ARTS=[REG[k] for k in('eye','eyemad','dropit','walkies','news2') if k in REG]     # eyes and lettering are never thinned
def painted(bm,g,uv,own):
 for f in {f for v in g for f in v.link_faces}:
  if f.material_index in own:continue     # water and fire have a picture of their own
  x=sum(l[uv].uv.x for l in f.loops)/len(f.loops)*4096;y=(1-sum(l[uv].uv.y for l in f.loops)/len(f.loops))*4096
  if any(a<x<a+w and b<y<b+h for a,b,w,h in ARTS):return True
 return False
def lighter(o,n,share):
 # small loose bits go first, then the rest is thinned. Same skeleton, weights and materials
 want=int(tris(o)*share) if share<1 else int(share);me=o.data.copy();ob=bpy.data.objects.new(o.name.replace('_Mesh','')+'_LOD%d'%n,me);o.users_collection[0].objects.link(ob);ob.parent=o.parent;ob.matrix_local=o.matrix_local.copy()
 dg=[max(o.dimensions)*(.028 if n==1 else .075)][0];bm=bmesh.new();bm.from_mesh(me);gone=[];uv=bm.loops.layers.uv[0];mark=bm.verts.layers.int.new('keep');own={i for i,m in enumerate(me.materials) if 'Water' in m.name}
 for g in islands(bm):
  d=[max(v.co[k] for v in g)-min(v.co[k] for v in g) for k in range(3)]
  c_=sum((v.co for v in g),V((0,0,0)))/len(g)
  art=painted(bm,g,uv,own)
  if art:
   for v in g:v[mark]=1
  if max(d)<dg and not art and not('Kid' in o.name and FACE(c_)):gone+=g
 if len(gone)<len(bm.verts)*.8:bmesh.ops.delete(bm,geom=gone,context='VERTS')
 bm.to_mesh(me);bm.free();bpy.context.view_layer.objects.active=ob;r=want/max(1,tris(ob))
 if r<1:
  # faces and a few signature parts keep more of their points
  gn=[g.name for g in ob.vertex_groups];kp=globals().get('KEEP',())+('eyes','eye_L','eye_R','brow','brows','face','lids','mouth');thin=ob.vertex_groups.new(name='thin');kept=[a.value for a in me.attributes['keep'].data]
  for v in me.vertices:
   d_=gn[max((a for a in v.groups if a.group<len(gn)),key=lambda a:a.weight).group] if len(v.groups) else '';thin.add([v.index],0 if kept[v.index] else .12 if d_ in kp or (d_=='head' and FACE(v.co)) else 1,'REPLACE')
  m=ob.modifiers.new('d','DECIMATE');m.vertex_group='thin';m.ratio=r;m.use_collapse_triangulate=True;bpy.ops.object.modifier_apply(modifier='d');ob.vertex_groups.remove(ob.vertex_groups['thin'])
 me.attributes.remove(me.attributes['keep']);bm=bmesh.new();bm.from_mesh(me);bmesh.ops.dissolve_degenerate(bm,dist=1e-4,edges=bm.edges[:]);bmesh.ops.triangulate(bm,faces=bm.faces[:]);bmesh.ops.delete(bm,geom=[f for f in bm.faces if f.calc_area()<1e-7],context='FACES_ONLY');bm.to_mesh(me);bm.free();me.validate(clean_customdata=False)
 for v in me.vertices:   # thinning blends weights, so clean them up: four at most, adding up to one
  g=sorted(((a.weight,a.group) for a in v.groups),reverse=True);k=g[:4];t=sum(w for w,_ in k) or 1
  for w,i in g[4:]:ob.vertex_groups[i].remove([v.index])
  for w,i in k:ob.vertex_groups[i].add([v.index],w/t,'REPLACE')
 me.polygons.foreach_set('use_smooth',[True]*len(me.polygons));me.set_sharp_from_angle(angle=radians(55))
 a=o.find_armature()
 if a:q=ob.modifiers.new('Rig','ARMATURE');q.object=a
 ob.hide_render=True;ob.hide_set(True);return ob
full=[o for c in DEL for o in c.objects if o.type=='MESH']
for o in full:   # points without a face
 bm=bmesh.new();bm.from_mesh(o.data);bmesh.ops.delete(bm,geom=[v for v in bm.verts if not v.link_faces],context='VERTS');bm.to_mesh(o.data);bm.free()
low={1:[],2:[]}
for o in full:
 for n,sh in((1,LODS.get(o.name,(.32,.09))[0]),(2,LODS.get(o.name,(.32,.09))[1])):low[n].append(lighter(o,n,sh))
for a in bpy.data.actions:a.use_fake_user=True
collection('Studio (not exported)')
def lite(n,r,e,c):l=bpy.data.lights.new(n,'SUN');l.energy=e;l.color=c;l.angle=.2;o=bpy.data.objects.new(n,l);COL.objects.link(o);o.rotation_euler=[radians(a) for a in r]
lite('Key',(46,0,-34),3.6,(1,.94,.84));lite('Rim',(-60,0,20),2,(.8,.95,1));s.world.use_nodes=True;w=s.world.node_tree.nodes['Background'];w.inputs[0].default_value=(.6,.78,1,1);w.inputs[1].default_value=.6
s.view_settings.view_transform='AgX';s.view_settings.look='AgX - Medium High Contrast'
for m in list(bpy.data.materials):
 if not m.users:bpy.data.materials.remove(m)
bpy.ops.outliner.orphans_purge(do_recursive=True)
for o,a,b in zip(full,low[1],low[2]):print('OUT',o.name,'|',tris(o),'|',tris(a),'|',tris(b),'|',len(o.find_armature().data.bones) if o.find_armature() else 0,'bones |',[round(x,2) for x in o.dimensions],[m.name for m in o.data.materials],flush=True)
bpy.ops.file.pack_all();TD={'__name__':'tidy','__file__':'x'};exec(open(os.path.join(ROOT,'source','tidy.py'),encoding='utf8').read(),TD);TD['tidy_save'](ROOT+'/%s.blend'%SET)
for o in list(bpy.data.objects)+list(bpy.data.shape_keys):
 if o.animation_data:
  for t in o.animation_data.nla_tracks:t.mute=False
def export(name,meshes,clips):
 for o in low[1]+low[2]:o.hide_set(False)
 bpy.ops.object.select_all(action='DESELECT')
 for c in DEL:
  for o in c.objects:
   if o.type!='MESH' or o in meshes:o.select_set(True)
 bpy.ops.export_scene.gltf(filepath=ROOT+'/%s.glb'%name,export_format='GLB',use_selection=True,export_yup=True,export_animations=clips,export_animation_mode='NLA_TRACKS',export_force_sampling=True,export_morph=True,export_morph_normal=False,export_apply=False,export_extras=True,export_image_format='AUTO')
export(SET,full,True);export(SET+'-lod1',low[1],False);export(SET+'-lod2',low[2],False)
print('OUT saved',SET)
