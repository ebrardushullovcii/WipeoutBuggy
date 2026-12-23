"""Builds everything for The Drop: ../the-drop.blend, and lighter versions in ../the-drop-light.blend. One unit is one metre, Z up.

  python build.py          with Blender as a Python module (pip install bpy), about half a minute"""
from water import *
import json

OUT = os.path.abspath(HERE + '/..')


def materials():
    """Same names and numbers as the finished map. 'Redwater foam' is the only new one."""
    m = dict(paint=painted('Redwater enamel', .98, .42, 0, .014), water=painted('Redwater drop', 0, .06, .45), foam=painted('Redwater foam', 0, .62, .2)); return m


def everything():
    s = bpy.context.scene; s.name = 'The Drop'; s.unit_settings.system = 'METRIC'; s.render.fps = FPS; m = materials(); rigs = []; link = lambda n, b, k: (lambda o: (s.collection.objects.link(o), o)[1])(bpy.data.objects.new(n, b.save(n, m[k])))
    rigs.append(make(m['paint'])); still = [link('Regatta boat %d afloat' % k, boat(k), 'paint') for k in range(1, 9)]
    rigs += [wake(m['foam'], m['water']), crown(m['water']), slurp(m['water'], m['foam']), spring(m['water'], m['paint'])]
    still += [link(n, b, 'paint') for n, b in (('Sign • next drop today', today()), ('Regatta start • now', banner()), ('Regatta stand • today', notice()), ('Regatta flag • now', flag()))]; return rigs, still


def tidy(path):
    for f in list(bpy.data.fonts): bpy.data.fonts.remove(f)
    for o in bpy.context.scene.objects:
        if o.type == 'MESH': o['solid'] = 1 if o.name.startswith('Boat wave ramp') else 0
    bpy.ops.outliner.orphans_purge(do_recursive=True); bpy.context.preferences.filepaths.save_version = 0; bpy.ops.wm.save_as_mainfile(filepath=path, compress=True)


if __name__ == '__main__':
    rigs, still = everything(); tidy(OUT + '/the-drop.blend'); full = {o.name: tris(o.data) for o in bpy.context.scene.objects if o.type == 'MESH'}; T = {n: [k] for n, k in full.items()}
    for o in [o for o in bpy.context.scene.objects if o.type == 'MESH']:
        a = () if o.name.startswith(('Slurp', 'Sand spring', 'Drop crown')) else (.42, .14) if o.name == 'Rower' else (.5,) if full[o.name] > 1500 else (.5, .25) if full[o.name] > 400 and 'boat' not in o.name else (.6,)
        for i, k in enumerate(a):                                       # water that turns by a third needs all its points, and there's only one of it
            q = lighter(o, k, o.name + '_LOD%d' % (i + 1)); T[o.name].append(tris(q.data))
    for o in [o for o in bpy.context.scene.objects if o.type == 'MESH' and '_LOD' not in o.name] + [o for o in bpy.context.scene.objects if o.type == 'ARMATURE' and o.name not in ('Regatta rower', 'Boat wave')]: bpy.data.objects.remove(o)
    for a in list(bpy.data.actions): bpy.data.actions.remove(a) if not a.name.startswith(('Rower', 'Boat')) else None
    tidy(OUT + '/the-drop-light.blend'); json.dump(T, open(HERE + '/../work/triangles.json', 'w'), indent=1)
    for n, k in T.items(): print('%-28s' % n, k)
