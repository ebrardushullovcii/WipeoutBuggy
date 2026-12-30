"""One light palm for the page, with its colours in the corners. python palm.py <Palm.blend> <out folder>"""
import bpy, json, os, sys
src, out = sys.argv[1:3]
bpy.ops.wm.open_mainfile(filepath=os.path.abspath(src)); me = bpy.data.objects['Palm_00_LOD1'].data; me.calc_loop_triangles(); d = me.color_attributes['Dye']; P, C = [], []
top = max(v.co.z for v in me.vertices)
for t in me.loop_triangles:
    for l, v in zip(t.loops, t.vertices):
        c = me.vertices[v].co; P += [round(c.x / top, 4), round(c.z / top, 4), round(-c.y / top, 4)]; C += [round(x, 3) for x in d.data[l if d.domain == 'CORNER' else v].color[:3]]
json.dump(dict(p=P, c=C), open(os.path.join(out, 'palm.json'), 'w'), separators=(',', ':')); print(len(P) // 9, C[:6])
