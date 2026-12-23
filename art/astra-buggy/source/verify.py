from mathutils.bvhtree import BVHTree
bv=[];bb=[];oo=objects;adj=[[] for _ in oo];regions=[]
for o in oo:
 vs=[o.matrix_world@v.co for v in o.data.vertices]
 bv.append(BVHTree.FromPolygons(vs,[p.vertices[:] for p in o.data.polygons],epsilon=.00025))
 bb.append([(min(l),max(l)) for l in zip(*vs)])
w={o for g,arr in groups.items() if g.startswith('Wheel') for o in arr}
for i,o in enumerate(oo):
 for j in range(i):
  if any(u[0]>v[1]+.0005 or v[0]>u[1]+.0005 for u,v in zip(bb[i],bb[j])):continue
  test=bv[i].overlap(bv[j])
  if test:
   adj[i].append(j);adj[j].append(i)
   if (o in w)!=(oo[j] in w) and len(test)>5:print('CONTACT',o.name,oo[j].name,len(test))
seen=set()
for i in range(len(oo)):
 if i in seen:continue
 st=[i];reg=[]
 while st:
  k=st.pop()
  if k in seen:continue
  seen.add(k);reg.append(k);st+=adj[k]
 regions.append(reg)
for reg in sorted(regions,key=len,reverse=True):
 k=reg[0];print('COMP',len(reg),[oo[i].name for i in reg[:4]],tuple(round((a+b)/2,3) for a,b in bb[k]))
exec(open('sweep.py').read())
