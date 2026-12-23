"""Models the dam's plants and saves one blend per family. See ../README.md for the export-only path."""
import sys, json, bpy
from functools import partial
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(ROOT/'source'),str(ROOT),str(ROOT.parent/'plants/source')]   # forms.py is shared with the coast's plants
from forms import *
import trees, ground, export

FAMILIES={'MapleRed':(trees.red,3),'MapleGold':(trees.gold,3),'Birch':(trees.birch,3),'Fir':(trees.fir,2),
          'Reed':(ground.reed,3),'Tuft':(ground.tuft,3),'Fern':(ground.fern,3),'Moss':(ground.moss,3),'Bush':(ground.bush,3)}
kit=json.loads((ROOT/'source/kit.json').read_text('utf8'))
D=bpy.data
# How much to brighten each far version so it has the color of the full one. Measured by match.py.
MATCH=ROOT/'source/match.json'
match=json.loads(MATCH.read_text('utf8')) if MATCH.exists() else {}

def build(family):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene=bpy.context.scene
    scene.unit_settings.system='METRIC'
    scene.name=family
    mat=D.materials.new('Sunbreak_Foliage')                 # the same single material as on the coast
    mat.use_nodes=True
    nt=mat.node_tree
    color=nt.nodes.new('ShaderNodeVertexColor')
    color.layer_name='Dye'
    color.location=(-420,240)
    bs=nt.nodes['Principled BSDF']
    bs.inputs['Roughness'].default_value=.56
    bs.inputs['Specular IOR Level'].default_value=.3         # as in the game
    nt.links.new(color.outputs[0],bs.inputs['Base Color'])
    maker,count=FAMILIES[family]
    levels=[]
    for name in ['LOD0','LOD1','LOD2','LOD3']+(['Trunks'] if family in ('MapleRed','MapleGold','Birch','Fir') else []):
        c=D.collections.new(name)
        scene.collection.children.link(c)
        c.hide_viewport=c.hide_render=name!='LOD0'
        levels.append(c)
    spacing=max(kit['%s_%02d'%(family,j)][1] for j in range(count))*1.26
    counts=[]
    def part(name,f,collection,material,j):
        obj=D.objects.new(name,f.mesh(name,material))
        obj.location.x=(j-.5*(count-1))*spacing
        collection.objects.link(obj)
        return obj
    for j in range(count):
        base='%s_%02d'%(family,j)
        row=[]
        for lod in range(4):
            f,solids=maker(j,lod,kit[base])
            gain=match.get(family,{}).get(str(lod),(1,1,1))
            trunk=.11 if solids else -1                     # the bark already has the right color
            f.rgba=[(*[min(1,x*g) for x,g in zip(c,gain)],c[3]) if c[3]>trunk else c for c in f.rgba]
            obj=part(base+'_LOD%d'%lod,f,levels[lod],mat,j)
            obj.data.calc_loop_triangles()
            row.append(len(obj.data.loop_triangles))
            if lod==0:
                obj.asset_mark()
                for k,solid in enumerate(solids):
                    part('UCX_%s_%02d'%(base,k),solid,levels[4],None,j).display_type='WIRE'
        counts.append(row)
    print('BUILT',family,counts,flush=True)
    bpy.context.preferences.filepaths.save_version=0
    bpy.ops.wm.save_as_mainfile(filepath=str(ROOT/(family+'.blend')),compress=True)

if __name__=='__main__':
    for name in export.args() or FAMILIES:
        build(name)
