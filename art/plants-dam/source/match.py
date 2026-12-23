"""Measures the average color and the outline of every distance version, and writes the correction for build.py.
python source/match.py [fix]   Then run build.py again. Values close to 1.00 mean that nobody sees the switch."""
import sys, json, bpy, tempfile
import numpy as np
from math import *
from pathlib import Path
from mathutils import Vector as V
ROOT=Path(__file__).resolve().parents[1]; D=bpy.data
bpy.ops.wm.read_factory_settings(use_empty=True)
s=bpy.context.scene; r=s.render; r.engine='CYCLES'; s.cycles.samples=16; s.cycles.max_bounces=3; s.cycles.use_denoising=False; r.film_transparent=True
r.resolution_x=r.resolution_y=96; r.image_settings.file_format='OPEN_EXR'; r.image_settings.color_mode='RGBA'
w=D.worlds.new('w'); s.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(.55,.75,1,1)
l=D.lights.new('sun','SUN'); l.energy=4; l.color=(1,.88,.68); sun=D.objects.new('sun',l); s.collection.objects.link(sun)
c=D.objects.new('c',D.cameras.new('c')); c.data.type='ORTHO'; s.collection.objects.link(c); s.camera=c
file=Path(tempfile.mkdtemp())/'x.exr'; r.filepath=str(file)
def look(me):
    o=D.objects.new('x',me); s.collection.objects.link(o)
    size=max(max(abs(v) for v in p) for p in o.bound_box); mid=V((0,0,sum(p[2] for p in o.bound_box)/8)); total=np.zeros(4)
    c.data.ortho_scale=size*2.1
    for a in (0,2.1,4.2):
        for turn in (.7,2.6):                                              # sun behind the camera and against it
            d=V((sin(a),-cos(a),.22)); c.location=mid+d*size*6; c.rotation_euler=(-d).to_track_quat('-Z','Y').to_euler()
            sun.rotation_euler=V((sin(a+turn),-cos(a+turn),.62)).to_track_quat('Z','Y').to_euler()
            bpy.ops.render.render(write_still=True)
            im=D.images.load(str(file)); px=np.array(im.pixels).reshape(-1,4); D.images.remove(im); total+=px.sum(0)
    D.objects.remove(o); return total[:3]/total[3],total[3]
out={}
old=json.loads((ROOT/'source/match.json').read_text()) if (ROOT/'source/match.json').exists() else {}
for f in sorted(ROOT.glob('*.blend')):
    with D.libraries.load(str(f)) as (a,b): b.meshes=[m for m in a.meshes if m.endswith(('_00_LOD0','_00_LOD1','_00_LOD2','_00_LOD3','_01_LOD0','_01_LOD1','_01_LOD2','_01_LOD3'))]
    got={m.name:look(m) for m in b.meshes}; out[f.stem]={}
    for lod in (1,2,3):
        k=np.mean([got['%s_%02d_LOD0'%(f.stem,i)][0]/got['%s_%02d_LOD%d'%(f.stem,i,lod)][0] for i in (0,1)],0); q=np.mean([got['%s_%02d_LOD%d'%(f.stem,i,lod)][1]/got['%s_%02d_LOD0'%(f.stem,i)][1] for i in (0,1)])
        out[f.stem][str(lod)]=[round(float(x*y),3) for x,y in zip(k,old.get(f.stem,{}).get(str(lod),(1,1,1)))]
        print('MATCH %-10s LOD%d color off by %s  outline %.2f'%(f.stem,lod,k.round(2),q),flush=True)
if 'fix' in sys.argv: (ROOT/'source/match.json').write_text('{\n'+',\n'.join(' "%s": %s'%(k,json.dumps(v)) for k,v in out.items())+'\n}\n')
