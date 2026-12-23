"""Writes whirlpool-tower.blend and .glb with all moves, the two lighter versions, moves.json and parts.json. Called by build.py -- save"""
import bpy,bmesh,os,json
from mathutils import Vector as V
import moves,sys
from tiers import PARTS,visible,legal
D=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
GROUP=lambda n:'Base tower' if n.startswith('GU_') else 'Spin cycle' if n[0]=='C' else 'Plughole' if n[0]=='P' else 'Extras'
def collections(P):
 for n,o in P.items():
  c=bpy.data.collections.get(GROUP(n)) or bpy.data.collections.new(GROUP(n))
  if c.name not in bpy.context.scene.collection.children:bpy.context.scene.collection.children.link(c)
  for q in list(o.users_collection):q.objects.unlink(o)
  c.objects.link(o)
def show(P,a,s):
 on=set(visible(a,s))
 for n,o in P.items():o.hide_viewport=o.hide_render=n not in on
def record(P,data):
 'one action per move, one slot per part, on muted NLA tracks, so the file opens in the pose it was built in'
 for clip,c in data['clips'].items():
  act=bpy.data.actions.new(clip);act.use_fake_user=True;n=round(c['seconds']*data['fps'])+1;fr=[1+i*moves.FPS/data['fps'] for i in range(n)]
  for k,e in c['parts'].items():
   o=P[k];ad=o.animation_data or o.animation_data_create();slot=act.slots.new('OBJECT',k);ad.action=act;ad.action_slot=slot
   ch=[('location',i,[v[i] for v in e['loc']]) for i in range(3)]+[('rotation_quaternion',i,[v[(3,0,1,2)[i]] for v in e['rot']]) for i in range(4)]
   if 'size' in e:ch+=[('scale',i,[v[i] for v in e['size']]) for i in range(3)]
   for path,i,vals in ch:
    if len(vals)==1:vals=vals*2;f=[fr[0],fr[-1]]
    else:f=fr
    fc=act.fcurve_ensure_for_datablock(o,path,index=i);fc.keyframe_points.add(len(vals));fc.keyframe_points.foreach_set('co',[x for p in zip(f,vals) for x in p]);fc.update()
   ad.action=None;t=ad.nla_tracks.new();t.name=clip;s=t.strips.new(clip,1,act);s.action_slot=slot;t.mute=True
def rest(P,R):
 for n,o in P.items():o.location,o.rotation_quaternion,o.scale=R[n]
def lighter(P,ratio,crumbs):
 'the same parts with fewer triangles. Bolts and other crumbs go first'
 for me in {o.data for o in P.values()}:
  t0=sum(len(p.vertices)-2 for p in me.polygons)
  if t0<60:continue
  bm=bmesh.new();bm.from_mesh(me);seen=set();gone=[]
  for v in bm.verts:
   if v in seen:continue
   isl=[v];seen.add(v)
   for w in isl:
    for e in w.link_edges:
     u=e.other_vert(w)
     if u not in seen:seen.add(u);isl.append(u)
   lo=[min(q.co[i] for q in isl) for i in range(3)];hi=[max(q.co[i] for q in isl) for i in range(3)]
   if (V(hi)-V(lo)).length<crumbs:gone+=isl
  if len(gone)<len(bm.verts)*.6:bmesh.ops.delete(bm,geom=gone,context='VERTS')
  bmesh.ops.triangulate(bm,faces=bm.faces);t1=len(bm.faces);bm.to_mesh(me);bm.free()
  o=bpy.data.objects.new('tmp',me);bpy.context.scene.collection.objects.link(o);m=o.modifiers.new('d','DECIMATE');m.ratio=min(1,max(ratio*t0,40)/t1);m.use_collapse_triangulate=True;bpy.context.view_layer.update()
  new=bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get()));bpy.data.objects.remove(o)
  name=me.name
  for q in P.values():
   if q.data is me:q.data=new
  bpy.data.meshes.remove(me);new.name=name
def glb(path,anim):
 for o in bpy.data.objects:o.hide_viewport=False;o.hide_render=False
 kw=dict(export_animations=anim)
 if anim:kw.update(export_animation_mode='NLA_TRACKS',export_force_sampling=False,export_optimize_animation_size=True)
 bpy.ops.export_scene.gltf(filepath=path,export_format='GLB',export_yup=True,export_apply=False,export_image_format='AUTO',use_visible=False,**kw)
def tri(o):return sum(len(p.vertices)-2 for p in o.data.polygons)
def save(P,WM):
 g=dict(sys.modules['__main__'].__dict__);g.update(P=P,WM=WM);R={n:(o.location.copy(),o.rotation_quaternion.copy(),o.scale.copy()) for n,o in P.items()}
 about={n:t for n,_,t in PARTS}
 for n,o in P.items():o['about']=about[n]
 collections(P);data=moves.write(g,D+'/moves.json');record(P,data);rest(P,R)
 mixes=[(a,s) for a in range(7) for s in range(7) if legal(a,s)]
 J=dict(about='When each part is visible: pairs of Spin cycle tier and Plughole tier. An empty list means the game shows it for a moment, see moves.json',when={n:[f'{a}{s}' for a,s in mixes if n in visible(a,s)] for n,_,_ in PARTS})
 T={'full':{n:tri(P[n]) for n in P}}
 tx=bpy.data.texts.new('show_tier.py');tx.write("# Show any tier: set the two numbers and press Run\nSPIN_CYCLE,PLUGHOLE=0,0\nimport bpy,json\nWHEN=json.loads('''"+json.dumps(J['when'])+"''')\nfor n,w in WHEN.items():\n o=bpy.data.objects[n];o.hide_viewport=o.hide_render=f'{SPIN_CYCLE}{PLUGHOLE}' not in w\n")
 glb(D+'/whirlpool-tower.glb',True);rest(P,R);show(P,0,0);bpy.ops.wm.save_as_mainfile(filepath=D+'/whirlpool-tower.blend',compress=True)
 for o in P.values():o.animation_data_clear()
 for a in list(bpy.data.actions):bpy.data.actions.remove(a)
 rest(P,R)
 for i in bpy.data.images:                    # the lighter files share the pictures next to the scripts
  if i.packed_file:i.filepath='//source/'+{'Gurgle_Paint':'Gurgle_Paint.png','Gurgle_ORM':'Gurgle_ORM.png'}[i.name.split('.')[0]];i.unpack(method='REMOVE')
 for k,(ratio,crumbs) in enumerate(((.42,.22),(.48,.55)),1):
  lighter(P,ratio,crumbs);T[f'lod{k}']={n:tri(P[n]) for n in P};show(P,0,0);bpy.ops.wm.save_as_mainfile(filepath=D+f'/whirlpool-tower-lod{k}.blend',compress=True);glb(D+f'/whirlpool-tower-lod{k}.glb',False);show(P,0,0)
 J['triangles']=T;json.dump(J,open(D+'/parts.json','w'),indent=1)
 for k in T:
  t={m:sum(T[k][n] for n in visible(*m)) for m in mixes};m=max(t,key=t.get);print('TRI',k,'base',t[0,0],'heaviest',m,t[m])
