"""Writes lifeguard-tower.blend, parts.json and moves.json. The GLB files come from export.py.   sh run.sh "whistler save" save.py"""
exec(compile(open('build.py').read(),'build.py','exec'))
import tiers,json
scn=bpy.context.scene;KEEP=dict(LOD1=.42,LOD2=.13)
def lighter(o,ratio):
 c=o.copy();c.data=o.data.copy();c.data.materials.clear();[c.data.materials.append(m) for m in o.data.materials];scn.collection.objects.link(c)
 n=tris(o)
 if n>60:
  m=c.modifiers.new('d','DECIMATE');m.ratio=max(ratio,min(1,(150 if ratio<.3 else 60)/n));m.use_collapse_triangulate=True;dg=bpy.context.evaluated_depsgraph_get();me=bpy.data.meshes.new_from_object(c.evaluated_get(dg));c.modifiers.clear();c.data=me
 return c
VIS=[n for n in P if '_Col_' not in n];COL=[n for n in P if '_Col_' in n];SETS={'':dict(P)}
for tag,ratio in KEEP.items():
 L={n:lighter(P[n],ratio) for n in VIS}
 for n,c in L.items():c.name=n+'_'+tag;c.parent=L[P[n].parent.name] if P[n].parent else None;c.data.name=c.name
 SETS[tag]=L
def coll(name,obs,hide=False):
 c=bpy.data.collections.new(name);scn.collection.children.link(c)
 for o in obs:
  for q in list(o.users_collection):q.objects.unlink(o)
  c.objects.link(o)
 return c
for a_,p_ in(('Base tower','LP_'),('Beach patrol','P'),('Rescue','R')):coll(a_,[P[n] for n in VIS if n.startswith(p_)])
CC=coll('Collision',[P[n] for n in COL]);CL={t:coll('Lighter '+t,SETS[t].values()) for t in KEEP}
for n in P:P[n].data.name=n
def strip_ids(o):
 for k in('pivot','rest'):
  if k in o:del o[k]
def tri_mix(S,a,b):return sum(tris(S[n]) for n in tiers.visible(a,b))
mixes=[(a,b) for a in range(7) for b in range(7) if tiers.legal(a,b)]
on={(a,b):set(tiers.visible(a,b)) for a,b in mixes}
def change(p,k):
 now=on[(k,0) if p=='S' else (0,k)];was=on[(k-1,0) if p=='S' else (0,k-1)];return dict(show=sorted(now-was),hide=sorted(was-now))
info=dict(units='metres, Z up, front -Y, origin on the ground in the middle of the way through',base=tiers.visible(0,0),
 rule='A part shows if both paths show it. Start with base, apply Beach patrol 1 upwards, then Rescue 1 upwards. A part that one path has hidden stays hidden.',
 beach_patrol={k:change('S',k) for k in range(1,7)},rescue={k:change('K',k) for k in range(1,7)},
 visible={'%d,%d'%m:tiers.visible(*m) for m in mixes},triangles={'%d,%d'%m:[tri_mix(SETS[t] if t else P,*m) for t in('','LOD1','LOD2')] for m in mixes},
 parts={n:dict(parent=P[n].parent.name if P[n].parent else None,position=[round(x,4) for x in P[n].location],pivot_on_the_tower=[round(x,4) for x in P[n]['pivot']],rotation_wxyz=[round(x,5) for x in P[n].rotation_quaternion],**({'length':round(P[n]['length'],4)} if 'length' in P[n] else {})) for n in VIS},
 collision={n:dict(shape=P[n]['collision'],when='Beach patrol 6' if n.startswith('P6') else 'always') for n in COL},slide_path=[[round(c,3) for c in p] for p in SLIDE[::3]],board_tip=[round(c,3) for c in C_TIP])
json.dump(info,open(D+'/parts.json','w'),indent=1);json.dump(dict(fps=moves.FPS,moves=moves.export()),open(D+'/moves.json','w'),separators=(',',':'))
for q in SETS.values():
 for o in q.values():strip_ids(o)
bpy.ops.object.select_all(action='DESELECT')
t=bpy.data.texts.new('show_tier.py');t.write("# Set the two tiers and press Run (Alt+P)\nPATROL,RESCUE=0,0\nimport bpy\n"+open('tiers.py').read()+"\nif not legal(PATROL,RESCUE):print('Not a legal mix in the game')\nfor n,rule in PARTS:\n o=bpy.data.objects[n];o.hide_viewport=o.hide_render=not rule(PATROL,RESCUE)\n")
t=bpy.data.texts.new('play_move.py');t.write('''# Puts one move on the timeline: set the name, press Run, press Space. NAME='' clears it
NAME='whistle'
import bpy,json
s=bpy.context.scene;J=json.load(open(bpy.path.abspath('//moves.json')));O=bpy.data.objects;R=json.load(open(bpy.path.abspath('//parts.json')))['parts']
for n,p in R.items():
 o=O[n];o.animation_data_clear();o.rotation_mode='QUATERNION';o.location=p['position'];o.rotation_quaternion=p['rotation_wxyz'];o.scale=(1,1,1)
if NAME:
 m=J['moves'][NAME];s.render.fps=30;s.frame_start=1;s.frame_end=1+int(m['seconds']*30)
 for n,p in m['parts'].items():
  for c,prop in(('position','location'),('rotation_wxyz','rotation_quaternion'),('scale','scale')):
   for k in p.get(c,[]):setattr(O[n],prop,k[1:]);O[n].keyframe_insert(prop,frame=1+k[0]*30)
''')
show=on[(0,0)]
for n,o in P.items():o.hide_viewport=o.hide_render=n not in show
for t in KEEP:
 for o in SETS[t].values():o.hide_render=True
CC.hide_viewport=CC.hide_render=True
for c in CL.values():c.hide_viewport=c.hide_render=True
for sc in bpy.data.screens:
 for a in sc.areas:
  if a.type=='VIEW_3D':v=a.spaces.active;v.shading.type='MATERIAL';v.overlay.show_relationship_lines=False;v.region_3d.view_distance=34;v.region_3d.view_location=Z*8;v.region_3d.view_rotation=V((-9,-22,5)).to_track_quat('Z','Y')
for i in bpy.data.images:                                     # no folder names of this computer in a public file
 if i.packed_file:
  i.filepath=i.filepath_raw='//'+i.name
  for q in i.packed_files:q.filepath='//'+i.name
bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=D+'/lifeguard-tower.blend',compress=True)
print('OUT base',info['triangles']['0,0'],'heaviest',max(info['triangles'].items(),key=lambda q:q[1][0]))
