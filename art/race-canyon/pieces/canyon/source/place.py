"""Puts the finished pieces into the race file in place of the plain shapes with the same names.

  python source/place.py [in.blend] [out.blend]        from race-canyon.blend to work/race-canyon-finished.blend, if you name none

A mesh with the same name is swapped and everything that uses it stays where it is. Meshes that are new get an object in the
collection they are made for, one for each trestle where that is needed. race-canyon.blend itself is never changed."""
import bpy,os,sys
from mathutils import Matrix
HERE=os.path.dirname(os.path.abspath(__file__));PIECES=os.path.dirname(HERE);RACE=os.path.normpath(os.path.join(PIECES,'..','..'))
FILES=['drop-pipe.blend','open-pipe.blend','burst-pipe.blend','water-main.blend','rock-arch.blend','cliffs.blend','roadside.blend']
def place(folder=PIECES,light=False):
 """Works on the file that is open."""
 s=bpy.context.scene;cols={c.name[:2]:c for c in s.collection.children};mats={m.name:m for m in bpy.data.materials};old={o.name:o for o in s.objects};n=0
 for f in FILES:
  with bpy.data.libraries.load(os.path.join(folder,f)) as (a,b):b.objects=list(a.objects)
  for o in b.objects:
   if o is None or o.type!='MESH':continue
   name=o.name.split('.0')[0];me=o.data;real=me.name.split('.0')[0]
   if real.endswith('• far') and not light:bpy.data.objects.remove(o);bpy.data.meshes.remove(me);continue
   for i,m in enumerate(me.materials):                                  # the race's own copy of a material, if it has one
    k=m.name.split('.0')[0]
    if k in mats:me.materials[i]=mats[k]
    else:m.name=k;mats[k]=m
   if 'takes' in o:                                                    # a board has no name of its own: the one that stands in its place gets it
    q=min((q for q in old.values() if q.type=='MESH' and q.data.name.split('.0')[0]==o['takes']),key=lambda q:(q.matrix_basis.translation-o.matrix_basis.translation).length);assert (q.matrix_basis.translation-o.matrix_basis.translation).length<2,real
    plain=q.data;k=plain.name;plain.name='plain';me.name=k;q.data=me;q.matrix_world=o.matrix_basis.copy();bpy.data.meshes.remove(plain);bpy.data.objects.remove(o);n+=1;continue
   users=[q for q in old.values() if q.type=='MESH' and q.data.name==real]
   if users:
    plain=users[0].data;plain.name=real+' (plain)';me.name=real;shared=len(users)>1 or real=='Breakaway • cargo span' or real.startswith('Ironstone')
    for q in users:
     q.data=me
     if not shared:q.matrix_world=o.matrix_basis.copy()
    bpy.data.meshes.remove(plain);bpy.data.objects.remove(o);n+=1
   else:
    me.name=real;at=[q.matrix_world.copy() for q in s.objects if q.type=='MESH' and q.data.name=='Breakaway • trestle'] if real=='Breakaway • trim' else [o.matrix_basis.copy()];c=cols[o.get('collection','07')]
    for M in at:q=bpy.data.objects.new(real,me);c.objects.link(q);q.matrix_world=M;q['solid']=0
    bpy.data.objects.remove(o);n+=1
 return n
if __name__=='__main__':
 a=[os.path.abspath(k) for k in sys.argv[1:]];src=a[0] if a else os.path.join(RACE,'race-canyon.blend');out=a[1] if len(a)>1 else os.path.join(RACE,'work','race-canyon-finished.blend')
 bpy.ops.wm.open_mainfile(filepath=src);print(place(os.environ.get('SAVE_IN',PIECES)),'pieces placed');bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=out,compress=True)
