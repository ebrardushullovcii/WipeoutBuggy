"""A level from above with its worst spots marked.

    python overview.py Coast ../../work/drive out.jpg [marks.json]

marks.json is a list of dicts with nr, x and y in Blender metres. Without it, the first 12 spots of report.py are marked. Needs bpy 5.3 and Pillow.
"""
import json, os, sys
import bpy
from mathutils import Vector
from PIL import Image, ImageDraw, ImageFont

REPO = os.path.normpath(os.path.dirname(os.path.abspath(__file__)) + '/../..')


def main(name, work, out, marks=None):
    d = json.load(open(f"{work}/{name.split('@')[0]}.json")); marks = json.load(open(marks)) if marks else [dict(nr=s['rank'], x=s['x'], y=s['y']) for s in json.load(open(f'{work}/{name}-spots.json'))['spots'][:12]]
    if d.get('route'): p = d['route']['points']; low, high = ([f(q[i] for q in p) + a for i in (0, 1)] for f, a in ((min, -70), (max, 70)))  # a race: only the land around its road
    else: low, high = d['low'][:2], d['high'][:2]
    bpy.ops.wm.open_mainfile(filepath=f"{REPO}/{d['blend']}", load_ui=False); s = bpy.context.scene; r = s.render; wide, tall = high[0] - low[0], high[1] - low[1]
    r.engine = 'CYCLES'; s.cycles.samples = 12; s.cycles.use_denoising = True; s.cycles.max_bounces = 3; r.resolution_percentage = 100; r.resolution_x = 1800; r.resolution_y = round(1800 * tall / wide); r.image_settings.file_format = 'JPEG'; r.image_settings.quality = 90; r.use_border = False
    if '@' in name:
        for o in bpy.data.objects:
            if ('water' in o.name.lower() or 'lake' in o.name.lower()) and o.type == 'MESH' and abs(o.matrix_world.translation.z + max(v[2] for v in o.bound_box) - d['water']) < 1: o.location.z += float(name.split('@')[1]) - d['water']
    cam = bpy.data.objects.new('Above', bpy.data.cameras.new('Above')); s.collection.objects.link(cam); s.camera = cam; c = cam.data; c.type = 'ORTHO'; c.ortho_scale = max(wide, tall); c.clip_end = 2000; cam.location = Vector(((low[0] + high[0]) / 2, (low[1] + high[1]) / 2, 260)); cam.rotation_euler = (0, 0, 0)
    r.filepath = os.path.abspath(out); bpy.ops.render.render(write_still=True)
    im = Image.open(out).convert('RGB'); k = im.width / wide; draw = ImageDraw.Draw(im); font = ImageFont.load_default(26); placed = []
    for m in marks:
        x, y = (m['x'] - low[0]) * k, (high[1] - m['y']) * k; draw.ellipse((x - 9, y - 9, x + 9, y + 9), outline='white', width=6); draw.ellipse((x - 8, y - 8, x + 8, y + 8), outline='#d3123a', width=4)
        if any(n == m['nr'] and abs(x - a) + abs(y - b) < 90 for n, a, b in placed): continue  # one number for spots that lie together
        placed.append((m['nr'], x, y)); a, b = x + 26, y - 26; draw.line((x + 6, y - 6, a, b), fill='white', width=3); draw.ellipse((a - 4, b - 38, a + 38, b + 4), fill='#d3123a', outline='white', width=3); draw.text((a + 17, b - 17), str(m['nr']), fill='white', font=font, anchor='mm')
    im.save(out, quality=90)


if __name__ == '__main__': main(sys.argv[1], *map(os.path.abspath, sys.argv[2:]))
