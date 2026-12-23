# Puts posed figures next to each other: show.py <out name> <width in metres> <az> <el> <file coast|desert> item ...   item = kind:clip:frame   kind = look, look+1, look+2, rubber, leader, tough only
import os;exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'kit.py')).read());exec(open(SRC+'/people.py').read());exec(open(SRC+'/moves.py').read())
NAME,WIDE,AZ,EL,WHERE=ARGS[0],float(ARGS[1]),float(ARGS[2]),float(ARGS[3]),ARGS[4];D=bpy.data;S=start(WHERE.capitalize(),'surfers/crowd/surfer-crowd.blend' if WHERE=='coast' else 'surfers/crowd-desert/surfer-desert.blend');made={};out=[];MOVES={**CHAIN,**RUBBER,**LEADER};FEET=D.objects['surfer-kip_LOD3']
bm=bmesh.new();bm.from_mesh(FEET.data);dl=bm.verts.layers.deform.active;gb=FEET.vertex_groups['board'].index;bmesh.ops.delete(bm,geom=[v for v in bm.verts if v[dl].get(gb,0)>.5],context='VERTS');FM=FEET.data.copy();bm.to_mesh(FM);bm.free();FEET=FEET.copy();FEET.data=FM;S.collection.objects.link(FEET)
if any(i.startswith(('rubber','leader')) for i in ARGS[5:]) and WHERE=='desert':print('RESULT bodies come from the coast file only')
def get(k,d):
 if (k,d) not in made:made[k,d]=rubber(d) if k=='rubber' else leader(d) if k=='leader' else tough(int(k[5]),k[6:] or None,WHERE,d);print('RESULT',k,d,tris(made[k,d]))
 return made[k,d]
def pose_clip(c,f):
 if c in MOVES:MOVES[c][1](ARM,f);upd();return bpy.context.evaluated_depsgraph_get()
 for p in ARM.pose.bones:p.matrix_basis=I4.copy()
 a=D.actions[c];ARM.animation_data.use_nla=False;ARM.animation_data.action=a;ARM.animation_data.action_slot=a.slots[0];S.frame_set(f);bpy.context.view_layer.update();return bpy.context.evaluated_depsgraph_get()
CB=None
def chest_on(M,f):
 # the loot chest on the leader's back, from its own file
 global CB
 if CB is None:
  with D.libraries.load(ROOT+'/leader-chest.blend') as (a,b):b.objects=[n for n in a.objects if n in('LootBox_Rig','Chest_LOD0')]
  CB={o.name.split('.')[0]:o for o in b.objects};[S.collection.objects.link(o) for o in CB.values()]
 r=CB['LootBox_Rig'];[setattr(t,'mute',t.name!='Chest_Ride') for t in r.animation_data.nla_tracks];o=CB['Chest_LOD0'];o.hide_viewport=False;o.hide_set(False);keep=S.frame_current
 a=ARM.animation_data.action;ARM.animation_data.action=None;B_={p.name:p.matrix_basis.copy() for p in ARM.pose.bones};S.frame_set(CHF);[setattr(p,'matrix_basis',B_[p.name]) for p in ARM.pose.bones];upd();m=D.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get()));c=ARM.pose.bones['chest'];m.transform(M@c.matrix@c.bone.matrix_local.inverted()@Matrix.Translation(CH['at']));ARM.animation_data.action=a;return m
CHF=57
L=ARGS[5:]
for i,q in enumerate(L):
 k,c,f=q.split(':')[:3];d=int(q.split(':')[3]) if q.count(':')>2 else 0;who,_,st=k.partition('+');obs=[get(who,d)] if who in('rubber','leader') else [D.objects['surfer-%s_LOD%d'%(who,d)]]
 if st:obs.append(get('tough'+st+(who if st=='2' else ''),d))
 for o in obs:o.hide_viewport=False;o.hide_set(False);o.hide_render=False
 dg=pose_clip(c,int(f));x=(i-(len(L)-1)/2)*WIDE/len(L);M=T((x,0,0),(0,0,-AZ))
 for o in obs:m=D.meshes.new_from_object(o.evaluated_get(dg));m.transform(M@o.matrix_world);out.append(m)
 if who=='leader':out.append(chest_on(M,int(f)))
for o in list(D.objects):o.hide_render=True
collection('show');S.world=D.worlds.new('w');studio()
for m in out:COL.objects.link(D.objects.new('v',m))
if NAME.startswith('icon_'):
 # a sticker: no floor, clear background, everything in the frame
 P=[v.co for m in out for v in m.vertices];a=radians(EL);h=lambda p:(p.x,p.z*cos(a)-p.y*sin(a)*-1*1.0);S.render.film_transparent=True;S.render.image_settings.color_mode='RGBA';c=D.cameras.new('c');c.type='ORTHO';o=D.objects.new('c',c);COL.objects.link(o);S.camera=o;o.rotation_euler=(pi/2-a,0,0);R3=o.rotation_euler.to_matrix().transposed();L_=[R3@p for p in P];lo=[min(p[i] for p in L_) for i in(0,1,2)];hi=[max(p[i] for p in L_) for i in(0,1,2)];c.ortho_scale=max(hi[0]-lo[0],hi[1]-lo[1])*1.04;c.clip_end=400;o.location=R3.transposed()@V(((lo[0]+hi[0])/2,(lo[1]+hi[1])/2,hi[2]+20));S.render.resolution_x=S.render.resolution_y=640;bpy.ops.wm.save_as_mainfile(filepath=WORK+'/scene_%s.blend'%NAME,compress=False);sys.exit(0)
g=D.meshes.new('floor');g.from_pydata([(-200,-200,0),(200,-200,0),(200,200,0),(-200,200,0)],[],[(0,1,2,3)]);m=D.materials.new('sand');m.use_nodes=True;m.node_tree.nodes['Principled BSDF'].inputs[0].default_value=(.62,.42,.24,1) if WHERE=='coast' else (.52,.17,.06,1);g.materials.append(m);COL.objects.link(D.objects.new('floor',g))
c=D.cameras.new('c');o=D.objects.new('c',c);COL.objects.link(o);S.camera=o;c.lens=70;c.clip_end=500;e=radians(EL);r=WIDE/36*70*1.04;o.location=V((0,-cos(e)*r,1.52+sin(e)*r));o.rotation_euler=(pi/2-e,0,0);S.render.resolution_x=1600;S.render.resolution_y=int(1600*min(.75,4.1/WIDE));bpy.ops.wm.save_as_mainfile(filepath=WORK+'/scene_%s.blend'%NAME,compress=False)
