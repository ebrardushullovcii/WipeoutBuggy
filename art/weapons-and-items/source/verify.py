# Reopens the delivered files and checks them: budgets, packed textures, weights, UVs, loop seams, GLB clips and scale.
import bpy,os,json,sys;R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));SET=os.getenv('SET','weapons');bad=[]
def need(c,m):
 if not c:bad.append(m)
bpy.ops.wm.open_mainfile(filepath=R+'/%s.blend'%SET);s=bpy.context.scene
for i in bpy.data.images:
 if i.source=='FILE':need(i.packed_file,'not packed '+i.name)
LIM={'XP_Small':500,'Shark_Mesh':3000,'Duck':3000,'Coconut_Bomb':3000,'BeachBall_Ball':3000,'Boomerang':3000,'WaterBalloon_Mesh':3000}
dim={}
for o in bpy.data.objects:
 if o.type!='MESH':continue
 o.data.calc_loop_triangles();n=len(o.data.loop_triangles);need(n<=LIM.get(o.name,10000),'%s %d tris'%(o.name,n));need(len(o.data.uv_layers)==1,'uv '+o.name);need(all(abs(k-1)<1e-4 for k in o.scale) or o.animation_data,'scale '+o.name);need(all(p.area>1e-10 for p in o.data.polygons),'zero-area face '+o.name)
 dim[o.name]=[round(x,3) for x in o.dimensions]
 if o.vertex_groups:
  for v in o.data.vertices:
   w=sum(g.weight for g in v.groups)
   if abs(w-1)>.01 or len(v.groups)>4:need(False,'weights %s %d %.2f'%(o.name,v.index,w));break
seams={}
for o in list(bpy.data.objects):
 if not o.animation_data:continue
 for t in o.animation_data.nla_tracks:
  if any(k in t.name for k in('Bite','Open','Grab')) and 'Hold' not in t.name:continue
  for u in o.animation_data.nla_tracks:u.mute=u!=t
  e=int(t.strips[0].frame_end);snap=[]
  for f in(1,e):
   s.frame_set(f);bpy.context.view_layer.update();M=[o.matrix_world@p.matrix for p in o.pose.bones] if o.type=='ARMATURE' else [o.matrix_world.copy()];snap.append(M)
  g=max(max(abs(a[i][j]-b[i][j]) for i in range(4) for j in range(4)) for a,b in zip(*snap));seams[t.name+' '+o.name]=round(g,5);need(g<.002,'loop seam %s %s %.4f'%(t.name,o.name,g))
CHECK=[('Shark','Shark_Mesh','Shark_Bite',11)] if SET=='weapons' else [('LootBox_Rig','LootBox_Mesh','Loot_Open',45),('LootBox_Rig','LootBox_Bubbles','Loot_Open_Hold',9),('Seagull','Seagull_Mesh','Gull_Grab',12)]
def ext(rig,mesh):
 bpy.context.view_layer.update();o=bpy.data.objects[mesh];e=o.evaluated_get(bpy.context.evaluated_depsgraph_get());m=e.to_mesh();P=[bpy.data.objects[rig].matrix_world.inverted()@o.matrix_world@v.co for v in m.vertices];return [f(p[i] for p in P) for i in range(3) for f in(min,max)]
A=[]
for r,m,c,f in CHECK:
 for t in bpy.data.objects[r].animation_data.nla_tracks:t.mute=t.name!=c
 s.frame_set(f);A.append(ext(r,m))
bpy.ops.wm.read_factory_settings(use_empty=True);bpy.context.scene.render.fps=24;bpy.ops.import_scene.gltf(filepath=R+'/%s.glb'%SET)
me={o.name:o for o in bpy.data.objects if o.type=='MESH'}
for n in dim:
 if n.startswith('FX_'):need(n not in me,'icon model leaked '+n);continue
 need(n in me,'missing in glb '+n)
 if n in me and not me[n].vertex_groups and n not in('Boomerang','XP_Large_Orbit','XP_Large_Star','XP_Small','ItemBox_Question','ItemBox_Corner'):
  d=[round(x,3) for x in me[n].dimensions];need(all(abs(a-b)<.02 for a,b in zip(sorted(d),sorted(dim[n]))),'size %s %s %s'%(n,d,dim[n]))
for (r,m,c,f),a in zip(CHECK,A):
 o=bpy.data.objects[r];ad=o.animation_data
 for t in ad.nla_tracks:t.mute=True
 ac=next(x for x in bpy.data.actions if x.name.startswith(c) and (x.name==c or 'Hold' not in x.name));ad.action=ac;ad.action_slot=ac.slots[0];k0=ac.frame_range[0];bpy.context.scene.frame_set(int(k0+f-1));q=ext(r,m);e=max(abs(x-y) for x,y in zip(a,q));print('RESULT',SET,'pose match',c,m,round(e,4),'m');need(e<.01,'glb pose differs %s %.3f'%(c,e))
import struct
raw=open(R+'/%s.glb'%SET,'rb').read();n=struct.unpack('<I',raw[12:16])[0];J=json.loads(raw[20:20+n]);print('RESULT',SET,'materials',[(m['name'],'orm' if 'metallicRoughnessTexture' in m['pbrMetallicRoughness'] else '-',m.get('alphaMode','OPAQUE')) for m in J['materials']]);print('RESULT',SET,'clips',sorted({a.name for a in bpy.data.actions})[:40]);print('RESULT',SET,'seams',seams);print('RESULT',SET,'images',[(i.name,tuple(i.size)) for i in bpy.data.images]);print('RESULT',SET,'PROBLEMS',bad)
