"""Writes the models of the dam's finale as GLB files for bake_finale.py. Run by Import-Finale.ps1.

  blender -b --factory-startup -P export_finale.py -- <art folder> <output folder> [file ...]

The .blend files themselves never change.
"""
import json, math, os, sys
import bpy
from mathutils import Matrix

DAM, KING = 'map-dam/pieces/', 'bosses/surfer-king/'
# What the GLB is called, then the .blend, then the only meshes it needs. Nothing means all of them.
FILES = {
    'breaking-wave': (DAM + 'breaking-wave/breaking-wave', None),
    'last-ride': (DAM + 'last-ride/last-ride', None),
    'passengers': (DAM + 'last-ride/surfer-last-ride', None),
    'dam-burst': (DAM + 'dam-burst/dam-burst', ('DamLeak_LOD1', 'DamBurst_LOD1')),
    'plughole': (DAM + 'plughole-whirlpool/plughole-whirlpool', ('PlugholeWhirl_LOD1', 'PlugholeToys_LOD1')),
    'king': (KING + 'surfer-king', None),
    'kings-board': (KING + 'kings-board', None),
    'kings-ride-wave': (KING + 'kings-ride-wave', None),
    'car-boards': ('car-boards/car-boards', None),
    # The new cars. The hay bale comes along because it's painted in its points too.
    'lawnmower-board': ('lawnmower/lawnmower-board', None),
    'bumper-car-board': ('bumper-car/bumper-car-board', None),
    'swan-boat-board': ('swan-boat/swan-boat-board', None),
    'stretch-limo-board': ('stretch-limo/limo-board', None),
    'dragster-board': ('dragster/dragster-board', None),
    # Pipe Dream's surprises beside the road
    'pipe-tub': ('race-canyon/pieces/bathtub/bathtub', None),
    'sneaky-firs': ('race-canyon/pieces/sneaking-forest/sneaking-forest', None),
    'toll-booth': ('race-canyon/pieces/toll-booth/toll-booth', None),
    'hay-bale': ('lawnmower/hay-bale', ('HayBale',)),
}


def passengers(art):
    """The five new clips belong to Kip. The other five share his bones, so they move over into his skeleton."""
    rig = bpy.data.objects['surfer-dam']; own = set(bpy.data.objects); look = next(o for o in own if o.type == 'MESH').data.materials[0]
    with bpy.data.libraries.load(os.path.join(art, 'surfers/crowd-dam/surfer-dam.blend')) as (there, here):
        here.objects = [n for n in there.objects if n.endswith('_LOD0') and 'kip' not in n]
    for o in [o for o in bpy.data.objects if o not in own and o.type == 'MESH']:
        bpy.context.scene.collection.objects.link(o); o.parent = rig; o.data.materials[0] = look
        for m in o.modifiers:
            if m.type == 'ARMATURE': m.object = rig


def bather(art):
    """Kip sits in Pipe Dream's bathtub. He hangs on its bone, so his piece goes wherever the tub's goes, and his clips get the tub's names."""
    folder = os.path.join(art, 'race-canyon/pieces/bathtub'); seat = json.load(open(os.path.join(folder, 'bathtub.json'), encoding='utf8'))['seat']; tub = bpy.data.objects['Pipe Tub rig']; own = set(bpy.data.objects)
    with bpy.data.libraries.load(os.path.join(folder, 'surfer-bathtub.blend')) as (there, here): here.objects = [n for n in there.objects if n.startswith('surfer-')]
    for o in set(bpy.data.objects) - own:
        bpy.context.scene.collection.objects.link(o)
        if o.type != 'ARMATURE': continue
        bone = tub.data.bones[seat['bone']]; o.parent, o.parent_type, o.parent_bone = tub, 'BONE', seat['bone']
        o.matrix_parent_inverse = (bone.matrix_local @ Matrix.Translation((0, bone.length, 0))).inverted()
        o.matrix_basis = Matrix.Translation((seat['x'], seat['y'], seat['z'])) @ Matrix.Rotation(math.radians(seat['yaw']), 4, 'Z') @ Matrix.Scale(seat['scale'], 4)
        for t in o.animation_data.nla_tracks: t.name = t.name.replace('_Rider', '')
        for rig in (tub, o):  # the tub starts a thousand times too small, inside the pipe. Nothing may be written down in that size
            for t in rig.animation_data.nla_tracks: t.mute = True
            for b in rig.pose.bones: b.matrix_basis = Matrix()


def main(art, out, only):
    os.makedirs(out, exist_ok=True)
    for name, (path, meshes) in FILES.items():
        if only and name not in only: continue
        bpy.ops.wm.open_mainfile(filepath=os.path.join(art, path + '.blend'))
        if name == 'passengers': passengers(art)
        if name == 'pipe-tub': bather(art)
        used = [o for o in bpy.data.objects if o.type == 'MESH' and (not meshes or o.name in meshes)]
        if meshes and len(used) != len(meshes): raise SystemExit(f'{name}: wanted {meshes}, found {[o.name for o in used]}')
        bpy.ops.object.select_all(action='DESELECT'); n = 0
        for o in used:
            for x in (o, o.parent):
                if x and x.name in bpy.context.view_layer.objects: x.hide_viewport = False; x.hide_set(False); x.select_set(True)
            n += len(o.data.polygons)
        # Every painted piece keeps its paint in the layer Dye.
        for o in used:
            i = o.data.color_attributes.find('Dye')
            if i >= 0: o.data.color_attributes.active_color_index = o.data.color_attributes.render_color_index = i
        painted = any(o.data.color_attributes.find('Dye') >= 0 for o in used)
        bpy.ops.export_scene.gltf(filepath=os.path.join(out, name + '.glb'), export_format='GLB', use_selection=True, export_yup=True, export_animations=True, export_animation_mode='NLA_TRACKS',
                                  export_force_sampling=True, export_apply=False, export_vertex_color='ACTIVE' if painted else 'NONE', export_all_vertex_colors=False)
        print('FINALE', name, len(used), 'meshes', n, 'faces', round(os.path.getsize(os.path.join(out, name + '.glb')) / 1e6, 1), 'MB')


if __name__ == '__main__':
    given = sys.argv[sys.argv.index('--') + 1:]
    main(given[0], given[1], given[2:])
