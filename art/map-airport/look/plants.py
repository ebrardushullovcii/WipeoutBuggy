"""The airport's plants: the dam's and the coast's own plants in new colours. The shapes, their lighter versions and the wind stay the same.

  python look/plants.py       writes plants/*.blend, which look.py places and Game/Tools/export_plants.py exports

None of them has a solid trunk: the trees all stand outside the fence, where the game has already turned the car round, and you drive through the rest."""
import os, sys
from pathlib import Path
HERE = Path(__file__).resolve().parent; sys.path[:0] = [str(HERE)]; os.chdir(HERE.parent)
from tools import *
rgb1 = lambda c: np.array(list(bytes.fromhex(c))) / 255.
# new name: file, old name, how many, colours from shade to light for each variant
CROWN = {'Blossom': ('../plants-dam/MapleRed.blend', 'MapleRed', 3, (('b83f78', 'f77fa8', 'ffbfd2'), ('c95a86', 'ff9dba', 'ffd9e0'), ('a83a74', 'ee6b9c', 'ffaac6'))), 'Poplar': ('../plants-dam/Birch.blend', 'Birch', 3, (('2a8a63', '5fc479', 'b2e27c'), ('23806a', '4fb888', '9fdf9a'), ('3a9458', '77cc68', 'c8ea7c'))),
         'Azalea': ('../plants-dam/Bush.blend', 'Bush', 3, (('b93a70', 'f9709c', 'ffc0d0'), ('2f8a62', '5fc07c', 'b6e683'), ('d06a2a', 'ffa53c', 'ffe07a'))), 'Meadow': ('../plants-dam/Tuft.blend', 'Tuft', 3, (('2f8f5e', '74c564', 'd2ee86'), ('2a8a66', '5fbf74', 'b8e884'), ('3f9a58', '8ccd62', 'e6f08c'))),
         'Tulip': ('../plants/Poppy.blend', 'Poppy', 6, (('d9466e', 'ff86a8', 'ffc4d2'), ('e8862a', 'ffc23c', 'ffe88a'), ('d9512e', 'ff8638', 'ffbe70'), ('d98a9c', 'ffd9d6', 'fff6ea'), ('c23a6a', 'f9605f', 'ffa79a'), ('e0a02c', 'ffd84a', 'fff2a0')))}
Path('plants').mkdir(exist_ok=True)
for new, (file, old, n, ramps) in CROWN.items():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    with bpy.data.libraries.load(str(Path(file).resolve())) as (a, b): b.meshes = [m for m in a.meshes if m.startswith(old + '_') and int(m.split('_')[1]) < n]
    mat = bpy.data.materials.new('Airport plants'); mat.use_nodes = True; mat.use_backface_culling = False; nt = mat.node_tree; bs = nt.nodes['Principled BSDF']; c = nt.nodes.new('ShaderNodeVertexColor'); c.layer_name = 'Dye'; nt.links.new(c.outputs[0], bs.inputs['Base Color']); bs.inputs['Roughness'].default_value = .56
    for me in b.meshes:
        me.name = me.name.replace(old, new); i = int(me.name.split('_')[1]); d = me.color_attributes['Dye'].data; q = np.empty(len(d) * 4, 'f'); d.foreach_get('color', q); q = q.reshape(-1, 4); s_ = np.clip(q[:, :3], 0, 1) ** (1 / 2.2)
        paint = q[:, 0] > q[:, 1] * 1.02 if new == 'Tulip' else np.ones(len(q), bool) if new == 'Meadow' else q[:, 3] > .02
        if new in ('Blossom', 'Azalea'): paint |= (s_[:, 0] > 2.2 * s_[:, 1])                  # the shaded undersides of the crown don't move, but belong to it
        l = s_ @ np.array([.4, .5, .1]); lo, hi = np.percentile(l[paint], [6, 95]); t = np.clip((l - lo) / (hi - lo), 0, 1)[:, None]; A, B_, C_ = map(rgb1, ramps[i]); r = np.where(t < .5, A + (B_ - A) * t * 2, B_ + (C_ - B_) * (t * 2 - 1)); q[paint, :3] = (r ** 2.2)[paint]; d.foreach_set('color', q.ravel())
        me.materials.clear(); me.materials.append(mat); o = bpy.data.objects.new(me.name, me); bpy.context.scene.collection.objects.link(o); o.location = (i * 10, int(me.name[-1]) * 10, 0); me.color_attributes.active_color = me.color_attributes['Dye']
    bpy.context.preferences.filepaths.save_version = 0; bpy.ops.wm.save_as_mainfile(filepath=str(Path('plants', new + '.blend').resolve()), compress=True); print(new, len(b.meshes), 'meshes')
