"""Last part of children.py: bakes the clips and writes urchins.blend and the GLBs."""
L.bake(child, CLIPS, 'Urchin_Sleep')
L.bake(sis, S_CLIPS, 'Sister_Idle')
sis.location.x = 5
near = [child] + [m[0] for n, (r, m, _) in MESH.items() if r is child]
SMALL['Urchin_Yellow'][0].hide_render = True                               # it lies in the same place as the other one, on the same bones
SMALL['Urchin_Yellow'][0].hide_viewport = True
bags['Urchin_Beanbag'][0].location.x, bags['Urchin_Beanbag_Popped'][0].location.x = 14, 26
strap.location.x = -2
L.folder('Small urchins', near)
L.folder('Big Sister', [sis, sis_meshes[0]])
L.folder('Beanbag', [m[0] for m in bags.values()])
L.folder('Seat belt', [strap])
for k in (1, 2): L.folder('Lighter LOD%d' % k, [m[k] for _, m, _ in MESH.values() if len(m) > k], False)
seats = []
for k, (at, turn, size) in enumerate(RIDE):                                # in the space of the buggy
    o = bpy.data.objects.new('Seat_%d' % (k + 1), None)
    o.empty_display_type, o.empty_display_size = 'ARROWS', .3
    o.location, o.rotation_euler, o.scale = at, (0, 0, radians(turn)), (size,) * 3
    s.collection.objects.link(o)
    seats.append(o)
L.folder('Seats on the buggy', seats, False)
s.frame_start, s.frame_end = 1, 60
for o in list(bpy.data.objects):
    if o.name not in s.objects: bpy.data.objects.remove(o)
for m in list(bpy.data.meshes) + list(bpy.data.materials):
    if not m.users: (bpy.data.meshes if isinstance(m, bpy.types.Mesh) else bpy.data.materials).remove(m)
bpy.ops.outliner.orphans_purge(do_recursive=True)
for i in bpy.data.images:                                                  # half the size of the tower's own maps is plenty for small things
    if i.size[0]:
        i.scale(i.size[0] // 2, i.size[1] // 2)
        i.pack()
tidy = {'__name__': 'tidy', '__file__': 'x'}
exec(open(ART + '/super-weapons/source/tidy.py', encoding='utf8').read(), tidy)
tidy['tidy_save'](HOME + '/urchins.blend')
for rig in (child, sis):
    rig.location.x = 0
    for t in rig.animation_data.nla_tracks: t.mute = False
for m in bags.values(): m[0].location.x = 0
strap.location.x = 0
SMALL['Urchin_Yellow'][0].hide_viewport = False
for k in (0, 1, 2):
    e = '-lod%d' % k if k else ''
    L.export(HOME + '/urchin-small%s.glb' % e, [child] + [m[k] for m in SMALL.values()], k == 0)
    L.export(HOME + '/urchin-sister%s.glb' % e, [sis, sis_meshes[k]], k == 0)
    L.export(HOME + '/urchin-beanbag%s.glb' % e, [m[k] for m in bags.values()])
L.export(HOME + '/urchin-seatbelt.glb', [strap])
print('OUT saved urchins')
