# Writes the finished files: build.py coast | desert | dam   -> ../lullaby-<look>.blend and .glb,   build.py sleep   -> ../sleep.blend and .glb and ../nightcap-places.json
import os,json;exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'kit.py')).read());WHO=ARGS[0];D=bpy.data
def finish(name,rigs,new,frames):
 for o in list(D.objects):
  if o not in rigs and o not in new:D.objects.remove(o)
 S=bpy.context.scene
 for o in rigs+new:
  o.hide_viewport=False;o.hide_set(False)
  for c in list(o.users_collection):c.objects.unlink(o)
  S.collection.objects.link(o)
 for c in list(D.collections):D.collections.remove(c)
 for a in rigs:
  a.animation_data.action=None
  for t in list(a.animation_data.nla_tracks):a.animation_data.nla_tracks.remove(t)
  rest(a)
 for o in new:w=max(len([g for g in v.groups if g.weight>.0005]) for v in o.data.vertices);bpy.context.view_layer.update();print('RESULT',o.name,tris(o),'most bones',w,'size',[round(x,2) for x in o.dimensions]);o.hide_render=not o.name.endswith('LOD0')
 S.render.fps=30;S.frame_start=1;S.frame_end=frames;S.frame_set(1);D.orphans_purge(do_recursive=True);bpy.ops.file.pack_all();bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=ROOT+'/%s.blend'%name,compress=True)
 if len(rigs)>1:
  # the .glb of a file with two skeletons only gets the clips that hang on them
  for r in rigs:
   for c in list(D.actions):
    if c.name.lower().startswith(r.name[:3].replace('nig','cap')):t=r.animation_data.nla_tracks.new();t.name=c.name;t.strips.new(c.name,1,c).action_slot=c.slots[0];t.mute=True
 bpy.ops.object.select_all(action='DESELECT');[o.select_set(True) for o in rigs+new];bpy.context.view_layer.objects.active=rigs[0]
 bpy.ops.export_scene.gltf(filepath=ROOT+'/%s.glb'%name,use_selection=True,export_format='GLB',export_animations=True,export_skins=True,export_animation_mode='ACTIONS',export_frame_range=False,export_force_sampling=True,export_rest_position_armature=True,export_optimize_animation_size=False,export_anim_slide_to_zero=True,export_anim_single_armature=len(rigs)==1,export_influence_nb=4)
 print('RESULT saved',name,sorted((a.name,int(a.frame_range[1])) for a in D.actions))
if WHO!='sleep':
 exec(open(SRC+'/singer.py').read());exec(open(SRC+'/moves.py').read());start(WHO);feet_of();new=[singer(d) for d in range(4)];bake(ARM,CLIPS)
 for a in list(D.actions):
  if a.name not in CLIPS:D.actions.remove(a)
 ARM.name=ARM.data.name='surfer-crowd';finish('lullaby-'+WHO,[ARM],new,CLIPS['Sing_Song'][0])
else:
 exec(open(SRC+'/sleep.py').read());exec(open(SRC+'/towers.py').read());exec(open(SRC+'/places.py').read())
 bpy.ops.wm.read_factory_settings(use_empty=True);collection('sleep');a,z,C,L=sign()
 for rig,cl in((a,CAPCLIPS),(z,ZCLIPS)):
  rig.animation_data_create()
  for n,(f,fn) in cl.items():
   act=D.actions.new(n);act.use_fake_user=True;rig.animation_data.action=act
   for i in range(1,f+1):
    fn(rig,i)
    for p in rig.pose.bones:
     for c in('location','rotation_quaternion','scale'):p.keyframe_insert(c,frame=i,group=p.name)
  rest(rig)
 finish('sleep',[a,z],C+L,LIFE+1)
 # the places, measured against each part the cap hangs on
 out={'units':"metres and degrees, Blender's axes: Z up, front -Y",'use':"Make nightcap a child of 'node' with 'position', 'rotation' and 'scale'. 'on_the_tower' is the same place measured on the plain tower. Take the entry with the highest tier the tower owns on each path (a = first path, b = second), and of those two the higher one on the tower. Without a match use 'plain'. 'shut_eyes' turns eyelids about their own X, in degrees, those of them that show. 'hide' lists parts to hide while it sleeps.",'zzz':{'scale':ZZZ_SIZE,'above_the_opening':'1.75 x the scale of the cap, straight up in the world','turn':'only around Z, front (-Y) to the camera'},'towers':{}}
 for k,P in PLACES.items():
  bpy.ops.wm.read_factory_settings(use_empty=True);collection('t');t=Tower(k);e={}
  for n,q in [('plain',P)]+sorted(P['change'].items()):
   node=q['node'] or P['node'];M=t.rest[node].inverted()@T(q['at'],(q['lean'][0],q['lean'][1],0),q['size']);p,r,s=M.decompose();e[n]={'node':node,'position':[round(x,3) for x in p],'rotation':[round(degrees(x),2)+0 for x in r.to_euler()],'scale':round(s.x,3),'on_the_tower':[round(x,3) for x in q['at']]}
  e['shut_eyes']=EYES.get(k,{});e['hide']=HIDE.get(k,[]);out['towers'][k]=e
 txt=json.dumps(out,indent=1);txt=re.sub(r'\[\s+([^\[\]]*?)\s+\]',lambda m:'['+re.sub(r'\s+',' ',m[1])+']',txt);open(ROOT+'/nightcap-places.json','w').write(txt+'\n');print('RESULT places',len(out['towers']))
