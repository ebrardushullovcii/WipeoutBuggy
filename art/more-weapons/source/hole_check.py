# hole_check.py: is the trick in hole.py as good as a real hole? Needs shots/black-hole-drain.py put together once: shot.py black-hole-drain scene
# 1. Two drains full of surfers on the real, bumpy coast road, from four cameras. Once with the ground cut open, once with whole ground and the trick. Same flat paint, then the pictures are compared.
import sys;sys.argv=[sys.argv[0],'--','black-hole-drain','scene'];import os,numpy as np
HERE=os.path.dirname(os.path.abspath(__file__));_f=__file__;__file__=HERE+'/shot.py'
code=open(HERE+'/shot.py').read().replace('exec(SCENE)','')
exec(code);SCENE=SCENE[:SCENE.index('cut([')];exec(SCENE)
bpy.context.view_layer.update();ground=[GR]+[o for o in D.objects if o.name.startswith('Switchback')];things=[o for o in ACT.objects if o.type=='MESH']
for o in list(D.objects):
 if o not in things and o not in ground and o.type in('MESH','LIGHT','CURVE','FONT'):D.objects.remove(o)
S.world=D.worlds.new('flat');SUN=np.array([.35,-.45,.82]);SUN/=np.linalg.norm(SUN);flat={}
def paint(m,trick):
 # the picture on the piece times how much sun it gets, worked out before anything is moved
 k=(m.name,trick)
 if k in flat:return flat[k]
 n=D.materials.new('flat');n.use_nodes=True;t=n.node_tree;t.nodes.clear();o=t.nodes.new('ShaderNodeOutputMaterial');e=t.nodes.new('ShaderNodeEmission');x=t.nodes.new('ShaderNodeVectorMath');x.operation='MULTIPLY';a=t.nodes.new('ShaderNodeAttribute');a.attribute_name='sun';t.links.new(a.outputs['Color'],x.inputs[1]);b=next((q for q in m.node_tree.nodes if q.type=='BSDF_PRINCIPLED'),None);l=b.inputs['Base Color'].links if b else ();im=None
 todo=[l[0].from_node] if l else []
 while todo and not im:
  q=todo.pop()
  if q.type=='TEX_IMAGE':im=q.image
  todo+=[y.from_node for i in q.inputs for y in i.links]
 if im:i=t.nodes.new('ShaderNodeTexImage');i.image=im;t.links.new(i.outputs[0],x.inputs[0])
 else:x.inputs[0].default_value=b.inputs['Base Color'].default_value[:3] if b else (.6,.4,.2)
 t.links.new(x.outputs[0],e.inputs[0]);t.links.new(e.outputs[0],o.inputs[0]);flat[k]=n;return n
def flag(t):a=t.nodes.new('ShaderNodeAttribute');a.attribute_name='low';return a.outputs['Fac']
def build(trick,eye):
 out=[]
 for o in things+ground:
  m=o.data.copy();n=len(m.vertices);co=np.empty(n*3);m.vertices.foreach_get('co',co);W=np.array(o.matrix_world);P=co.reshape(-1,3)@W[:3,:3].T+W[:3,3];q=D.objects.new('q',m);S.collection.objects.link(q)
  no=np.empty(len(m.loops)*3);m.loops.foreach_get('normal',no) if hasattr(m.loops[0],'normal') else m.corner_normals.foreach_get('vector',no);no=no.reshape(-1,3)@np.linalg.inv(W[:3,:3]);no/=np.maximum(np.linalg.norm(no,axis=1,keepdims=True),1e-9);s=.35+.65*np.clip(no@SUN,0,1);c=m.color_attributes.new('sun','FLOAT_COLOR','CORNER');c.data.foreach_set('color',np.c_[s,s,s,s*0+1].ravel().astype('f4'))
  if o in ground:own=None
  else:own=min(HOLES,key=lambda h:np.linalg.norm(P.mean(0)-h.M[:3,3]))
  low=np.zeros(n)
  if trick and own is not None:P,low=own.pull(P,eye)
  m.vertices.foreach_set('co',P.ravel());a=m.attributes.new('low','FLOAT','POINT');a.data.foreach_set('value',low.astype('f4'));m.update();q.matrix_world=I4
  mats=[x.material for x in o.material_slots] or [None]
  for i,x in enumerate(mats):
   f=paint(x,0).copy()
   if own is None and not trick:mask(f,HOLES)
   if own is not None and trick and low.any():mask(f,[own],flag)
   q.material_slots[i].link='OBJECT';q.material_slots[i].material=f
  out.append(q)
 return out
for o in things+ground:o.hide_render=True
S.render.engine='CYCLES';S.cycles.device='CPU';S.cycles.samples=8;S.cycles.use_denoising=False;S.cycles.use_adaptive_sampling=False;S.cycles.transparent_max_bounces=32;S.view_settings.view_transform='Standard';S.view_settings.look='None';S.view_settings.exposure=0;S.render.resolution_x,S.render.resolution_y,S.render.resolution_percentage=960,600,100;S.render.image_settings.file_format='PNG'
a,b=(V(h.M[:3,3].tolist()) for h in HOLES);cams=[('driver',on(a+(b-a).normalized()*9.5,2.9),a,24),('shot',cam,on(p,.9)-n*.2,25),('close',on(b-d*4.6+n*1.5,3.2),b,24),('low',on(b+n*8,1.5),b,35)]
from PIL import Image
for name,eye,at,lens in cams:
 camera(eye,at,lens);I=[]
 for trick in(0,1):
  q=build(trick,np.array(eye));S.render.filepath=ROOT+'/work/hole_%s_%s.png'%(name,'trick' if trick else 'real');bpy.ops.render.render(write_still=True);I.append(np.asarray(Image.open(S.render.filepath).convert('RGB')).astype(int))
  for o in q:D.objects.remove(o)
 df=np.abs(I[0]-I[1]).max(2);print('RESULT camera %-7s pixels that differ by more than a tenth: %d of %d (%.3f%%)'%(name,(df>25).sum(),df.size,100*(df>25).mean()))
