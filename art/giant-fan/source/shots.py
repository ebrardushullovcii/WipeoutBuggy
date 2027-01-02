"""Final renders. blender -b --factory-startup -P shots.py -- PCT SPP OUTDIR shot   (one shot per run)"""
import sys,os
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import stage,bpy
from math import *
from mathutils import Vector as V
pct,spp,out,shot=sys.argv[sys.argv.index('--')+1:][:4]
S=stage.load(int(pct),int(spp),shot=='action');B=bpy.data.objects
if shot=='hero':stage.beach(S)
elif shot=='top':stage.beach(S,11.5,((-19,10,2.4),(20.5,8.6,-1.8)),py=8.5)
elif shot.startswith('path'):stage.beach(S,9.5,((-37,13,2.7),(37.5,12,-2.4),(-12.5,9,1.8),(14,10,-1.6)),py=12)
import build
build.show('base')
for o in build.lib.PARTS.values():o.hide_render=True
def label(t,loc,size,mat):
    c=bpy.data.curves.new('Label','FONT');c.body=t;c.font=bpy.data.fonts.load(os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','..','screens','fonts','ArchivoBlack-Regular.ttf'));c.size=size;c.align_x='CENTER';c.extrude=.06;c.bevel_depth=.02
    o=B.new('Label',c);o.location=loc;o.rotation_euler=(radians(62),0,0);c.materials.append(bpy.data.materials[mat]);S.s.collection.objects.link(o)
if shot=='hero':
    build.place('base',(0,0,0),0,-14,7,14)
    S.root.location=(-6.3,-3.6,0);S.root.rotation_euler.z=radians(14);S.car.hide_render=False
    stage.camera(S,(-11,-25,3.0),(-1.0,-.25,7.15),32)
if shot.startswith('path'):
    S.car.hide_render=True;k=shot[-1];stage.col('Tag','203648');stage.col('Tag2','f04b26')
    for i in range(6):
        x=(i-2.5)*10.1
        build.place(f'h{i+1}t0' if k=='h' else f'h0t{i+1}',(x,0,0),30 if k=='h' else 20,0,4,9*i)
        m='Tag2' if i in(2,5) else 'Tag';label(str(i+1),(x*.79,-19,.25),2.5,m);label(build.upgrades.NAMES[k.upper()][i],(x*.735,-24,.3),.84,m)
    stage.camera(S,(0,-92,9.5),(0,0,9.7),52,turn=False,dof=32)
    for l in('Surf bounce','Edge'):B[l].data.energy*=2.2;B[l].data.size*=2;B[l].location.z+=8
if shot=='top':
    S.car.hide_render=True
    build.place('h6t2',(-12.4,1.2,0),16,0,6,10);build.place('base',(0,-1.5,0),0,8,8,10);build.place('h2t6',(12.4,1.2,0),-14,0,6,68)
    stage.camera(S,(0,-31,45),(0,2.6,7.4),39,dof=16)
if shot=='action':exec(open(stage.SRC+'/action.py').read())
stage.shoot(S,os.path.join(stage.SRC,out,shot+'.png'))
