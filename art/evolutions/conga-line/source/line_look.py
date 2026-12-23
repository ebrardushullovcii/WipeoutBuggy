"""Check picture of the line: python line_look.py -> work/line.png. Four moments of the same six dancers, the third one a tower breaker"""
import os
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'kit.py'), encoding='utf8').read())
exec(open(os.path.join(HERE, 'sheet.py'), encoding='utf8').read())
begin(); collection('Look')
def get(file, clipname, f):
    with bpy.data.libraries.load(ROOT + '/' + file) as (a, b): b.objects = a.objects
    for o in b.objects: COL.objects.link(o)
    play(clipname); bpy.context.scene.frame_set(f); bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get()
    m = [bpy.data.meshes.new_from_object(o.evaluated_get(dg)) for o in b.objects if o.type == 'MESH']
    for o in b.objects: bpy.data.objects.remove(o)
    return m
frames = [int(a) for a in sys.argv[1:]] or [1, 20, 42, 90]
views = []
for i, f in enumerate(frames):
    q = [('surfer-conga.blend', 'Surfer_Conga_First', 0), ('surfer-conga.blend', 'Surfer_Conga', .70), ('surfer-conga.blend', 'Surfer_Conga', 1.40), ('breaker-conga.blend', 'Breaker_Conga', 2.48), ('surfer-conga.blend', 'Surfer_Conga', 3.48), ('surfer-conga.blend', 'Surfer_Conga', 4.18)]
    for file, c, y in q:
        for m in get(file, c, f):
            o = bpy.data.objects.new('v%d_x' % i, m); COL.objects.link(o); o.location = (0, y, 0)
    views += ['x:1:62:8:0,2,1.1:5.4:v%d_' % i]
sheet(2, views, WORK + '/line.png', 800)
