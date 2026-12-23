"""Run with Blender. See ../README.md for the export-only path."""
import sys, json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(ROOT/'source'),str(ROOT)]
from canopy import *
from meadow import patch
from canyon import agave,cactus,scatter
from functools import partial
import export

families={
    'Agave':(agave,['Heliconia %d'%i for i in range(6)]),
    'Saguaro':(cactus,['Prickly pear %d'%i for i in range(3)]),
    'Scatter':(scatter,['Loose']*6),
    'Poppy':(partial(patch,kind='Poppy'),['Island poppies %d'%i for i in range(7)]),
    'Oats':(partial(patch,kind='Oats'),['Sea oats %d'%i for i in range(4)]),
    'Dune':(partial(patch,kind='Dune'),['Dune carpet %02d'%i for i in range(14)]),
    'Myrtle':(myrtle,['Wax myrtle %d'%i for i in range(4)]),
    'Citrus':(citrus,['Calamansi']*3),
    'Palm':(palm,['Coconut • wind %d'%i for i in range(5)]),
    'Heliconia':(heliconia,['Heliconia %d'%i for i in range(6)]),
}
kit=json.loads((ROOT/'source/kit.json').read_text('utf8'))
kit['Loose']=[0,.55,.22,.1,-.05,.05]
D=bpy.data

def build(family):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene=bpy.context.scene
    scene.unit_settings.system='METRIC'
    scene.name=family
    mat=D.materials.new('Sunbreak_Foliage')
    mat.use_nodes=True
    nt=mat.node_tree
    color=nt.nodes.new('ShaderNodeVertexColor')
    color.layer_name='Dye'
    color.location=(-420,240)
    bs=nt.nodes['Principled BSDF']
    bs.inputs['Roughness'].default_value=.56
    nt.links.new(color.outputs[0],bs.inputs['Base Color'])
    def group(name):
        c=D.collections.new(name)
        scene.collection.children.link(c)
        c.hide_viewport=c.hide_render=name!='LOD0'
        return c
    levels=[group('LOD%d'%i) for i in range(1 if family=='Scatter' else 4)]
    collision=group('Trunks')
    maker,keys=families[family]
    spacing=max(kit[key][1] for key in keys)*1.26
    def part(name,f,collection,material):
        obj=D.objects.new(name,f.mesh(name,material))
        obj.location.x=(j-.5*(len(keys)-1))*spacing
        collection.objects.link(obj)
        obj['source_mesh']=key
        return obj
    for j,key in enumerate(keys):
        base='%s_%02d'%(family,j)
        for lod,group in enumerate(levels):
            f,solids=maker(j,lod,kit[key])
            obj=part(base+'_LOD%d'%lod,f,group,mat)
            if lod==0:
                obj.asset_mark()
                for k,solid in enumerate(solids):
                    box=part('UCX_%s_%02d'%(base,k),solid,collision,None)
                    box.display_type='WIRE'
    for screen in D.screens:
        for area in screen.areas:
            if area.type=='VIEW_3D':
                space=area.spaces.active
                space.overlay.show_overlays=False
                space.shading.color_type='VERTEX'
                space.shading.show_cavity=True
                region=space.region_3d
                region.view_distance=spacing*len(keys)*.86
                region.view_location=(0,0,kit[key][-1]*.46)
                region.view_rotation=V((0,1,-.37)).to_track_quat('-Z','Y')
    bpy.context.preferences.filepaths.save_version=0
    bpy.ops.wm.save_as_mainfile(filepath=str(ROOT/(family+'.blend')),compress=True)

if __name__=='__main__':
    for name in export.args() or families:
        build(name)
        export.pack(ROOT/(name+'.blend'))
