"""Pictures of the plants in the dam's own light, and of each kind alone. Never saves a map.
python or blender -b -P source/photo.py -- <width> <samples> <folder> family maple birch ...
The views on the map need ../map-dam/map-dam.blend with its finished look, or another file named in DAM."""
import sys, os, bpy
from math import *
from pathlib import Path
from random import Random
from mathutils import Vector as V
ROOT=Path(__file__).resolve().parents[1]
WIDE,SPP,OUT,*WANT=sys.argv[sys.argv.index('--')+1:]
WIDE,SPP,OUT=int(WIDE),int(SPP),Path(OUT).resolve()
D=bpy.data

def mesh(name,folder=ROOT):
    if name not in D.meshes:
        with D.libraries.load(str(folder/(name.split('_')[0]+'.blend'))) as (a,b): b.meshes=[name]
    return D.meshes[name]

def shoot(s,name,eye,to,lens,ratio):
    c=D.objects.get('Photographer') or D.objects.new('Photographer',D.cameras.new('Photographer'))
    if c.name not in s.collection.objects: s.collection.objects.link(c)
    c.location=eye; c.rotation_euler=(V(to)-V(eye)).to_track_quat('-Z','Y').to_euler(); c.data.lens=lens; c.data.clip_end=5000
    s.camera=c; r=s.render; r.engine='CYCLES'; r.resolution_x=WIDE; r.resolution_y=round(WIDE/ratio); r.resolution_percentage=100
    s.cycles.samples=SPP; s.cycles.max_bounces=5; s.cycles.use_denoising=True; s.cycles.denoiser='OPENIMAGEDENOISE'; s.cycles.use_adaptive_sampling=True
    r.image_settings.file_format='PNG'; r.filepath=str(OUT/(name+'.png'))
    bpy.ops.render.render(write_still=True)

# ---- in the dam's landscape
SCENES={'family','wood','old','dam'}
if SCENES&set(WANT):
    bpy.ops.wm.open_mainfile(filepath=os.getenv('DAM',str(ROOT.parent/'map-dam/map-dam.blend')))
    s=bpy.context.scene
    old={}
    if 'old' not in WANT:
        for o in D.objects:
            n=o.data.name.split('.')[0] if o.type=='MESH' else ''
            if n.endswith('_LOD0'): old.setdefault(n,[]).append(o)
        for n,os_ in old.items():
            for m in {o.data for o in os_}: m.name='stand-in '+n
            m=mesh(n)
            for o in os_: o.data=m
    bpy.context.view_layer.update()
    ground=s.objects['Dam • ground']
    ht=lambda x,y:ground.ray_cast(V((x,y,90)),V((0,0,-1)))[1].z
    staged=[]
    def put(name,x,y,turn=0,size=1.,folder=ROOT):
        if '_LOD' not in name: name+='_LOD0'
        o=D.objects.new('Staged',mesh(name,folder)); s.collection.objects.link(o)
        o.location=(x,y,ht(x,y)-(.0 if size==1 else .03)); o.rotation_euler.z=turn; o.scale=(size,)*3; staged.append(o); return o
    def clear(x,y,r):
        """Takes away what the map put there, for this picture only."""
        for o in s.objects:
            if o.type=='MESH' and (o.location.xy-V((x,y))).length<r and o.location.length>1 and o not in staged: o.hide_render=True
    COAST=ROOT.parent/'plants'

# The stage is a meadow. The camera looks south to the dam, with the sun from the right.
CX,CY=-196.,18.
def family():
    clear(CX,CY-6,24)
    at=lambda name,dx,dy,turn=0,size=1.,folder=ROOT:put(name,CX-dx,CY-dy,turn,size,folder)
    at('MapleRed_00',-9.6,12,.5); at('MapleGold_01',2.6,17.5,2.); at('Birch_00',-3.2,12.0,.3); at('Birch_02',-16.5,20,1.3,.9)
    at('Fir_00',16.2,17.5,.2); at('Citrus_00',10.2,11.5,.55,1.,COAST); at('MapleRed_02',-6.,27,1.,1.1); at('Fir_01',9.3,30,1.)
    for j,(f,dx,dy,size) in enumerate([('Bush_00',-6.2,7.4,1.05),('Bush_02',-1.2,8.6,1.0),('Bush_01',5.4,8.4,1.1),('Reed_00',1.6,7.2,1.05),('Reed_02',2.9,7.7,1.1),('Reed_01',.6,8.0,.95),
        ('Fern_00',-3.6,5.7,1.15),('Fern_01',-7.6,9.6,1.2),('Fern_02',3.2,5.2,1.1),('Moss_00',-1.9,5.4,1.2),('Moss_01',-8.6,9.9,1.3),('Moss_02',8.6,9.4,1.2),
        ('Myrtle_03',12.6,9.0,1.)]): at(f,dx,dy,j*1.3,size,COAST if f[:3]=='Myr' else ROOT)
    with D.libraries.load(str(ROOT.parent/'hero-buggy/buggy.blend')) as (a,b): b.collections=['HERO BUGGY']
    car=D.objects.new('car',None); s.collection.objects.link(car); car.instance_type='COLLECTION'; car.instance_collection=b.collections[0]
    x,y=CX-6.9,CY-4.6; car.location=(x,y,sum(ht(x+a,y+b) for a in (-1,1) for b in (-1,1))/4); car.rotation_euler.z=2.75
    r=Random(4)
    for j in range(60):
        dy=r.uniform(1.5,16); dx=r.uniform(-.62,.62)*(dy+7)*1.1
        if (dx-6.9)**2+(dy-4.6)**2>7: at('Tuft_%02d'%(j%3),dx,dy,r.uniform(0,6),r.uniform(.8,1.4))
    shoot(s,'family',(CX,CY+7,max(ht(CX,CY+7)+1.5,ht(CX,CY)+3.3)),(CX-.6,CY-12,ht(CX,CY-12)+3.0),25,1.6)

def wood():
    for name,eye,to,lens in (('wood',(152,-44,0),(170,-62,3.6),24),):
        shoot(s,name,(eye[0],eye[1],ht(*eye[:2])+2.6),(to[0],to[1],ht(*to[:2])+to[2]),lens,1.6)
def old(): wood()

def dam():
    """The road on the dam, with the far woods behind it. Every plant shows the version the game would pick at that distance."""
    cam=s.objects[os.getenv('VIEW','look-07-crest')]; count=[0]*4
    for o in list(s.objects):
        if o.type!='MESH' or not o.data.name.endswith('_LOD0'): continue
        size=max(o.scale)*sqrt(sum(V(p).length_squared for p in o.bound_box)/8)*1.78/max(1,(o.matrix_world.translation-cam.location).length)
        lod=sum(size<k for k in (.22,.085,.032)); count[lod]+=1
        if lod: o.data=mesh(o.data.name[:-1]+str(lod))
    print('VERSIONS IN USE',count)
    to=cam.location+cam.matrix_world.to_3x3()@V((0,0,-10)); shoot(s,'dam',cam.location.copy(),to,cam.data.lens,16/9)

# ---- alone on a plain background
ALONE={ # name: list of (mesh, x, y, turn), camera height, look height, width in metres, ratio
 'maple':([('MapleRed_00',0,0,.4)],3.2,4.35,9.9,1.0),
 'maple-gold':([('MapleGold_01',0,0,1.2)],3.2,4.35,9.9,1.0),
 'maple-leaves':([('MapleRed_01',0,0,.4)],6.6,5.9,6.6,1.35),
 'birch':([('Birch_00',-2.6,0,.4),('Birch_01',2.6,.8,1.7)],3.2,4.7,11.8,1.12),
 'fir':([('Fir_00',-4.3,0,.4),('Fir_01',4.3,1.,1.)],3.6,5.5,17.5,1.35),
 'reeds-and-grass':([('Reed_00',-2.1,0,.4),('Reed_01',-.4,.3,1.3),('Reed_02',1.2,0,0),('Tuft_00',2.5,-.5,0),('Tuft_01',3.5,-.1,.5),('Tuft_02',-3.3,-.5,.5)],1.7,1.02,8.0,1.9),
 'fern-and-moss':([('Fern_00',-1.75,0,.4),('Fern_01',0,.5,1.),('Fern_02',1.75,0,2.),('Moss_00',-1.55,-1.3,.2),('Moss_01',.1,-1.2,.2),('Moss_02',1.7,-1.3,1.2)],1.9,.30,5.6,1.9),
 'bushes':([('Bush_00',-2.45,0,.4),('Bush_01',0,.2,1.),('Bush_02',2.45,0,2.)],1.9,.42,7.7,2.3),
}
for i,n in enumerate(('MapleRed_00','MapleGold_00','Birch_00','Fir_00','Reed_00','Tuft_00','Fern_00','Moss_00','Bush_00')):
    w=[7.7,7.7,4.0,7.3,1.5,1.1,1.6,1.24,2.2][i]*1.16
    h=[8.9,8.9,9.5,11.3,2.2,.82,.89,.29,1.][i]
    ALONE['versions-'+n]=([(n+'_LOD%d'%k,(k-1.5)*w,0,.4) for k in range(4)],h*.55+w*.3,h*.47,w*4.1,max(1.2,w*4.1/(h*1.22)))
def alone(name):
    items,high,look,wide,ratio=ALONE[name]
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s=bpy.context.scene
    for m,x,y,t in items:
        o=D.objects.new(m,mesh(m if '_LOD' in m else m+'_LOD0')); s.collection.objects.link(o); o.location=(x,y,0); o.rotation_euler.z=t
    me=D.meshes.new('floor'); R=900; me.from_pydata([(-R,-R,0),(R,-R,0),(R,R,0),(-R,R,0)],[],[(0,1,2,3)]); o=D.objects.new('floor',me); s.collection.objects.link(o)
    m=D.materials.new('floor'); m.use_nodes=True; b=m.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value=(.60,.66,.70,1); b.inputs['Roughness'].default_value=1; b.inputs['Specular IOR Level'].default_value=0; me.materials.append(m)
    w=D.worlds.new('w'); s.world=w; w.use_nodes=True; n=w.node_tree.nodes['Background']; n.inputs[0].default_value=(.60,.78,1.,1); n.inputs[1].default_value=.75
    l=D.lights.new('sun','SUN'); l.energy=4.6; l.angle=.03; l.color=(1,.88,.70); o=D.objects.new('sun',l); s.collection.objects.link(o); o.rotation_euler=V((-.62,-.70,.66)).to_track_quat('Z','Y').to_euler()
    s.view_settings.look='AgX - Punchy'; s.view_settings.exposure=.45
    lens=70; dist=wide*lens/36
    shoot(s,name,(0,-dist,high+dist*.04),(0,0,look),lens,ratio)

for name in WANT:
    if name in ALONE: alone(name)
    else: globals()[name]()
