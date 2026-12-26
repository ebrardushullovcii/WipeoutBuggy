"""Builds every moving piece of the corn field into pieces/corn-pieces.blend. Game/Tools/export_pieces.py then writes the .glb beside it.

  python pieces/source/build.py      from art/map-corn, with Blender's Python module 5.3.1"""
from rig import *


def models():
    from combine import combine, wheel, leg, car_bale, hay_bale
    from critics import critics, card, board
    from animals import crow, hen, pig
    from king import assistant
    return [combine(), wheel(), leg(), car_bale(), hay_bale(), critics(), *[card(n) for n in range(1, 11)], board(), crow(), hen(), pig(), assistant()]


def main():
    bpy.ops.wm.read_factory_settings(use_empty=True); s = bpy.context.scene; s.render.fps = FPS; s.name = 'Corn pieces'; mat = county_paint(); x = 0.; total = 0
    for m in models():
        P = [v for p, _, _ in m.parts.values() for v in p.v]; w = max(p.x for p in P) - min(p.x for p in P); o, rig = m.build(mat); (rig or o).location.x = x + w / 2; x += w + 2.
        o.data.name = m.name; total += m.count(); print('PIECE', m.name, m.count(), 'triangles', len(m.parts), 'bones', ' '.join('%s:%.1fs' % (n, c[0]) for n, c in m.clips.items()), flush=True)
    paint_all()
    for f in list(bpy.data.fonts): f.use_fake_user = False; bpy.data.fonts.remove(f)
    bpy.ops.outliner.orphans_purge(do_recursive=True); os.makedirs('pieces/work', exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath('pieces/corn-pieces.blend'), compress=True, relative_remap=True)
    print('OUT', total, 'triangles', os.path.getsize('pieces/corn-pieces.blend') // 1000, 'KB')


if __name__ == '__main__': main()
