"""Puts the finished pieces of drain-look.blend in place of the plain shapes of race-drain.blend. The game's import runs it (Tools/races/DownTheDrain.json), and so do photo.py and check.py.

  python look/place.py copy.blend     writes a dressed copy to look at. race-drain.blend itself stays as it is

Everything a car touches keeps its shape: those meshes only get new paint. A new piece with the name of a plain one takes its place everywhere it stands."""
import bpy,os,sys
import numpy as np
HERE=os.path.dirname(os.path.abspath(__file__));RACE=os.path.dirname(HERE)
BYE=('Sea • only here',)                                                  # nothing takes the place of these
def rgb(h):return np.array(list(bytes.fromhex(h)))/255.
def points(me):p=np.empty(len(me.vertices)*3,'f');me.vertices.foreach_get('co',p);return p.reshape(-1,3)
def dye(me,c):
 """New paint, one colour per point. c: 0 to 1, as on a screen."""
 a=me.color_attributes['Dye'];k=np.ones((len(me.vertices),4),'f');k[:,:3]=np.clip(c,0,1)**2.2
 if a.domain!='POINT':l=np.empty(len(me.loops),'i');me.loops.foreach_get('vertex_index',l);k=k[l]
 a.data.foreach_set('color',k.ravel())
def ground():
 """The ground's paint. What a wheel feels there still goes by the plain race's colours, which stay in a layer of their own called Kind."""
 q=np.load(os.path.join(HERE,'ground-paint.npz'))
 for me in bpy.data.meshes:
  if me.name in q.files:
   old=me.color_attributes['Dye'];k=np.empty(len(old.data)*4,'f');old.data.foreach_get('color',k);n=me.color_attributes.new('Kind','BYTE_COLOR',old.domain);n.data.foreach_set('color',k);dye(me,q[me.name]/255.);me.color_attributes.active_color=me.color_attributes['Dye'];me.color_attributes.render_color_index=me.color_attributes.find('Dye')
def solids():
 """The shapes that stop cars. What you see of most of them is a skin of planks, bricks or steel a finger thick, so this is only what shows through."""
 for n,c in {'Aqueduct • bridge':'a8a596','Aqueduct • rim':'c4bfae','Floating roof':'c4552f','Containers':'31566b','Ship • hull':'f3ead8','Ship • deck':'c98f56','Carpool Lane • posts':'9aa6a8','Breakaway • trestle':'31566b'}.items():
  me=bpy.data.meshes.get(n)
  if me:p=points(me);dye(me,rgb(c)*(1+.06*np.sin(p[:,:1]*1.7+p[:,1:2]*1.1)*np.cos(p[:,2:]*2.3)))
PLANTS=os.path.join(RACE,'../plants-dam')
def plants():
 """Bushes, reeds, grass and ferns of the dam, and a mixed forest: every plain fir keeps its place, but half of them are maples and birches now."""
 q=np.load(os.path.join(HERE,'plants.npz'));kinds=[str(k) for k in q['kinds']];me={}
 for f in sorted({k.rsplit('_',1)[0] for k in kinds}|{'Fir'}):
  with bpy.data.libraries.load(os.path.join(PLANTS,f+'.blend')) as (a,b):want=[n for n in a.meshes if n.endswith('_LOD0') and (n[:-5] in kinds or f=='Fir')];b.meshes=list(want)
  for n,m in zip(want,b.meshes):me[n[:-5]]=m
 S=bpy.context.scene;col={c.name[:2]:c for c in S.collection.children};old={}
 for o,k in zip([o for o in col['05'].objects if o.type=='MESH'],q['trees']):
  n=o.data.name[:-5] if k<0 else kinds[k];old[o.data.name]=o.data;o.data=me[n]
 for m in old.values():bpy.data.meshes.remove(m)
 for n,m in me.items():m.name=n+'_LOD0'
 for k,x,y,z,t,s in q['small']:o=bpy.data.objects.new(kinds[int(k)],me[kinds[int(k)]]);col['06'].objects.link(o);o.location=(x,y,z);o.rotation_euler=(0,0,t);o.scale=(s,s,s)
def place():
 D=bpy.data;S=bpy.context.scene;col={c.name[:2]:c for c in S.collection.children};plain={m.name:m for m in D.meshes};stood={o.name:o for o in D.objects}
 with D.libraries.load(os.path.join(HERE,'drain-look.blend')) as (a,b):b.objects=list(a.objects)
 names=list(a.objects);out={}
 for n,o in zip(names,b.objects):
  me=o.data;name=me.get('piece');out[name]=me
  if o['takes']=='object':stood[n].data=me;D.objects.remove(o)            # the place of one plain thing
  elif o['takes']=='mesh':                                               # wherever the plain mesh stands
   for q in [q for q in stood.values() if q.data==plain[name]]:q.data=me
   D.objects.remove(o)
  else:col[o['coll']].objects.link(o)
 for name,me in out.items():
  if name in plain:                                                      # a new piece in its own place: the plain one goes
   D.meshes.remove(plain[name])
  me.name=name;assert me.name==name,name
 for m in [m for m in D.meshes if not m.users and m.name in plain]:D.meshes.remove(m)
 for n in BYE:
  if n in D.meshes:D.meshes.remove(D.meshes[n])
 ground();solids();plants()
 for m in list(D.materials):                                             # one of each paint is enough
  base,_,n=m.name.rpartition('.')
  if n.isdigit():
   if base in D.materials:m.user_remap(D.materials[base]);D.materials.remove(m)
   else:m.name=base
 return out
if __name__=='__main__':
 bpy.ops.wm.open_mainfile(filepath=os.path.join(RACE,'race-drain.blend'));place();bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(sys.argv[1]),copy=True,compress=True)
