# Posed, frozen figures for pictures. exec it with bpy, ART, OURS and DEST at hand. It only reads the finished files.
CREW = {}; DONE = {}
def crew(path, who='', place=''):
    if path not in CREW:
        with bpy.data.libraries.load(path) as (a, b): b.objects = [n for n in a.objects if n.startswith(('surfer', 'tire_loose'))]; b.actions = list(a.actions); names = list(a.actions)
        O = {o.name.split('.')[0]: o for o in b.objects if o}; c = bpy.data.collections.new('cast'); bpy.context.scene.collection.children.link(c)
        for o in O.values(): c.objects.link(o); o.hide_set(False); o.hide_viewport = False; o.hide_render = True
        if place == 'desert' and who == 'rubber':       # his blue and white rings
            for n in [n for o in O.values() if o.type == 'MESH' for m in o.data.materials for n in m.node_tree.nodes if n.type == 'TEX_IMAGE' and 'ORM' not in n.image.name]: n.image = bpy.data.images.load(ART + '/new-enemies/source/maps/NewEnemies_Desert.png', check_existing=True)
        CREW[path] = next(o for o in O.values() if o.type == 'ARMATURE'), O, dict(zip(names, b.actions))
    return CREW[path]
FILE = lambda who, place: OURS + '/tire-roller%s.blend' % dict(coast='', desert='-desert', dam='-dam')[place] if who == 'roller' else ART + ('/new-enemies/rubber.blend' if place != 'dam' else '/new-enemies-dam/rubber-dam.blend') if who == 'rubber' else ART + '/surfers/' + dict(coast='crowd/surfer-crowd', desert='crowd-desert/surfer-desert', dam='crowd-dam/surfer-dam')[place] + '.blend'
def figure(who, place, clip, f, d=0):
    """who: roller, rubber or one of the six looks. Gives the frozen meshes, with the spiral eyes when the game shows them"""
    key = (who, place, clip, f, d)
    if key not in DONE:
        arm, O, A = crew(FILE(who, place), who, place); k = arm.animation_data_create(); k.use_nla = False; k.action = A[clip]; k.action_slot = A[clip].slots[0]
        for p in arm.pose.bones: p.matrix_basis.identity()
        bpy.context.scene.frame_set(int(f)); bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get(); names = ['surfer-%s_LOD%d' % ('tire' if who == 'roller' else who, d)]
        if who == 'roller' and d < 3 and (clip in ('Tire_Dizzy', 'Tire_Down') and (clip != 'Tire_Down' or f > 24) or clip == 'Tire_Wobble' and f > 40): names.append('surfer-tire-dizzy_LOD%d' % d)
        DONE[key] = [bpy.data.meshes.new_from_object(O[n].evaluated_get(dg), depsgraph=dg) for n in names]
    return DONE[key]
def jpg(name):
    """a small copy for the repo, under 400 KB"""
    q = bpy.context.scene; s = q.render.image_settings; keep = s.file_format, q.view_settings.view_transform, q.view_settings.look, q.view_settings.exposure; s.file_format = 'JPEG'; v = q.view_settings; v.view_transform = 'Standard'; v.look = 'None'; v.exposure = 0; i = bpy.data.images.load(DEST + name + '.png'); out = OURS + '/renders/' + name + '.jpg'
    for k in range(94, 30, -4):
        s.quality = k; i.save_render(out)
        if os.path.getsize(out) < 395000: break
    print('JPG', name, k, os.path.getsize(out) // 1000, 'KB'); bpy.data.images.remove(i); s.file_format, v.view_transform, v.look, v.exposure = keep
