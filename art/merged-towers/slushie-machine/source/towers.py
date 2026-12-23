"""Riptide and Brain Freeze themselves, built by their own scripts in water-cannon and freezer. Nothing is written there.

Their scripts make a few big pieces. borrow() cuts out what has to move by itself (pupils, lids, brows), leaves out what the merge replaces,
and puts everything in its new place, a bit bigger. Both keep their own paint, which is packed in their .blend files.
"""
import os

from mathutils import Matrix, Vector as V

import bpy

SIDE, GROW = 9.0, 1.10                              # each stands on the middle of its square
RIPTIDE = Matrix.Translation((-SIDE, 0, 0)) @ Matrix.Scale(GROW, 4)      # from the axes of the old tower to this one
PENGUIN = Matrix.Translation((SIDE, 0, 0)) @ Matrix.Scale(GROW, 4)


class Raw(dict):
    """What finish() of the old scripts would have made: only the numbers."""


def swap(code, *pairs):
    for a, b in pairs:
        assert code.count(a) == 1, (code.count(a), a)
        code = code.replace(a, b)
    return code


def run(path, until, pairs, name):
    """Runs an old build script up to a line. MARK(label, side, pivot) in the swapped text starts a new piece."""
    code = open(path, encoding='utf8').read()
    code = swap(code[:code.index(until)], ('bpy.ops.wm.read_factory_settings(use_empty=True)', ''), *pairs)
    marks, pieces = [], {}
    g = {'__name__': name, '__file__': path}

    def mark(label, side=0, pivot=None):
        marks.append((label + ('' if not side else '_L' if side > 0 else '_R'), len(g['fs']), pivot))

    def finish(title, origin, parent=None):
        cuts = marks if marks and marks[0][1] == 0 else [(title, 0, None)] + marks
        for k, (label, a, pivot) in enumerate(cuts):
            b = cuts[k + 1][1] if k + 1 < len(cuts) else len(g['fs'])
            piece = pieces.setdefault(label, dict(vs=[], fs=[], uvs=[], sm=[], pivot=pivot or origin))
            loop = sum(len(f) for f in g['fs'][:a])
            seen = {}
            for f, smooth in zip(g['fs'][a:b], g['sm'][a:b]):
                for i in f:
                    if i not in seen:
                        seen[i] = len(piece['vs'])
                        piece['vs'].append(g['vs'][i].copy())
                piece['fs'].append([seen[i] for i in f])
                piece['sm'].append(smooth)
                piece['uvs'] += g['uvs'][loop:loop + len(f)]
                loop += len(f)
        marks.clear()
        return Raw()
    g['MARK'] = mark
    here = os.getcwd()
    at = code.index('\nstart()\n')                  # the helpers are defined, nothing is built yet
    exec(compile(code[:at], path, 'exec'), g)
    g['finish'] = finish
    exec(compile('\n' * code[:at].count('\n') + code[at:], path, 'exec'), g)
    os.chdir(here)
    return pieces, g['M']


def maps(blend, folder):
    """The painted maps of a finished tower, taken out of its .blend."""
    os.makedirs(folder, exist_ok=True)
    if all(os.path.exists('%s/%s.png' % (folder, n)) for n in ('Enamel', 'Salt')): return
    with bpy.data.libraries.load(blend) as (there, here): here.images = [n for n in there.images if n in ('Enamel.png', 'Salt.png')]
    for i in here.images:
        with open('%s/%s' % (folder, i.name.split('.')[0] + '.png'), 'wb') as f: f.write(i.packed_file.data)
        bpy.data.images.remove(i)


def place(pieces, material, matrix, names, parts):
    """names: piece -> (new name, bone)"""
    from math import radians
    for old, (name, bone) in names.items():
        p = pieces[old]
        pivot = matrix @ V(p['pivot'])
        me = bpy.data.meshes.new(name)
        me.from_pydata([matrix @ v - pivot for v in p['vs']], [], p['fs'])
        me.materials.append(material)
        me.polygons.foreach_set('use_smooth', p['sm'])
        me.uv_layers.new(name='UVMap').data.foreach_set('uv', [c for q in p['uvs'] for c in q])
        me.update()
        me.set_sharp_from_angle(angle=radians(50))
        o = bpy.data.objects.new(name, me)
        bpy.context.scene.collection.objects.link(o)
        o.location = pivot
        parts[name] = (o, bone)


def borrow(art, work, parts):
    maps(art + '/water-cannon/water-cannon.blend', work + '/riptide')
    maps(art + '/freezer/freezer.blend', work + '/freezer')
    pieces, paint = run(art + '/water-cannon/source/build.py', "print('TOTAL'", (
        ("os.path.join(SRC,'work/'+f+'.png')", repr(work + '/riptide/') + "+f+'.png'"),
        ('lat(O,Z,[(.83,1.46)', "MARK('tank')\nlat(O,Z,[(.83,1.46)"),
        ('for z,r,h,c in [(1.48,1.88', "MARK('dock')\nfor z,r,h,c in [(1.48,1.88"),
        (' ball(q,(.353,.383,.124)', " MARK('pupil',side,q)\n ball(q,(.353,.383,.124)"),
        (' ball(p+W*.455', " MARK('brow',side,p+W*.455+n*.10)\n ball(p+W*.455"),
        (' # rear service roundel', " MARK('gun')"),
        ('# loaded water meniscus', "MARK('water')\n#")), 'riptide')
    place(pieces, paint, RIPTIDE, {
        '01 • Dock and accumulator': ('RT_Feet', 'root'), 'dock': ('RT_Dock', 'root'), '02 • Slew carriage [Z]': ('RT_Carriage', 'riptide_turn'),
        '03 • Riptide nozzle [X]': ('RT_Bottle', 'riptide_tilt'), 'gun': ('RT_Barrel', 'riptide_tilt'),
        'pupil_L': ('RT_Pupil_L', 'riptide_pupil_L'), 'pupil_R': ('RT_Pupil_R', 'riptide_pupil_R'), 'brow_L': ('RT_Brow_L', 'riptide_brow_L'), 'brow_R': ('RT_Brow_R', 'riptide_brow_R')}, parts)
    scarf = [("(-1.26,1.616,9.188),(-3.1,2.981,8.58),(-3.68,2.62,10.72-i*1.11),(-5.449+i*.82,2.277,10.27-i*1.265)",     # the wind blows the other way, or the scarf ends up in the cup
              "(1.26,1.616,9.188),(3.1,2.981,8.58),(3.68,2.62,10.72-i*1.11),(5.449-i*.82,2.277,10.27-i*1.265)"),
             ('rod(a,a-X*.21', 'rod(a,a+X*.21'), ('ball((-1.854,1.839,9.26)', 'ball((1.854,1.839,9.26)')]
    pieces, paint = run(art + '/freezer/source/build.py', '# B1 •', (
        ("os.path.join(D,'work/'+f+'.png')", repr(work + '/freezer/') + "+f+'.png'"),
        ('C=Z*11.53\n', "C=Z*11.53\nMARK('neck');MARK('head',0,Z*9.0)\n"),
        (' ball(t,(.385,.504,.148)', " MARK('pupil',i,t)\n ball(t,(.385,.504,.148)"),
        (' rows=[]\n for j in range(8):\n  b=j*1.554/7', " MARK('lid',i,q+g*.90+n*.12)\n rows=[]\n for j in range(8):\n  b=j*1.554/7"),
        (' for j in range(3):\n  ball(p+u*i*(.702', " MARK('head')\n for j in range(3):\n  ball(p+u*i*(.702"),
        ('# long windblown scarf tails', "MARK('scarf')\n#"),
        ('# beak socket', "MARK('head')\n#"), *scarf), 'freezer')
    pieces['Cap_Beanie']['pivot'] = V((0, 0, 13.3))
    place(pieces, paint, PENGUIN, {
        'Core_Icebox': ('BF_Fridge', 'root'), 'Core_Penguin_Yaw': ('BF_Neck', 'root'), 'scarf': ('BF_Scarf', 'root'), 'head': ('BF_Head', 'penguin_head'), 'Cap_Beanie': ('BF_Beanie', 'penguin_cap'),
        'pupil_L': ('BF_Pupil_L', 'penguin_pupil_L'), 'pupil_R': ('BF_Pupil_R', 'penguin_pupil_R'), 'lid_L': ('BF_Lid_L', 'penguin_lid_L'), 'lid_R': ('BF_Lid_R', 'penguin_lid_R')}, parts)
