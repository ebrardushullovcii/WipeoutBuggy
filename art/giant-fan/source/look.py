# quick look-dev: blender -b --factory-startup -P look.py -- PCT SPP state view[,view]
import sys,os
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import stage,bpy
from math import *
from mathutils import Vector as V
a=sys.argv[sys.argv.index('--')+1:]
S=stage.load(int(a[0]),int(a[1]));stage.beach(S)
import build
states=a[2].split(',')
if 'flip' in a:                                    # paint every backwards face red
    m=bpy.data.materials.new('flip');m.use_nodes=True;n=m.node_tree.nodes;k=m.node_tree.links.new;g=n.new('ShaderNodeNewGeometry');e=n.new('ShaderNodeEmission');x=n.new('ShaderNodeMix');x.data_type='RGBA'
    x.inputs[6].default_value=(.35,.4,.45,1);x.inputs[7].default_value=(1,0,0,1);k(g.outputs['Backfacing'],x.inputs[0]);k(x.outputs[2],e.inputs[0]);k(e.outputs[0],n['Material Output'].inputs[0])
    for o in build.lib.PARTS.values():
        for q in range(len(o.data.materials)):o.data.materials[q]=m
for st in states:
    parts=build.show(st)
    ty,tz=build.pose(yaw=0,nod=4)
    for v in a[3].split(','):
        S.car.hide_render=v not in('hero',)
        S.root.location=(-6.4,-3.2,0);S.root.rotation_euler.z=radians(20)
        if v=='hero':build.pose(18,5);stage.camera(S,(-13,-24,2.84),(-.6,-.25,7.3),31)
        if v=='front':stage.camera(S,(0,-30,7),(0,0,8.9),32)
        if v=='q':build.pose(0,5);stage.camera(S,(15,-22,9),(0,0,9),29)
        if v=='side':stage.camera(S,(30,-2,8),(0,-.5,8.2),36)
        if v=='rear':stage.camera(S,(-14,22,12),(0,0,8.2),33)
        if v=='top':build.pose(-20,6);stage.camera(S,(10,-11,31),(0,-.45,7.4),36)
        if v=='face':stage.camera(S,(5,-15,12.5),(0,-1,11.2),40)
        if v=='up':build.pose(0,0);stage.camera(S,(11,-20,19),(0,0,14.2),34)
        if v=='back':build.pose(0,0);stage.camera(S,(-16,24,13),(0,0,9),30)
        if v=='full':build.pose(0,3);stage.camera(S,(16,-30,11),(0,0,10.2),33)
        if v=='jaw':build.pose(0,0);stage.camera(S,(6,-15,13.5),(0,-3.5,8.6),45)
        if v=='low':stage.camera(S,(5,-12,4.5),(0,-1,2.9),38)
        stage.shoot(S,f'{stage.SRC}/work/{"flip" if "flip" in a else "look"}_{st}_{v}.png')
