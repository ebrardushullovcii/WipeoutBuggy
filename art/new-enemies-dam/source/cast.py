# Posed, frozen figures for pictures and checks. exec it with bpy, ART, ROOT, Matrix and V at hand. Only reads the finished files.
CREW={}
def crew(path,actions=True):
 if path not in CREW:
  with bpy.data.libraries.load(path) as (a,b):b.objects=[n for n in a.objects if n!='LootBox' and 'Bubbles' not in n];b.actions=list(a.actions);names=list(a.actions)
  O={n.name.rsplit('.',1)[0] if n.name[-4:-3]=='.' else n.name:n for n in b.objects if n};c=bpy.data.collections.new('cast');bpy.context.scene.collection.children.link(c)
  for o in O.values():c.objects.link(o);o.hide_set(False);o.hide_viewport=False;o.hide_render=True
  CREW[path]=next(o for o in O.values() if o.type=='ARMATURE'),O,dict(zip(names,b.actions))
 return CREW[path]
def act(arm,action,f):
 k=arm.animation_data_create();k.use_nla=False;k.action=action;k.action_slot=action.slots[0]
 for p in arm.pose.bones:p.matrix_basis.identity()
 bpy.context.scene.frame_set(int(f));bpy.context.view_layer.update()
def ice(o):dg=bpy.context.evaluated_depsgraph_get();return bpy.data.meshes.new_from_object(o.evaluated_get(dg),depsgraph=dg)
DONE={};CHEST_AT=Matrix.Translation((0,.62,1.60))
ACTS=lambda c:ART+('/surfers/crowd-dam/surfer-dam.blend' if not c.startswith(('Rubber','Leader')) else '/new-enemies/rubber.blend' if c.startswith('Rubber') else '/new-enemies/leader.blend')
def figure(k,clip,f,d=0,place='dam'):
 # k: rubber, leader, or a look with +1 or +2 for the gear. Returns the frozen meshes
 key=(k,clip,f,d,place)
 if key in DONE:return DONE[key]
 a=crew(ACTS(clip))[2][clip];who,_,st=k.partition('+');dam=place=='dam';out=[]
 def of(path,name):arm,O,_=crew(path);act(arm,a,f);return ice(O[name]),arm
 if who in('rubber','leader'):
  m,arm=of(ROOT+'/%s-dam.blend'%who if dam else ART+'/new-enemies/%s.blend'%who,'surfer-%s_LOD%d'%(who,d));out.append(m)
  if who=='leader' and not clip.startswith('Leader_Beaten'):
   c=arm.pose.bones['chest'];M=c.matrix@c.bone.matrix_local.inverted()@CHEST_AT;ca,CO,CA=crew(ART+'/new-enemies/leader-chest.blend');act(ca,CA['Chest_Ride'],57 if clip!='Leader_Command' else 20);q=ice(CO['Chest_LOD%d'%d]);q.transform(M);out.append(q)
 else:
  out.append(of(ART+('/surfers/crowd-dam/surfer-dam.blend' if dam else '/surfers/crowd/surfer-crowd.blend'),'surfer-%s_LOD%d'%(who,d))[0])
  if st:out.append(of(ROOT+'/tough-dam.blend' if dam else ART+'/new-enemies/tough-coast.blend','tough1_LOD%d'%d if st=='1' else 'tough2-%s_LOD%d'%(who,d))[0])
 DONE[key]=out;return out
