"""Big Phony and Brain Freeze themselves, built by their own scripts in decoy-tower and freezer. Nothing is written there.

Brain Freeze's script makes a few big pieces. borrow() cuts out what has to move by itself (pupils, lids, the fridge door) and opens up the fridge.
Big Phony's script already makes one piece per moving part. Both get their new place and size, and keep their own paint.
"""
import os
import sys

from mathutils import Matrix, Vector as V

import bpy

PENGUIN = Matrix.Translation((9, 0, 0)) @ Matrix.Scale(1.10, 4)                 # from the axes of the old tower to this one
PHONY_SIZE, PHONY_UP = 1.35, 4.85                                               # he stands in his cone, so he sits higher
PHONY = Matrix.Translation((-9, 0, PHONY_UP)) @ Matrix.Scale(PHONY_SIZE, 4)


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


CASING = """
def casing_():
    # the old casing is a solid block. This one has a hole behind the door
    w,d,k=4.52/2,4.05/2,.42
    hole,back=1.86,1.35
    ring_=[(-w+k*(1-cos(t)),-d+k*(1-sin(t))) for t in [pi/2*q/4 for q in range(5)]]
    left=[(-hole,-d)]+ring_[::-1]
    poly=[(-hole,back),(-hole,-d)]+[(x,y) for x,y in ring_[::-1]]+[(x,-y) for x,y in ring_]+[(-x,-y) for x,y in ring_[::-1]]+[(-x,y) for x,y in ring_]+[(hole,-d),(hole,back)]
    slab(Z*4.228,X,Y,Z,poly[::-1],5.77,aqua)
    for z,h in ((1.62,.56),(6.86,.50)):box(Z*z+F*.42,(3.9,3.1,h),aqua,.02)
    for s_ in (-1,1):box(Z*4.278+F*1.994+X*s_*1.985,(.25,5.468,.236),blue,.05,(X,Z,F))
    for z in (1.71,6.88):box(Z*z+F*1.994,(4.0,.30,.236),blue,.05,(X,Z,F))
casing_()
"""


def freezer(art, work, parts):
    maps(art + '/freezer/freezer.blend', work + '/freezer')
    scarf = [("(-1.26,1.616,9.188),(-3.1,2.981,8.58),(-3.68,2.62,10.72-i*1.11),(-5.449+i*.82,2.277,10.27-i*1.265)",     # the wind blows the other way, or the scarf ends up in the pipe
              "(1.26,1.616,9.188),(3.1,2.981,8.58),(3.68,2.62,10.72-i*1.11),(5.449-i*.82,2.277,10.27-i*1.265)"),
             ('rod(a,a-X*.21', 'rod(a,a+X*.21'), ('ball((-1.854,1.839,9.26)', 'ball((1.854,1.839,9.26)')]
    pieces, paint = run(art + '/freezer/source/build.py', '# beanie\n', (
        ("os.path.join(D,'work/'+f+'.png')", repr(work + '/freezer/') + "+f+'.png'"),
        ('box(Z*4.228,(4.52,4.05,5.77),aqua,.35,radius=.691)\n', CASING),
        ('box(Z*4.278+F*1.994,(4.21,5.468,.236),blue,.062,(X,Z,F),.53)\n', "MARK('door',0,V((2.04,-2.36,4.3)))\n"),
        ('for z,h,m in [(1.606,.235,deep)', "MARK('fridge')\nfor z,h,m in [(1.606,.235,deep)"),
        ('p=Z*4.872+F*2.373-X*1.573\n', "MARK('door')\np=Z*4.872+F*2.373-X*1.573\n"),
        ('p=Z*.773+F*1.957\n', "MARK('fridge')\np=Z*.773+F*1.957\n"),
        ('C=Z*11.53\n', "C=Z*11.53\nMARK('head',0,Z*9.0)\n"),
        (' ball(t,(.385,.504,.148)', " MARK('pupil',i,t)\n ball(t,(.385,.504,.148)"),
        (' rows=[]\n for j in range(8):\n  b=j*1.554/7', " MARK('lid',i,q+g*.90+n*.12)\n rows=[]\n for j in range(8):\n  b=j*1.554/7"),
        (' for j in range(3):\n  ball(p+u*i*(.702', " MARK('head')\n for j in range(3):\n  ball(p+u*i*(.702"),
        ('# long windblown scarf tails', "MARK('scarf')\n#"),
        ('# beak socket', "MARK('head')\n#"), *scarf), 'freezer')
    place(pieces, paint, PENGUIN, {
        'Core_Icebox': ('BF_Feet', 'root'), 'fridge': ('BF_Fridge', 'root'), 'door': ('BF_Door', 'fridge_door'), 'Core_Penguin_Yaw': ('BF_Neck', 'root'), 'scarf': ('BF_Scarf', 'root'), 'head': ('BF_Head', 'penguin_head'),
        'pupil_L': ('BF_Pupil_L', 'penguin_pupil_L'), 'pupil_R': ('BF_Pupil_R', 'penguin_pupil_R'), 'lid_L': ('BF_Lid_L', 'penguin_lid_L'), 'lid_R': ('BF_Lid_R', 'penguin_lid_R')}, parts)


PHONY_ARMS = {}         # side: shoulder, elbow, wrist, fingers, back of the hand. In the axes of this tower


def phony(art, parts, hands):
    """hands: side -> (wrist, elbow points to, fingers, palm) at rest, in the axes of this tower."""
    folder = art + '/decoy-tower/source'
    before = set(bpy.data.objects), list(sys.path)
    g = {'__name__': 'phony', '__file__': folder + '/build.py'}
    exec(compile(open(folder + '/build.py', encoding='utf8').read(), 'build.py', 'exec'), g)
    sys.path[:] = before[1]
    P, where = g['P'], g['WM']
    size, back = PHONY_SIZE, PHONY.inverted()
    todo = [('BP_Body', 'BP_Body', 'phony_body', where['BP_Body']), ('BP_Mouth', 'BP_Mouth', 'phony_mouth', where['BP_Mouth']), ('BP_Mouth_Wow', 'BP_Wow', 'phony_wow', where['BP_Mouth_Wow'])]
    for s, n in ((-1, 'L'), (1, 'R')):                                  # L is at -X here, like on his own tower
        todo += [('BP_%s_%s' % (k, n), 'BP_%s_%s' % (k, n), 'phony_%s_%s' % (k.lower(), n), where['BP_%s_%s' % (k, n)]) for k in ('Eye', 'Lid', 'Brow')]
        wrist, pole, fingers, palm = hands[n]
        m = g['arm'](s, back @ V(wrist), V(pole), V(fingers), V(palm))
        names = ('Upper', 'Fore', 'Hand')
        todo += [('BP_%s_%s' % (k, n), 'BP_%s_%s' % (k, n), 'phony_%s_%s' % (k.lower(), n), q) for k, q in zip(names, m)]
        PHONY_ARMS[n] = [PHONY @ q.to_translation() for q in m] + [-(m[2].to_3x3() @ V((0, 0, 1))), m[2].to_3x3() @ V((0, 1, 0))]
    for old, name, bone, m in todo:
        me = P[old].data.copy()
        me.name = name
        pivot = PHONY @ m.to_translation()
        me.transform(Matrix.Translation(-pivot) @ PHONY @ m)
        o = bpy.data.objects.new(name, me)
        bpy.context.scene.collection.objects.link(o)
        o.location = pivot
        parts[name] = (o, bone)
    for o in list(bpy.data.objects):
        if o not in before[0] and o not in [q for q, _ in parts.values()]: bpy.data.objects.remove(o)


def borrow(art, work, parts, hands):
    freezer(art, work, parts)
    phony(art, parts, hands)
