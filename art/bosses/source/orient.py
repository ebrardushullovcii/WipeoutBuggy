# every connected shell must enclose positive volume
import sys;import os;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from kit import *
for f in sys.argv[sys.argv.index('--')+1:]:
 bpy.ops.wm.open_mainfile(filepath=ROOT+'/'+f+'.blend');bad={}
 for o in bpy.data.objects:
  if o.type!='MESH' or o.name[2:4]!='_S':continue
  bm=bmesh.new();bm.from_mesh(o.data);bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=1e-5);seen=set()
  for f0 in bm.faces:
   if f0 in seen:continue
   st=[f0];seen.add(f0);isl=[]
   while st:
    q=st.pop();isl.append(q)
    for e in q.edges:
     for g in e.link_faces:
      if g not in seen:seen.add(g);st.append(g)
   c=isl[0].verts[0].co.copy();v=sum((q.verts[0].co-c).dot((q.verts[i].co-c).cross(q.verts[i+1].co-c)) for q in isl for i in range(1,len(q.verts)-1))
   op=sum(1 for q in isl for e in q.edges if len(e.link_faces)==1)
   if v<-1e-6:bad.setdefault(o.name,[]).append((round(v/6,4),len(isl),op))
  bm.free()
 print('ORIENT',f,'inward shells:',{k:v[:4] for k,v in bad.items()} or 'none',flush=True)
