# check.py <weapon>: opens the .blend, then imports the GLB again, and compares them: triangles, weights, loop seams, sizes, poses, textures
import os,json;exec(open(os.path.dirname(os.path.abspath(__file__))+'/kit.py').read())
exec(open(SRC+'/%s.py'%ARGS[0]).read());bad=[]
def need(c,m):
 if not c:bad.append(m)
def bounds(o):
 bpy.context.view_layer.update();e=o.evaluated_get(bpy.context.evaluated_depsgraph_get());m=e.to_mesh();P=[o.matrix_world@v.co for v in m.vertices];r=[f(p[i] for p in P) for i in range(3) for f in(min,max)];e.to_mesh_clear();return r
bpy.ops.wm.open_mainfile(filepath=ROOT+'/%s.blend'%FILE);s=bpy.context.scene;fps=s.render.fps
for i in bpy.data.images:
 if i.source=='FILE':need(i.packed_file,'not packed '+i.name)
T_={};clips={}
for o in bpy.data.objects:
 if o.type=='ARMATURE':print('RESULT bones',o.name,len(o.data.bones))
 if o.animation_data:
  for t in o.animation_data.nla_tracks:clips.setdefault(t.name,[]).append(o.name)
 if o.type!='MESH' or '_LOD' in o.name:continue
 T_[o.name]=tris(o);need(T_[o.name]<=LIMIT.get(o.name,5000),'%s has %d triangles'%(o.name,T_[o.name]));need(len(o.data.uv_layers)==1,'uv '+o.name)
 for v in o.data.vertices:
  if o.vertex_groups and (abs(sum(g.weight for g in v.groups)-1)>.01 or len(v.groups)>4):need(0,'weights %s %d'%(o.name,v.index));break
mesh=[n for n in T_];want={}
for c in clips:
 play(c);e=int(max(t.strips[0].frame_end for n in clips[c] for t in bpy.data.objects[n].animation_data.nla_tracks if t.name==c));own=[n for n in mesh if any(p.name in clips[c] for p in (lambda o:[o]+(lambda f,x:f(f,x))(lambda f,x:[x.parent]+f(f,x.parent) if x.parent else [],o))(bpy.data.objects[n]))]
 for f in(1,e//2,e):
  s.frame_set(f);want[c,f]={n:bounds(bpy.data.objects[n]) for n in own}
 if c in LOOPS:
  g=max(abs(x-y) for n in own for x,y in zip(want[c,1][n],want[c,e][n]));need(g<.003,'loop %s jumps %.4f'%(c,g))
 print('RESULT clip',c,'frames',e,'moves',own)
bpy.ops.wm.read_factory_settings(use_empty=True);s=bpy.context.scene;s.render.fps=fps;bpy.ops.import_scene.gltf(filepath=ROOT+'/%s.glb'%FILE);O=bpy.data.objects;worst=0
for n in mesh:need(n in O,'missing in GLB '+n)
for n in mesh:need(abs(tris(O[n])-T_[n])<=.02*T_[n]+4,'triangles changed %s %d %d'%(n,T_[n],tris(O[n])))
for (c,f),w in want.items():
 hit=0
 for o in O:
  if o.animation_data:
   for t in o.animation_data.nla_tracks:t.mute=t.name!=c;hit+=t.name==c
   o.animation_data.action=None
 need(hit,'clip lost '+c);s.frame_set(f if min(int(t.strips[0].frame_start) for o in O if o.animation_data for t in o.animation_data.nla_tracks)>=1 else f-1)
 for n,a in w.items():
  g=max(abs(x-y) for x,y in zip(a,bounds(O[n])));worst=max(worst,g);need(g<.02,'pose differs %s %s %d %.3f'%(n,c,f,g))
print('RESULT worst pose difference %.4f m'%worst,'materials',[m.name for m in bpy.data.materials],'images',[(i.name,tuple(i.size)) for i in bpy.data.images if i.size[0]]);print('RESULT total',sum(T_.values()),T_)
for l in(1,2) if os.path.exists(ROOT+'/%s-lod1.glb'%FILE) else ():
 bpy.ops.wm.read_factory_settings(use_empty=True);bpy.ops.import_scene.gltf(filepath=ROOT+'/%s-lod%d.glb'%(FILE,l));M=[o for o in bpy.data.objects if o.type=='MESH' and not o.name.startswith('Icosphere')];need(len(M)==len(mesh),'lod%d has %d of %d pieces'%(l,len(M),len(mesh)));need({t.name for o in bpy.data.objects if o.animation_data for t in o.animation_data.nla_tracks}>=set(clips),'lod%d lost clips'%l);print('RESULT lod%d'%l,sum(tris(o) for o in M),'triangles')
print('RESULT PROBLEMS',bad)
