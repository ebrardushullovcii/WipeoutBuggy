"""Which boss comes back halfway in new clothes, and what changes on him. export_boss_clothes.py and bake_boss_clothes.py read it.

The boss himself stays in art/bosses. A map only brings a small .blend with the new parts, on his bones (vertex groups with their names) and called like his own: KK_S01_Moon_Bowl shows in damage steps 0 and 1.
Solid parts have plain materials without a picture. They take the nearest colour in the boss's own picture. Parts whose material is called "... glass" are see-through: their colour and how solid they are sit in the points, in a layer called Dye.
In the game he's called like the coast's with the map behind it: King0Moon. CrowdClothes.cpp looks for that name."""
import re

# boss: in art/bosses. parts: in art. Both without .blend. kind and look: as in Common.ps1. on: as in clothes.py. off: his own parts that he takes off.
# picture: (the name of his own picture in his .blend, the same picture in new colours, in art). Then all of him wears that one on this map, and the new parts may use it as well.
# again: one of his own parts under another name, moved by so many metres. That way a part can sit higher in some damage steps only. Put its old name in off, too.
BOSSES = {
    'king-moon': dict(boss='surfer-king/surfer-king', parts='map-moon/boss/king-moon', kind='SurferKing', look='King', on='Moon', off='KK_S[0-3]_Wig|KK_S0_Crown|KK_S13_Crown|KK_S23_Three_Hairs',
                      again=[('KK_S0_Crown', 'KK_S0_Moon_Crown', (0, 0, .92)), ('KK_S13_Crown', 'KK_S1_Moon_Crown', (0, 0, .92)), ('KK_S13_Crown', 'KK_S3_Moon_Crown', (0, 0, 0)), ('KK_S23_Three_Hairs', 'KK_S0123_Moon_Hairs', (0, 0, 0))]),
    'van-corn': dict(boss='surf-van', parts='map-corn/boss/van-corn', kind='SurfVan', look='Van', on='Corn'),
    'captain-ship': dict(boss='kite-captain', parts='map-ship/clothes/captain/captain-ship', kind='KiteCaptain', look='Captain', on='Ship', picture=('kite-captain_color', 'map-ship/clothes/captain/source/maps/captain-ship-color.jpg')),
    'tiny-airport': dict(boss='board-giant', parts='map-airport/airport-boss/tiny-airport', kind='BoardGiant', look='Giant', on='Airport', off=r'BG_S\d+_(Board_.*|Necklace)'),
}


def dress(name, art):
    """In Blender: opens the boss and changes his clothes. Returns his skeleton. Nothing is saved."""
    import bpy, os
    how = BOSSES[name]; bpy.ops.wm.open_mainfile(filepath=os.path.join(art, 'bosses', how['boss'] + '.blend'), load_ui=False)
    scene = bpy.context.scene; objects = bpy.data.objects; rig = next(o for o in scene.objects if o.type == 'ARMATURE')
    for old, new, by in how.get('again', ()):
        o = objects[old].copy(); o.data = o.data.copy(); o.name = new; objects[old].users_collection[0].objects.link(o)
        for v in o.data.vertices: v.co = v.co + o.matrix_world.to_3x3().inverted() @ type(v.co)(by)
    gone = [o for o in scene.objects if re.fullmatch(how.get('off', ''), o.name)]
    if not gone and how.get('off'): raise SystemExit(f'{name}: nothing to take off')
    for o in gone: bpy.data.objects.remove(o)
    with bpy.data.libraries.load(os.path.join(art, how['parts'] + '.blend')) as (a, b): b.objects = list(a.objects)
    for o in b.objects:
        if o.type != 'MESH': continue
        lost = {g.name for g in o.vertex_groups} - {q.name for q in rig.data.bones}
        if lost: raise SystemExit(f'{name}: {o.name} hangs on bones he does not have: {sorted(lost)}')
        scene.collection.objects.link(o); o.parent = rig
        for m in o.modifiers:
            if m.type == 'ARMATURE': m.object = rig
    if how.get('picture'):
        old, file = how['picture']; new = bpy.data.images.load(os.path.join(art, file)); same = [i for i in bpy.data.images if i != new and (i.name == old or os.path.basename(i.filepath.replace('\\', '/')) == os.path.basename(file))]
        if not any(i.name == old for i in same): raise SystemExit(f'{name}: he has no picture called {old}')
        for i in same: i.user_remap(new)
    return rig
