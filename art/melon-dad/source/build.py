# Writes the finished files: build.py dad|melons coast|desert|dam   -> ../melon-dad-<where>.blend or ../melons-<where>.blend, and a .glb of the same to check it with
import os,sys;exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'base.py')).read())
PART=next(a for a in sys.argv if a in('dad','melons'));where=next(a for a in sys.argv if a in('coast','desert','dam'));D=bpy.data;S=start(where.capitalize(),'surfers/crowd/surfer-crowd.blend');WHERE=where.capitalize()
exec(open(SRC+'/steps.py').read());exec(open(SRC+'/melons.py').read());NAME={'dad':'melon-dad-','melons':'melons-'}[PART]+where
def write(arm,name,rows):
 # one matrix_basis per bone and frame, as keys
 if not arm.animation_data:arm.animation_data_create()
 arm.animation_data.use_nla=False;arm.animation_data.action=None;a=D.actions.new(name);a.use_fake_user=True;arm.animation_data.action=a;last={}
 for f,r in enumerate(rows,1):
  for p in arm.pose.bones:
   l,q,s=r[p.name].decompose();q0=last.get(p.name);q=-q if q0 and q0.dot(q)<0 else q;last[p.name]=q;p.location,p.rotation_quaternion,p.scale=l,q,s
   for c in('location','rotation_quaternion','scale'):p.keyframe_insert(c,frame=f,group=p.name)
def record(arm,fn,n):
 r=[]
 for f in range(1,n+1):fn(f);upd();r.append({p.name:p.matrix_basis.copy() for p in arm.pose.bones})
 return r
h_=basket(0);h_.name=h_.data.name='basket_LOD_helper'      # d_down_ keeps this one on the ground
if PART=='dad':
 bake(ARM,DAD);new=[f(d) for f in(dad,basket,pile,melon_hand) for d in range(4)]+[wink(d) for d in range(3)]+[f(d,n+'_chest','chest') for f,n in((basket,'basket'),(pile,'basket_melons')) for d in range(4)];rigs=[ARM];keep=set(DAD)
 h=ARM.data.bones['hand.R'].matrix_local
 for f in(LEAVES-3,LEAVES-2,LEAVES-1):
  for p in ARM.pose.bones:p.matrix_basis=I4.copy()
  DAD['Dad_Throw'][1](ARM,f);upd();c=ARM.pose.bones['hand.R'].matrix@h.inverted()@held_at();print('RESULT melon in the hand on frame',f,[round(x,3) for x in c],'at 1.1 times the size',[round(x*1.1,3) for x in c])
else:
 base(ARM,'Run',1);ARM.animation_data.use_nla=False;ARM.animation_data.action=None;wedge_points();sr,fr=splat_rig(),fall_rig();N_FALL=DAD['Dad_Down'][0];way=simulate(ARM,N_FALL)
 write(sr,'Splat',record(sr,lambda f:d_splat(sr,f),SPLAT_N));write(fr,'Melons_Fall',record(fr,lambda f:d_fall(fr,f,way),N_FALL));new=[fly(d) for d in range(4)]+[splat(d,sr) for d in range(3)]+[fall(d,fr) for d in range(3)];rigs=[sr,fr];keep={'Splat','Melons_Fall'}
 print('RESULT the last one lies at',[round(x,3) for x in way[BURST-1][LAST].translation],'farthest',round(max(hypot(m.translation.x,m.translation.y) for m in way[-1]),2),'m')
for a in list(D.actions):
 if a.name not in keep:D.actions.remove(a)
for o in list(D.objects):
 if o not in rigs and o not in new:D.objects.remove(o)
for o in new+rigs:
 o.hide_viewport=False;o.hide_set(False);o.hide_render=False
 for c in list(o.users_collection):c.objects.unlink(o)
 S.collection.objects.link(o)
for o in new:
 o.data.name=o.name
 for v in o.data.vertices:      # four bones at most, adding up to one
  g=sorted(((a.weight,a.group) for a in v.groups if a.weight>0),reverse=True);t=sum(w for w,_ in g[:4]) or 1
  if len(g)>4 or g and abs(t-1)>1e-4:
   for w,i in g[4:]:o.vertex_groups[i].remove([v.index])
   for w,i in g[:4]:o.vertex_groups[i].add([v.index],w/t,'REPLACE')
 print('RESULT',o.name,tris(o),'size',[round(x,2) for x in o.dimensions])
for c in list(D.collections):D.collections.remove(c)
if PART=='dad':ARM.name=ARM.data.name='surfer-crowd'
for r in rigs:
 r.animation_data.action=None
 for t in list(r.animation_data.nla_tracks):r.animation_data.nla_tracks.remove(t)
 for p in r.pose.bones:p.matrix_basis=I4.copy()
S.frame_start=1;S.frame_end=60;S.frame_set(1);D.orphans_purge(do_recursive=True);bpy.ops.file.pack_all()
for i in D.images:
 if i.packed_file:
  i.filepath_raw='//source/maps/'+i.name
  for q in i.packed_files:q.filepath=i.filepath_raw
for o in new:o.hide_render=not o.name.endswith('LOD0') or '_chest' in o.name
bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=ROOT+'/%s.blend'%NAME,compress=True)
G=dict(use_selection=True,export_format='GLB',export_skins=True,export_animation_mode='ACTIONS',export_frame_range=False,export_force_sampling=True,export_rest_position_armature=True,export_optimize_animation_size=False,export_anim_slide_to_zero=True,export_influence_nb=4)
for r in rigs:
 # one .glb per skeleton, or every skeleton gets every clip
 mine=[o for o in new if o.parent is r];own=DAD if r is ARM else ['Splat'] if r.name.startswith('MelonSplat') else ['Melons_Fall'];rest_=[a for a in D.actions if a.name not in own]
 bpy.ops.object.select_all(action='DESELECT');[o.select_set(True) for o in [r]+mine];bpy.context.view_layer.objects.active=r;r.animation_data.action=D.actions[list(own)[0]];r.animation_data.action_slot=r.animation_data.action.slots[0]
 [setattr(a,'name','x_'+a.name) for a in rest_];bpy.ops.export_scene.gltf(filepath=WORK+'/%s-%s.glb'%(NAME,r.name),export_animations=True,**G);[setattr(a,'name',a.name[2:]) for a in rest_]
print('RESULT saved',NAME,sorted(a.name for a in D.actions),'%.1f MB'%(os.path.getsize(ROOT+'/%s.blend'%NAME)/1e6))
