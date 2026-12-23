import sys,os,json
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import bpy,lib,tower,upgrades
from math import radians
lib.materials();b,y,t=tower.build();upgrades.build(b,y,t)
def parse(s):return (0,0) if s=='base' else (int(s[1]),int(s[3]))      # h6t2
YZ=y.location.z
def lift(s):return YZ+(upgrades.RISE if parse(s)[1]>=2 else 0)
def show(s):
    on=upgrades.state(*parse(s))
    for n,o in lib.PARTS.items():o.hide_render=n not in on;o.hide_viewport=n not in on
    y.location.z=lift(s)
    return on
def pose(yaw=0,nod=0):
    y.rotation_euler.z=radians(yaw);t.rotation_euler.x=radians(nod);return y,t
if 'tris' in sys.argv:
    from mathutils import Vector
    T={n:len(o.data.loop_triangles) for n,o in lib.PARTS.items()}
    for h in range(7):
        for k in range(7):
            if min(h,k)<=2:
                on=upgrades.state(h,k);print('COMBO',f'h{h}t{k}',sum(T[n] for n in on),'top %.2f'%max((o.matrix_world@Vector(c)).z for n,o in lib.PARTS.items() if n in on for c in o.bound_box))
def place(s,loc=(0,0,0),turn=0,yaw=0,nod=0,spin=0,coll=None):
    """stand a linked copy of any state somewhere in a scene; returns name -> object"""
    from mathutils import Vector
    on=upgrades.state(*parse(s));new={};c=coll or bpy.context.scene.collection
    for n in lib.PARTS:
        if n in on:
            o=lib.PARTS[n].copy();new[n]=o;c.objects.link(o);o.hide_render=False;o.hide_viewport=False
    for n,o in new.items():
        src=lib.PARTS[n]
        if src.parent:o.parent=new[src.parent.name]
    r=new['GF_Base'];r.location=loc;r.rotation_euler.z=radians(turn);new['GF_Yaw'].location.z=lift(s);new['GF_Yaw'].rotation_euler.z=radians(yaw);new['GF_Tilt'].rotation_euler.x=radians(nod)
    for n,o in new.items():
        if 'Rotor' in n:o.rotation_euler.y=radians(spin)
        if 'Carousel' in n or 'Hurricane' in n:o.rotation_euler.z=radians(spin)
    return new
