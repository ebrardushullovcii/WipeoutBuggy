"""Shared beach stage, borrowed from the hero buggy scene (read only), same light as the water cannon shots."""
import bpy,os,random
from math import *
from mathutils import Vector as V
Z=V((0,0,1));SRC=os.path.dirname(os.path.abspath(__file__));ART=os.path.abspath(SRC+'/../..')
random.seed(42);rand=random.uniform
class Stage:pass
def frame(d):
    w=V(d).normalized();u=V((0,1,0)) if abs(w.x)>.93 else V((1,0,0));v=w.cross(u).normalized();return v.cross(w),v,w
def polar(a):return V((cos(a),sin(a),0))
def load(pct=50,spp=24,action=False):
    S=Stage();bpy.ops.wm.read_factory_settings(use_empty=True)
    with bpy.data.libraries.load(ART+'/hero-buggy/buggy.blend') as (a,b):b.scenes=a.scenes
    s=b.scenes[0];bpy.context.window.scene=s;S.s=s;B=bpy.data.objects
    car=bpy.data.collections['HERO BUGGY'];S.car=car;r=B.new('Car',None);s.collection.objects.link(r);S.root=r
    for o in car.objects:
        if not o.parent:o.parent=r
    st=B['Shoreline • turntable'];st.rotation_euler.z=0;S.st=st
    for n in ['Beach','Waves','Palms','Islets','Sand grains']:B[n].hide_render=True
    B['Backdrop'].location.y=76;B['Backdrop'].location.z=39.55;B['Backdrop'].scale=(6,1,5)
    B['Sky • clouds'].location=(0,61,13);B['Sky • clouds'].scale=(3,1,3.35);B['Tidal flat'].scale=(6,6,1)
    s.world.node_tree.nodes['Background'].inputs[1].default_value=.52;s.view_settings.exposure=-.255
    for l,h,e,size in [('Surf bounce',(-7,-8,14),2100,9),('Edge',(2,7,17),3650,7)]:
        o=B[l];o.location=h;o.data.energy=e;o.data.size=size;o.rotation_euler=(Z*7-V(h)).to_track_quat('-Z','Y').to_euler()
    B['Sun'].rotation_euler=(.768,-.295,.612)
    p=bpy.context.preferences.addons['cycles'].preferences;p.compute_device_type='OPTIX';p.get_devices()
    for d in p.devices:d.use=d.type=='OPTIX'
    s.render.engine='CYCLES';s.cycles.device='GPU';s.cycles.samples=spp;s.cycles.use_denoising=True;s.cycles.denoiser='OPTIX';s.cycles.max_bounces=5
    s.render.resolution_x=1600;s.render.resolution_y=1000;s.render.resolution_percentage=pct;s.render.image_settings.file_format='PNG'
    S.action=action
    return S
def raw(S,name,verts,faces,mat,smooth=False,parent=None):
    me=bpy.data.meshes.new(name);me.from_pydata(verts,[],faces);me.materials.append(bpy.data.materials[mat]);me.polygons.foreach_set('use_smooth',[smooth]*len(faces))
    o=bpy.data.objects.new(name,me);S.s.collection.objects.link(o);o.parent=parent;return o
def ribbon(S,name,rows,mat,parent=None):
    return raw(S,name,[p for q in rows for p in q],[(2*i,2*i+1,2*i+3,2*i+2) for i in range(len(rows)-1)],mat,False,parent)
def col(name,c,emit=0):
    m=bpy.data.materials.new(name);c=tuple((v/255)**2.2 for v in bytes.fromhex(c))+(1,);m.use_nodes=True;b=m.node_tree.nodes['Principled BSDF'];b.inputs[0].default_value=c
    if emit:b.inputs['Emission Color'].default_value=c;b.inputs['Emission Strength'].default_value=emit
    return name
def cylinder(S,name,a,b,r,m,r2=None,n=10,parent=None):
    a,b=V(a),V(b);u,v,d=frame(b-a);r2=r if r2 is None else r2
    return raw(S,name,[p+q*(u*cos(t*tau/n)+v*sin(t*tau/n)) for p,q in [(a,r),(b,r2)] for t in range(n)],[(i,(i+1)%n,n+(i+1)%n,n+i) for i in range(n)]+[list(range(n))[::-1],list(range(n,2*n))],m,False,parent)
def palm(S,x,y,h,lean,parent=None):
    def pt(t):return V((x+lean*t**1.59,y+.49*sin(t*4.1),h*t-.155))
    for i in range(15):cylinder(S,'Trunk',pt(i/15),pt((i+1)/15),.049*h*(1-i*.034),'Palm bark' if i%3 else 'Palm rings',.044*h*(1-i*.034),10,parent)
    for j in range(15):
        d=polar(2.399*j);v=V((d.y,-d.x,0));l=h*rand(.44,.763);b=1.01-j*.068;pts=[]
        for k in range(15):
            t=k/14;w=.118*l*sin(pi*t)**.71*(.36 if random.random()<.21 else 1);c=pt(1)+l*(d*t+Z*t*(b-.78*t));pts.extend([c+w*v,c+Z*w*.64,c-w*v])
        raw(S,'Palm',pts,[(k*3+i,k*3+i+1,k*3+i+4,k*3+i+3) for k in range(14) for i in (0,1)],'Frond '+str(random.randrange(4)),True,parent)
def beach(S,near=7.9,palms=((-13.74,10.34,2.74),(13.97,8.169,-1.771)),wide=53,py=4.93):
    st=S.st
    def shore(x):return near+.61*sin(x*.577)+.37*sin(x*1.12)
    ribbon(S,'Strand',[((x,-95,-.012),(x,shore(x),-.012)) for x in range(-wide+1,wide)],'Dune • mica',st)
    ribbon(S,'Wash',[((x,shore(x),-.015),(x,shore(x)+1.96,-.041)) for x in range(-wide+1,wide)],'Foreshore',st)
    for i in range(210):
        x=rand(-34,34);y=rand(near+2.4,33);l=rand(.46,3.98)
        ribbon(S,'Foam',[((x+l*j/12,y+.12*sin(j*.68),-.019),(x+l*j/12,y+.12*sin(j*.68)+.094*sin(j*pi/12),-.019)) for j in range(13)],'Suds',st)
    for i in range(420):
        x=rand(-24,24);y=rand(-9,7);r=rand(.011,.09);cylinder(S,'Chip',(x,y,-.039),(x+.45*r,y,.39*r),r,random.choice(['Stone 0','Stone 3','Stone 4']),r*.61,5,st)
    for x,h,c in palms:
        palm(S,x,py,h,c,st)
        for j in range(9):
            a=x+rand(-2.7,2.7);y=rand(py-1,py+2);r=rand(.56,1.46);cylinder(S,'Rock',(a,y,-.3),(a+.4,y,rand(.33,1.28)),r,'Stone '+str(random.randrange(4)),r*.58,10,st)
def camera(S,loc,tgt,lens,ortho=None,turn=True,dof=8):
    s=S.s;cam=s.camera;cam.location=loc;cam.rotation_euler=(V(tgt)-V(loc)).to_track_quat('-Z','Y').to_euler();cam.data.lens=lens
    if ortho:cam.data.type='ORTHO';cam.data.ortho_scale=ortho
    cam.data.clip_end=500;cam.data.dof.use_dof=not ortho;cam.data.dof.focus_distance=(V(tgt)-V(loc)).length-1.2;cam.data.dof.aperture_fstop=dof
    if turn:S.st.rotation_euler.z=atan2(loc[0]-tgt[0],tgt[1]-loc[1])
def shoot(S,path):
    S.s.render.filepath=path;bpy.ops.render.render(write_still=True)
