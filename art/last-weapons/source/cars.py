# The cars, and which of their meshes count as the car itself. Loaded read only.
# hem: how high above the ground the sheet ends. mesh: size of its cells. flat: how many frames it falls
CARS={'buggy':dict(file='hero-buggy/buggy.blend',coll='HERO BUGGY',skip=('ennant',)),'motorcycle':dict(file='motorcycle/motorcycle.blend',coll=None,skip=()),'monster':dict(file='monster-truck/monster-truck.blend',coll='MONSTER TRUCK',skip=())}
def car_meshes(n):
 C=CARS[n];A=os.path.dirname(ROOT);sc=bpy.context.scene
 with bpy.data.libraries.load(A+'/'+C['file']) as (a,b):
  if C['coll']:b.collections=[C['coll']]
  else:b.objects=a.objects
 if C['coll']:c=b.collections[0];sc.collection.children.link(c);o=list(c.all_objects)
 else:
  o=[x for x in b.objects if x];[sc.collection.objects.link(x) for x in o if x.name not in sc.collection.objects]
 for x in o:x.hide_viewport=False
 bpy.context.view_layer.update();r=[x for x in o if x.type=='MESH' and not x.hide_render and not any(k in x.name for k in C['skip']+('LOD','Studio','ackdrop'))];print('RESULT car',n,len(r),[x.name for x in r][:30]);return r
