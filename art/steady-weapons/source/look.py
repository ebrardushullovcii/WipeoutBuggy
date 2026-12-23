# look.py <weapon> <piece[+piece...]> <clip> <frame[,frame...]> <azimuth> <height> [px] [samples]: a quick picture of pieces on their INSPECT places -> work/look_*.png
import os;exec(open(os.path.dirname(os.path.abspath(__file__))+'/kit.py').read())
BORROW=True;exec(open(SRC+'/%s.py'%ARGS[0]).read());s=begin();build()
for n,p in INSPECT.items():bpy.data.objects[n].location=p
studio();N=ARGS[1].split('+');px=int(ARGS[6]) if len(ARGS)>6 else 500;spp=int(ARGS[7]) if len(ARGS)>7 else 12;show([bpy.data.objects[n] for n in N])
if ARGS[2]!='-':play(ARGS[2])
if ARGS[2]!='-':
 for o in bpy.data.objects:
  if o.animation_data and not any(t.name==ARGS[2] for t in o.animation_data.nla_tracks):
   for i,t in enumerate(o.animation_data.nla_tracks):t.mute=i!=len(o.animation_data.nla_tracks)-1
print('RESULT',{o.name:tris(o) for o in bpy.data.objects if o.type=='MESH'})
for f in ARGS[3].split(','):
 s.frame_set(int(f));bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get();P=[]
 for o in bpy.data.objects:
  if o.type=='MESH' and not o.hide_render:e=o.evaluated_get(dg);m=e.to_mesh();P+=[o.matrix_world@v.co for v in list(m.vertices)[::5]];e.to_mesh_clear()
 lo=V([min(p[k] for p in P) for k in range(3)]);hi=V([max(p[k] for p in P) for k in range(3)]);print('RESULT size',[round(x,2) for x in lo-bpy.data.objects[N[0]].location],[round(x,2) for x in hi-bpy.data.objects[N[0]].location])
 for az in ARGS[4].split(','):snapshot('look_%s_%s_%s'%(ARGS[1].split('+')[-1],f,az),float(az),float(ARGS[5]),(lo+hi)/2,(hi-lo).length*.9,(px,px),spp)
