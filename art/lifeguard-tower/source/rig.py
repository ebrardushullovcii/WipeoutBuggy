"""The lifeguards with skeleton, weights, four distances and all moves, all three in one file.   sh run.sh "whistler rig" rig.py
Writes ../lifeguards.blend. The GLBs come from export.py."""
import sys,os;os.environ['ONLY']='none'
exec(compile(open('build.py').read(),'build.py','exec'))
import json
DEEP={};PREFIX={'guard':'Lifeguard','muscle':'Muscle','hunk':'Hunk'};FACTS={};scn=bpy.context.scene
def lift_belly(o,d):
 "the simplified body would poke through the pale belly patch, so the patch moves out a little"
 uv=o.data.uv_layers[0].data;c,r=belly%GRID,GRID-1-belly//GRID;V_=set()
 for p in o.data.polygons:
  if all(c<=uv[l].uv.x*GRID<=c+1 and r<=uv[l].uv.y*GRID<=r+1 for l in p.loop_indices):V_|=set(p.vertices)
 for i in V_:o.data.vertices[i].co.y-=d
def one(KIND):
 global rig,solid
 BIG=KIND!='guard';PRE=PREFIX[KIND]
 start();guard(KIND,cap='both',flt=not BIG,fine=.80);W=weights(list(G.vs),bones(KIND),0);J=bones(KIND);h=GK[KIND]['h']
 # skeleton: every bone points up, so its axes are the character's own axes
 arm_=bpy.data.armatures.new(PRE+'_Rig');rig=bpy.data.objects.new(PRE,arm_);scn.collection.objects.link(rig);bpy.context.view_layer.objects.active=rig;rig.select_set(True);bpy.ops.object.mode_set(mode='EDIT')
 for n in['root']+ORDER:b=arm_.edit_bones.new(n);b.head=J[n];b.tail=J[n]+Z*(.16 if n!='root' else .3)*h;b.parent=arm_.edit_bones[PARENT[n]] if n!='root' else None;b.use_connect=False
 bpy.ops.object.mode_set(mode='OBJECT');arm_.display_type='STICK'
 # meshes: the body, and pieces that can be switched
 VS,FS,UV,SM,MI=list(G.vs),list(G.fs),list(G.uvs),list(G.sm),list(G.mi);loops=[];k=0
 for f in FS:loops.append((k,k+len(f)));k+=len(f)
 own={};[own.update({i:n for i in range(a,b)}) for n,R in PIECES.items() for _,_,a,b in R]
 def mesh(name,faces):
  vs=sorted({v for f in faces for v in FS[f]});new={v:i for i,v in enumerate(vs)};me=bpy.data.meshes.new(name);me.from_pydata([VS[v] for v in vs],[],[[new[v] for v in FS[f]] for f in faces]);used=sorted({MI[f] for f in faces})
  for q in used:me.materials.append(MATS[q])
  me.polygons.foreach_set('use_smooth',[SM[f] for f in faces]);me.polygons.foreach_set('material_index',[used.index(MI[f]) for f in faces]);uv=me.uv_layers.new(name='UVMap');uv.data.foreach_set('uv',[c for f in faces for i in range(*loops[f]) for c in UV[i]]);me.update();me.set_sharp_from_angle(angle=radians(55))
  o=bpy.data.objects.new(name,me);scn.collection.objects.link(o);g={n:o.vertex_groups.new(name=n) for n in ORDER}
  for v in vs:
   for n,w in W[v]:g[n].add([new[v]],w,'REPLACE')
  return o
 def finish_(o):
  o.parent=rig;m=o.modifiers.new('Armature','ARMATURE');m.object=rig
  for v in o.data.vertices:                                    # at most four bones, adding up to one
   g=sorted([(q.weight,q.group) for q in v.groups if q.weight>.004],reverse=True)[:4];s=sum(w for w,_ in g) or 1;gone=[q.group for q in v.groups]
   for i in gone:o.vertex_groups[i].remove([v.index])
   for w,i in g:o.vertex_groups[i].add([v.index],w/s,'REPLACE')
 OUT={}
 for piece_ in['Body']+sorted(PIECES):
  fs=[f for f in range(len(FS)) if own.get(f,'Body')==piece_];full=mesh(PRE+'_'+piece_+'_LOD0',fs);n0=tris(full)
  for lod,ratio in enumerate((1.,.40,.135,.045)):
   if piece_!='Body' and lod==3:continue
   o=full if not lod else full.copy()
   if lod:
    o.data=full.data.copy();o.name=o.data.name=PRE+'_%s_LOD%d'%(piece_,lod);scn.collection.objects.link(o);lift_belly(o,(.014,.030,.050)[lod-1]*h);m=o.modifiers.new('d','DECIMATE');m.ratio=max(ratio,min(1,60/n0));m.use_collapse_triangulate=True;bpy.context.view_layer.objects.active=o;bpy.ops.object.select_all(action='DESELECT');o.select_set(True);bpy.ops.object.modifier_apply(modifier='d')
   OUT[(piece_,lod)]=o
 for o in OUT.values():finish_(o)
 # moves. Whatever would sink into the ground is lifted onto it
 for p in rig.pose.bones:p.rotation_mode='QUATERNION'
 B0={n:rig.data.bones[n].matrix_local.copy() for n in['root']+ORDER};rig.animation_data_create();scn.render.fps=FPS;hang={i for a_,b_,n_ in TAGS if n_=='chest' for i in range(a_,b_)};solid=[(V(p),w) for i,(p,w) in enumerate(zip(VS,W)) if i not in hang][::3];info={}                 # the whistle may dangle into the sand
 for clip,(N,loop) in clips_of(KIND).items():
  act=bpy.data.actions.new(PRE+'_'+clip);act.use_fake_user=True;rig.animation_data.action=act;last={}
  for t in range(N+1):
   A=move(KIND,clip,t%N if loop else t);low=min(sum((A[b]@p).z*w for b,w in ww) for p,ww in solid);up_=max(0,-low) if clip!='Hold' and clip not in PAIRED and clip not in('CarryRun','ArmfulRun') else 0;DEEP[(KIND,clip)]=min(DEEP.get((KIND,clip),0),low/h) if clip in PAIRED or clip in('CarryRun','ArmfulRun') else 0
   M={n:(Matrix.Translation((0,0,up_)) if n!='root' else Matrix.Identity(4))@A[n]@B0[n] for n in['root']+ORDER}
   for n in['root']+ORDER:
    pb=rig.pose.bones[n];par=PARENT.get(n);L=(B0[par].inverted()@B0[n]).inverted()@(M[par].inverted()@M[n]) if par else B0[n].inverted()@M[n];l,q,_=L.decompose()
    if n in last and q.dot(last[n])<0:q=-q
    last[n]=q.copy();pb.location=l;pb.rotation_quaternion=q;pb.keyframe_insert('location',frame=t+1);pb.keyframe_insert('rotation_quaternion',frame=t+1)
  info[clip]=dict(frames=N,loop=loop)
  for c in act.layers[0].strips[0].channelbags[0].fcurves:
   for k_ in c.keyframe_points:k_.interpolation='LINEAR'
 rig.animation_data.action=bpy.data.actions[PRE+'_Run'];c=bpy.data.collections.new(PRE);scn.collection.children.link(c)
 for o in[rig]+list(OUT.values()):scn.collection.objects.unlink(o);c.objects.link(o)
 for (p,l),o in OUT.items():o.hide_viewport=o.hide_render=l>0 or p=='Cap'
 FACTS[PRE]=dict(height=round(max(v.z for v in VS),2),size=h,triangles={'%s_LOD%d'%k:tris(o) for k,o in OUT.items()},moves={k:dict(v,seconds=round(v['frames']/FPS,2)) for k,v in info.items()},bones=len(ORDER)+1);print('OUT',PRE,FACTS[PRE]['triangles'])
for k_ in PREFIX:one(k_)
scn.frame_start=1;scn.frame_end=72;bpy.data.objects['Muscle'].location.x=4;bpy.data.objects['Hunk'].location.x=11
os.makedirs('work',exist_ok=True);json.dump(FACTS,open('work/lifeguards.json','w'),indent=1)
for i in bpy.data.images:
 if i.packed_file:
  i.filepath=i.filepath_raw='//'+i.name
  for q in i.packed_files:q.filepath='//'+i.name
for sc in bpy.data.screens:
 for a in sc.areas:
  if a.type=='VIEW_3D':v=a.spaces.active;v.shading.type='MATERIAL';v.region_3d.view_distance=12;v.region_3d.view_location=Z*2+X*2;v.region_3d.view_rotation=V((-3,-9,2)).to_track_quat('Z','Y')
bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=D+'/lifeguards.blend',compress=True);print('OUT saved, deepest foot in the carrying moves, share of his size:',{k[0]+' '+k[1]:round(v,3) for k,v in DEEP.items() if v<-.01})
