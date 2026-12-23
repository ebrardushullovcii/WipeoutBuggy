# Loads <name>.blend, then its GLB again, and compares triangles, sizes, weights and every clip at five frames.
import bpy,os,sys
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));SET=sys.argv[-1];bad=[]
def need(c,m):
 if not c:bad.append(m)
def ext(o):
 e=o.evaluated_get(bpy.context.evaluated_depsgraph_get());m=e.to_mesh();r=o.find_armature() or o;w=r.parent.matrix_world.inverted() if r.parent else r.matrix_world.inverted()
 P=[w@o.matrix_world@v.co for v in m.vertices];return [f(p[i] for p in P) for i in range(3) for f in(min,max)]
def ntri(o):o.data.calc_loop_triangles();return len(o.data.loop_triangles)
ONCE=('Appear','Vanish','Boom','Land','Blow','Arrive','Fuse','WalkTheDog','Throw','Drop','BooHoo_Pop','_Pounce','_Appear','_Vanish');s=bpy.context.scene;bpy.ops.wm.open_mainfile(filepath=R+'/%s.blend'%SET);s=bpy.context.scene;REF={};INFO={}
for i in bpy.data.images:
 if i.source=='FILE':need(i.packed_file,'not packed '+i.name)
for o in bpy.data.objects:
 if o.type!='MESH':continue
 INFO[o.name]=(ntri(o),len(o.data.materials));a=o.find_armature();need(len(o.data.uv_layers)==1,'uv layers '+o.name)
 if a:
  bones={b.name for b in a.data.bones};named=[g.name for g in o.vertex_groups]
  for v in o.data.vertices:
   if any(x.weight>.001 and named[x.group] not in bones for x in v.groups):need(False,'%s has weight on a group without a bone: %s'%(o.name,sorted(set(named)-bones)));break
  for v in o.data.vertices:
   g=[x.weight for x in v.groups if x.weight>0]
   if len(g)>4 or abs(sum(g)-1)>.01:need(False,'weights %s %d %s'%(o.name,v.index,g));break
  for t in ([] if '_LOD' in o.name else a.animation_data.nla_tracks):
   for u in a.animation_data.nla_tracks:u.mute=u!=t
   e=int(t.strips[0].frame_end);fr=sorted({1,max(2,e//4),e//2,3*e//4,e});F=[]
   for f in fr:s.frame_set(f);F.append(ext(o))
   seam=max(abs(x-y) for x,y in zip(F[0],F[-1]));once=any(k in t.name for k in ONCE)
   REF[(a.name,o.name,t.name)]=(fr,F);need(seam<.003 or once,'seam %s %.3f'%(t.name,seam))
print('OUT bones',{o.name:len(o.data.bones) for o in bpy.data.objects if o.type=='ARMATURE'})
bpy.ops.wm.read_factory_settings(use_empty=True);s=bpy.context.scene;s.render.fps=30;bpy.ops.import_scene.gltf(filepath=R+'/%s.glb'%SET)
for n,(t,m) in INFO.items():
 if '_LOD' in n:continue
 o=bpy.data.objects.get(n);need(o is not None,'missing '+n)
 if o:need(ntri(o)==t,'%s tris %d -> %d'%(n,t,ntri(o)));need(len(o.data.materials)==m,'materials '+n)
for (a,o,c),(fr,F) in REF.items():
 A=bpy.data.objects[a]
 for t in A.animation_data.nla_tracks:t.mute=t.name!=c
 A.animation_data.action=None;k=next((t for t in A.animation_data.nla_tracks if t.name==c),None);need(k,'no clip '+c)
 if not k:continue
 off=k.strips[0].frame_start-1;w=0
 for f,q in zip(fr,F):s.frame_set(int(round(f+off)));w=max(w,max(abs(x-y) for x,y in zip(q,ext(bpy.data.objects[o]))))
 print('OUT clip',c,'frames',fr[-1],'GLB differs by %.4f m'%w);need(w<.01,'pose %s %.3f'%(c,w))
SK={o.name:sorted(b.name for b in o.data.bones) for o in bpy.data.objects if o.type=='ARMATURE'}
for l in(1,2):   # the lighter files: right triangles, same skeletons, about the same size
 bpy.ops.wm.read_factory_settings(use_empty=True);bpy.ops.import_scene.gltf(filepath=R+'/%s-lod%d.glb'%(SET,l))
 for n,(t,m) in INFO.items():
  if not n.endswith('_LOD%d'%l):continue
  o=bpy.data.objects.get(n);need(o is not None,'missing '+n)
  if o:need(ntri(o)==t,'%s tris %d -> %d'%(n,t,ntri(o)));a=o.find_armature();need(a is None or sorted(b.name for b in a.data.bones)==SK.get(a.name),'skeleton '+n)
print('OUT PROBLEMS',bad)
