"""Builds the finished look of Down the Drain. Everything a car touches stays as it is in race-drain.blend.

  python look/build.py            all of it: drain-look.blend and ground-paint.npz, about two minutes
  python look/build.py water      only one part, the others are taken from the last run

Needs numpy, scipy and scikit-image. The parts: """
import os,sys,importlib,time
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from drain_kit import *
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
PARTS=['ground','water','gates','roads','river','railing','harbour','quay','ship','plants','sky']
__doc__+=', '.join(PARTS)
def write_part(name):
 fresh();PIECES.clear();t=time.time();m=importlib.import_module(name)
 if hasattr(m,'WATER'):
  for n,(coll,f) in m.WATER.items():PIECES[n]=dict(make=f,coll=coll,frames=[Matrix()],takes='',solid=0)
 total=0
 for n,p in PIECES.items():
  made=p['make']();me=made if isinstance(made,bpy.types.Mesh) else mesh(n,made);me.name=n;me['piece']=n;k=tris(me)*(len(p['frames']) if not p['takes'] else 1);total+=k;print('  %-34s %7d triangles'%(n,tris(me)))
  for M in p['frames']:
   o=bpy.data.objects.new(n,me);bpy.context.scene.collection.objects.link(o);o.matrix_world=M;o['coll'],o['takes'],o['solid']=p['coll'],p['takes'],p['solid']
 write(os.path.join(HERE,'work',name+'.blend'));print(name,total,'triangles',round(time.time()-t),'s')
if __name__=='__main__':
 os.makedirs(os.path.join(HERE,'work'),exist_ok=True)
 for n in sys.argv[1:] or PARTS:write_part(n)
 fresh()
 for n in PARTS:
  f=os.path.join(HERE,'work',n+'.blend')
  if not os.path.exists(f):continue
  with bpy.data.libraries.load(f) as (a,b):b.objects=list(a.objects)
  for o in b.objects:bpy.context.scene.collection.objects.link(o)
 for m in list(bpy.data.materials):
  base,_,k=m.name.rpartition('.')
  if k.isdigit():
   if base in bpy.data.materials:m.user_remap(bpy.data.materials[base]);bpy.data.materials.remove(m)
   else:m.name=base
 write(os.path.join(HERE,'drain-look.blend'));print('MB',round(os.path.getsize(os.path.join(HERE,'drain-look.blend'))/1e6,1))
