# sweep.py <part>: the space a part needs in all its clips, at every level that is not inside level 5, saved to work/sweep_<part>.pickle
import pickle;exec(open(__import__('os').path.dirname(__import__('os').path.abspath(__file__))+'/kit.py').read())
exec(open(SRC+'/place_list.py').read());N=ARGS[0];P=MINE[N];ONLY=();begin();exec(open(SRC+'/%s.py'%P['file']).read());ONLY=('none',);build();S=bpy.context.scene;r=bpy.data.objects[N];tw=P.get('twins')
rs=[o for o in (r,*r.children_recursive) if o.animation_data];V_,F_=[],[]
# the count stands lower before level 5, and there is only one baby, so those levels are swept as well
for lv in P.get('levels',(5,)):
 if not tw:level(lv)
 obs=[o for o in r.children_recursive if o.type=='MESH' and not o.hide_render]
 for c in sorted({t.name for o in rs for t in o.animation_data.nla_tracks}):
  play(c);end=max(int(t.strips[0].frame_end) for o in rs for t in o.animation_data.nla_tracks if t.name==c)
  for f in range(1,end+1,P['step'] if end>30 else 2):
   S.frame_set(f);bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get()
   for o in obs:
    e=o.evaluated_get(dg);m=e.to_mesh();M=r.matrix_world.inverted()@e.matrix_world;k=len(V_);V_+=[M@p.co for p in m.vertices];F_+=[[k+i for i in p.vertices] for p in m.polygons];e.to_mesh_clear()
if tw:n=len(V_);V_=[p+V((x,0,0)) for x in(-tw,0,tw) for p in V_];F_=[[i+n*k for i in f] for k in range(3) for f in F_]
# the same spot in many frames: keep one triangle per 1.5 cm cell and direction
seen=set();G=[]
for f in F_:
 c=sum((V_[i] for i in f),V((0,0,0)))/len(f);n=(V_[f[1]]-V_[f[0]]).cross(V_[f[2]]-V_[f[0]]);k=(round(c.x/.015),round(c.y/.015),round(c.z/.015),max(range(3),key=lambda i:abs(n[i])),n.length>.0015)
 if k not in seen:seen.add(k);G.append(f)
u=sorted({i for f in G for i in f});w={i:j for j,i in enumerate(u)};V_=[V_[i] for i in u];F_=[[w[i] for i in f] for f in G]
pickle.dump(([tuple(p) for p in V_],F_),open(WORK+'/sweep_%s.pickle'%N,'wb'));print('RESULT swept',N,[round(f(p[i] for p in V_),2) for i in range(3) for f in(min,max)],len(F_))
