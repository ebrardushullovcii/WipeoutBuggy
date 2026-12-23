"""Photograph reimported geometry on the actual south shore. Does not save the map."""
import bpy,sys
from mathutils import Vector as V
from pathlib import Path
from math import pi
from random import Random
ROOT=Path(__file__).resolve().parents[1]
args=sys.argv[sys.argv.index('--')+1:]
scale=int(args.pop(0))
bpy.ops.wm.read_factory_settings(use_empty=True)
D=bpy.data
s=bpy.context.scene
with D.libraries.load(str(ROOT.parent/'map-coast/map-coast.blend')) as (source,data):
    data.objects=[n for n in source.objects if n.startswith(('Sunbreak • ground','Switchback','Keepers trail','Cumulus','Sea breeze','Reef • tide','Pelagic','Boathouse','Reef breaks','Skerry','Sunbreak Light'))]
    data.worlds=['Trades']
for o in data.objects:
    s.collection.objects.link(o)
s.world=D.worlds['Trades']
ground=D.objects['Sunbreak • ground']
cam=D.objects.new('Driver',D.cameras.new('Driver'))
cam.data.clip_end=1500
s.collection.objects.link(cam)
s.camera=cam
s.render.engine='CYCLES'
s.cycles.samples=4 if scale<1000 else 14
s.cycles.max_bounces=3
s.cycles.use_denoising=True
s.view_settings.look='AgX - Medium High Contrast'
s.view_settings.exposure=-.37
s.render.resolution_percentage=100
bpy.context.view_layer.update()
staged=[]
def pos(x,y,h=0):
    return ground.ray_cast(V((x,y,99)),V((0,0,-1)))[1]+V((0,0,h))
def plant(key,x,y,r=0,size=1,drop=.04):
    if key.endswith(tuple(str(i) for i in range(10))) and '_' in key and ' ' not in key:
        key+='_LOD0'
        if key not in D.meshes:
            bpy.ops.import_scene.gltf(filepath=str(ROOT/(key+'.glb')))
            obj,=bpy.context.selected_objects
            obj.data.name=key
            bpy.data.objects.remove(obj,do_unlink=True)
    elif key not in D.meshes:
        kit='race-coast' if key.startswith('Prickly') else 'map-coast'
        with D.libraries.load(str(ROOT.parent/kit/'kit.blend')) as (source,data):
            data.meshes=[key]
    o=D.objects.new('Specimen',D.meshes[key])
    o.location=pos(x,y,-drop)
    if key.startswith(('Poppy','Oats','Dune','Sea oats','Island poppies')):
        normal=ground.ray_cast(V((x,y,99)),V((0,0,-1)))[2]
        o.rotation_euler=normal.to_track_quat('Z','Y').to_euler()
        o.rotation_euler.rotate_axis('Z',r)
    else:
        o.rotation_euler.z=r
    o.scale=(size,)*3
    staged.append(o)
    s.collection.objects.link(o)
def shoot(name,eye,target,lens,ratio=1.86,ortho=None):
    cam.location=eye
    cam.rotation_euler=(target-eye).to_track_quat('-Z','Y').to_euler()
    cam.data.lens=lens
    cam.data.type='ORTHO' if ortho else 'PERSP'
    if ortho: cam.data.ortho_scale=ortho
    s.render.resolution_x=scale
    s.render.resolution_y=round(scale/ratio)
    s.render.filepath=str(ROOT/'renders'/(name+'.png'))
    bpy.ops.render.render(write_still=True)
    for o in staged:
        D.objects.remove(o,do_unlink=True)
    staged.clear()
def pair(family,old,index,space,dist,height,lens,rot=0,x=-44,y=-55):
    plant(old,x+space,y,rot)
    plant('%s_%02d'%(family,index),x-space,y,rot)
    aim=x-1.7 if family=="Palm" else x
    shoot(family,pos(x,y+dist,3),pos(aim,y,height),lens)
for name in args:
    if name=='Palm':
        pair(name,'Coconut • wind 0',0,5.55,21,5.65,23,pi*.84,-46,-57)
    if name=='Heliconia':
        pair(name,'Heliconia 4',4,1.17,4.2,.83,37,.15)
    if name=='Citrus':
        pair(name,'Calamansi',0,4.23,16,3.9,29,.55,-44,-55)
    if name=='Myrtle':
        pair(name,'Wax myrtle 3',3,1.65,5.4,.71,33,.1)
    if name=='Poppy':
        pair(name,'Island poppies 5',5,1,3,.29,33,x=-77,y=-35)
    if name=='Oats':
        pair(name,'Sea oats 3',3,.96,3,.32,33,x=-77,y=-35)
    if name=='Dune':
        pair(name,'Dune carpet 03',3,1.85,4.5,.29,23,x=-77,y=-35)
    if name=='Agave':
        pair(name,'Heliconia 3',3,1.13,4,.74,36)
    if name=='Saguaro':
        pair(name,'Prickly pear 0',0,2.05,10.8,2.55,33,.32)

def coast_plot(x,y):
    """Metres right and away from a camera looking south."""
    def add(family,j,dx,dy,size=1,r=0):
        plant('%s_%02d'%(family,j),x-dx,y-dy,r,size)
    return add

def garden():
    add=coast_plot(-74,-24)
    add('Palm',4,-4.08,15.1,.99,.41)
    add('Citrus',2,2.28,14.6,.95,-.43)
    add('Saguaro',1,5.72,10.8,1.12,.25)
    add('Saguaro',2,8.69,12.5,.62,-.26)
    add('Myrtle',2,-3.72,9.46,1.34)
    add('Myrtle',1,-5.61,10.8,.88)
    add('Heliconia',3,-1.53,8.35,1.49,.315)
    add('Heliconia',5,-3.19,7.49,.83,1.68)
    add('Agave',0,3.42,7.9,1.43)
    add('Agave',2,4.91,8.9,.89,1.2)
    add('Myrtle',0,1.08,9.63,.82)
    add('Heliconia',2,-.05,10.5,.97)
    add('Poppy',5,-1.36,5.91,1.32,.76)
    add('Poppy',1,.056,6.32,1.07,2.48)
    add('Oats',3,1.64,5.92,1.54)
    add('Dune',7,-3.2,6.46,.87,.92)
    add('Dune',5,2.48,7.55,.76,.85)
    add('Oats',1,-.16,7.94,1.18)
    add('Poppy',0,1.55,8.08,.92,.3)
    add('Dune',6,-1.03,7.52,.85,.22)
    add('Dune',3,3.24,6,.79,1.15)
    add('Dune',4,-3.88,8.32,.84,.19)
    add('Poppy',3,4.74,7.36,.79,.46)

def grove():
    add=coast_plot(-46,-39)
    rng=Random(850)
    for j,(dx,dy,size,r) in enumerate([
        (-7.4,7.3,1.31,.45),(-5.8,10.1,.88,2.92),(-8.7,14.4,1.13,1.96),
        (-5.18,16.4,.66,2.73),(-7.39,21.3,.84,1.18),(-8.72,17.5,.82,3.5),
        (6.4,8.32,1.1,1.4),(7.15,13.56,.91,2.04),(9.72,11.4,1.43,.65),
        (5.65,18.4,1.16,.56),(7.4,21.38,.72,4.94),(10,16.77,1.12,5.44),
        (-5.3,27.4,.69,.26),(-8.17,26.8,.77,3.3)]):
        add('Palm',j%5,dx,dy,size,r)
        for k in range(4):
            px=dx+rng.uniform(-1.88,1.88)
            py=dy+rng.uniform(-2.1,2.1)
            if k==0:add('Myrtle',j%4,px,py,rng.uniform(.81,1.4),r)
            if k==1:add('Heliconia',j%6,px,py,rng.uniform(.86,1.48),r)
            if k>=2:add('Dune',(j+k)%14,px,py,rng.uniform(.84,1.21),r)
    for side in [-1,1]:
        for j in range(32):
            dy=rng.uniform(3.75,25)
            dx=side*(rng.uniform(2.62,5.47)+.032*dy)
            family,count=rng.choice([('Oats',4),('Poppy',7),('Dune',14)])
            add(family,rng.randrange(count),dx,dy,rng.uniform(.69,1.15),rng.random()*6.28)
        add('Heliconia',4,side*4.53,6.44+side*.51,1.23+side*.13,side*.37)
        add('Myrtle',2,side*5.84,7.86,1.17,side*.89)
        add('Poppy',5,side*2.68,4.94,.97,side*.69)

if 'family' in args:
    garden()
    shoot('family',pos(-74,-22.1,4.1),pos(-74,-36,3.1),21.4,1.49)
if 'grove' in args:
    grove()
    shoot('grove',pos(-46,-39,3),pos(-46,-57,4.63),21,1.71)
if 'above' in args:
    garden()
    shoot('above',V((-74,-35.8,52)),V((-74,-35.8,4)),38,1.35,25)
