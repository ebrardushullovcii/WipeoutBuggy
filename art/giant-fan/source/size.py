"""Footprint, height and overhang per state, plus a triangle count. blender -b --factory-startup -P size.py"""
import sys,os
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import bpy,build,lib
P=lib.PARTS
for h in range(7):
    for t in range(7):
        if min(h,t)>2:continue
        on=build.show(f'h{h}t{t}');build.pose(0,0);bpy.context.view_layer.update()
        g=[];a=[]
        for n in on:
            o=P[n];q=o;head=False
            while q:head|=q is P['GF_Yaw'];q=q.parent
            v=[o.matrix_world@x.co for x in o.data.vertices];a+=v
            if not head:g+=v
        f=lambda v:'%.2f x %.2f'%tuple(max(p[k] for p in v)-min(p[k] for p in v) for k in(0,1))
        print('SIZE',f'H{h}T{t}','fixed parts',f(g),'max from centre %.2f'%max(max(abs(p.x),abs(p.y)) for p in g),'| whole',f(a),'tall %.2f'%max(p.z for p in a),'low %.3f'%min(p.z for p in a),'reach %.2f'%max((p.x**2+p.y**2)**.5 for p in a),'tris',sum(len(P[n].data.loop_triangles) for n in on))
