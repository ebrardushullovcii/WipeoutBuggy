exec(open('build.py').read())
from mathutils.bvhtree import BVHTree as BV
def tree(o,rx=0,rz=0):
 m=Matrix.Rotation(radians(rz),3,'Z')@Matrix.Rotation(radians(rx),3,'X')
 return BV.FromPolygons([m@v.co+o.matrix_world.translation for v in o.data.vertices],[p.vertices[:] for p in o.data.polygons])
def report(o,other,r):
 ov=other.overlap(r)
 if not ov:return None
 return (len(ov),[tuple(round(v,2) for v in op([o.data.polygons[i].center+o.matrix_world.translation for i,j in ov],key=lambda p:p.z)) for op in [min,max]])
B=tree(base);C=tree(head)
for i in range(-38,41,2):
 G=tree(gun,i)
 print(i, report(head,C,G),report(base,B,G))
print('head',report(base,B,C))
