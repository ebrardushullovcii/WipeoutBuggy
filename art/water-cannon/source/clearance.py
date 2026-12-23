exec(open("check.py").read().split("for i in range(-38")[0])
def bounds(o):
 v=[o.matrix_world@p.co for p in o.data.vertices]
 return [[round(fn(k[i] for k in v),4) for i in range(3)] for fn in [min,max]]
for o in (base,head,gun):print(o.name,bounds(o))
for deg in range(360):
 h=tree(head,rz=deg)
 contacts=[(a,b) for a,b in B.overlap(h) if min(head.data.vertices[k].co.z for k in head.data.polygons[b].vertices)>.0001]
 if contacts:print('contact rotating base',deg,len(contacts))
print('completed 360 yaw',flush=True)
for pitch in range(-18,27):
 g=tree(gun,pitch)
 intersect=C.overlap(g)
 if any(abs(head.data.polygons[i].center.x)>1.955 or abs(head.data.polygons[i].center.x)<1.50 or (head.data.polygons[i].center.y**2+(head.data.polygons[i].center.z-3.61)**2)>.84**2 for i,j in intersect):print('off axle contact',pitch,len(intersect))
 for deg in range(0,360,10):
  contacts=B.overlap(tree(gun,pitch,deg))
  if contacts:print('contact gun to base',pitch,deg,len(contacts))
print('completed 45 tilts x 36 yaws',flush=True)
