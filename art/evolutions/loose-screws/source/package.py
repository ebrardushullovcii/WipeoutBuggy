"""Builds the evolution's .blend with the full and two lighter meshes, plus three .glb files: python package.py

The way the lighter meshes are thinned, the save without private paths and the export are the ones of super-weapons/source/package.py.
"""
import os

HERE = os.path.dirname(os.path.abspath(__file__))
exec(open(HERE + '/kit.py', encoding='utf8').read())
exec(open(HERE + '/content.py', encoding='utf8').read())
SUPER = os.path.join(ART, 'super-weapons', 'source')
begin()
for i, (name, piece, where) in enumerate(CONTENT):
    collection('%02d %s' % (i + 1, name)); piece().location = where
s = bpy.context.scene; s.frame_start, s.frame_end = 1, 49
for o in bpy.data.objects:
    if o.animation_data:
        for t in o.animation_data.nla_tracks: t.mute = t.name not in SHOWN
s.frame_set(17)
ATLAS = {m.name: r for m, r in ((MAT['paint'], _load(PARENT, 'regions5').R), (MAT['glow'], {}), (MAT['glass'], {}), (MAT['extra'], OWN.R))}
steps = open(os.path.join(SUPER, 'package.py'), encoding='utf8').read()
steps = steps[steps.index('DEL=list'):]
for a, b in (("LODS=globals().get('LODS',{})", ''), ("os.path.join(ROOT,'source','tidy.py')", "os.path.join(SUPER,'tidy.py')"), ('else .075)', 'else .045)'),
             ("mark=bm.verts.layers.int.new('keep');", "mark=bm.verts.layers.int.new('keep');painted=lambda bm,g,uv,own,me=me:keeps(me,g,uv);")):
    assert a in steps, a
    steps = steps.replace(a, b)


def keeps(me, g, uv):
    """Eyes and lettering are never thinned."""
    for f in {f for v in g for f in v.link_faces}:
        r = ATLAS[me.materials[f.material_index].name.split('.')[0]]; x = sum(l[uv].uv.x for l in f.loops) / len(f.loops) * 2048; y = (1 - sum(l[uv].uv.y for l in f.loops) / len(f.loops)) * 2048
        if any(k in r and r[k][0] < x < r[k][0] + r[k][2] and r[k][1] < y < r[k][1] + r[k][3] for k in SHARP): return True
    return False


exec(steps)
