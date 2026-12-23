"""Large pictures on a plain background: python studio.py [name ...] [px]   -> work/studio-<name>.png    SPP sets the samples"""
import os
exec(open(os.path.dirname(os.path.abspath(__file__)) + '/start.py', encoding='utf8').read())
exec(open(os.path.join(HOME, '..', 'day-out', 'source', 'studio.py'), encoding='utf8').read())


def spare():
    """the pieces, and a crowd surfer for under the sheet"""
    O = bring(HOME + '/spare-sheets.blend', lambda n: '_LOD' not in n)
    with bpy.data.libraries.load(HOME + '/spare-sheets.blend') as (a, b): b.materials = [n for n in a.materials if n.startswith('M_SpareSheets')]
    O['cloth'] = {m.name.split('.')[0].split('_')[-1]: m for m in b.materials}
    O['arm'], O['surfers'] = surfer(LOOKS, 0)
    return O


def ghost(O, look, clip_, f, x=0, y=0, turn=0, cloth='White', sheet=True, man=True, lod=''):
    M = Matrix.Translation((x, y, 0)) @ T(r=(0, 0, turn))
    if sheet:
        for n in ('SpareSheet', 'SpareEyes', 'SpareTag'):
            m = show_mesh(O[n + lod], M, clip_, f, O['SpareGhost'])
            for i, s in enumerate(m.materials):
                if s.name.startswith('M_SpareSheets_White'): m.materials[i] = O['cloth'][cloth]
    if man:
        put_pose(O['arm'], clip_, f)
        m = frozen(next(o for o in O['surfers'] if look in o.name))
        m.transform(M)
        OUT_.append(m)


def slippers(O, x, y=0, turn=0):
    show_mesh(O['FlipFlops_Mesh'], Matrix.Translation((x, y, 0)) @ T(r=(0, 0, turn)), None, 1, O['FlipFlops'])


def ironing(O, M, f=34, stack=True, clip_='Ironing_Loop'):
    """the finished ironing ghost of level 5, with or without the new stack"""
    L = bring(ART + '/last-weapons/ghost-cars.blend', lambda n: n in ('IroningBoard', 'Ironing_Rig', 'Ironing_Mesh', 'Basket', 'Fold_1', 'Fold_2', 'Fold_3'))
    for o in L.values():
        if o.type == 'MESH': show_mesh(o, M, clip_, f, L['IroningBoard'])
    if stack:
        for o in O['SheetStack'].children_recursive:
            if o.type == 'MESH': show_mesh(o, M, clip_, f, O['SheetStack'])
    for o in L.values(): bpy.data.objects.remove(o)


def side_by_side():
    O = spare()
    L = bring(ART + '/last-weapons/ghost-cars.blend', lambda n: '_LOD' not in n)
    W = bring(ART + '/hero-buggy/buggy.blend', lambda n: n.startswith('Wheel_'))
    def car(M):
        for o in L['Ghost_Buggy'].children_recursive:
            if o.type == 'MESH': show_mesh(o, M, 'Ghost_Boo', 6, L['Ghost_Buggy'])
        for o in W.values(): show_mesh(o, M)
    car(T((-4.6, 0, 0)) @ T(r=(0, 0, 18)))
    car(T((.35, 2.0, 0)) @ T(r=(0, 0, 18)))
    for o in list(L.values()) + list(W.values()): bpy.data.objects.remove(o)
    ghost(O, 'luna', 'Spare_Boo', 7, 2.55, -1.3, -10, 'White')
    ghost(O, 'finn', 'Spare_Run', 4, 4.35, -1.1, 38, 'White')
    ghost(O, 'coco', 'Spare_Catch', 9, 6.15, -.9, -8, 'White')
    slippers(O, .9, -2.0, -14)
    picture('level-5-and-spare-sheets', 0, 9, (.35, 0, 1.45), 14.6, 2.6)


def six():
    O = spare()
    for i, (n, k, f, a, c) in enumerate((('kip', 'Spare_Boo', 7, 14, 'White'), ('coco', 'Spare_Run', 4, 36, 'Roses'), ('finn', 'Spare_Run', 10, -30, 'Picnic'), ('luna', 'Spare_Boo', 7, -6, 'Roses'), ('bo', 'Spare_Run', 4, -40, 'White'), ('june', 'Spare_Boo', 7, -14, 'Picnic'))):
        ghost(O, n, k, f, (i - 2.5) * 1.74, .5 * (i % 2), a, c)
    picture('all-six', 0, 10, (0, .1, .98), 10.9, 3.1)


def steps():
    O = spare()
    M = [(('Spare_Catch', 5), 6), (('Spare_Catch', 9), 6), (('Spare_Catch', 14), 6), (('Spare_Run', 4), 48), (('Spare_Boo', 7), 6)]
    for i, ((k, f), a) in enumerate(M): ghost(O, 'finn', k, f, (i - 3) * 1.75, 0, a)
    ghost(O, 'finn', 'Spare_Vanish', 6, 1.92 * 1.8, 0, 6, man=False)
    slippers(O, 1.92 * 1.8, 0, 6)
    slippers(O, 5.1, 0, 6)
    picture('one-spare-sheet', 0, 9, (0, 0, 1.2), 12.2, 3.6, 0)


def one(name, look, clip_, f, az, el, target, view, cloth='White'):
    def r():
        ghost(spare(), look, clip_, f, cloth=cloth)
        picture(name, az, el, target, view, 1)
    return r


def stack_():
    ironing(spare(), I4)
    picture('take-one', 20, 13, (.0, 0, .68), 1.72, 1.1)


def slippers_():
    slippers(spare(), 0)
    picture('flip-flops', -28, 32, (0, 0, .06), .78, 1.3)


def levels():
    O = bring(HOME + '/spare-sheets.blend')
    O['cloth'] = {'White': next(m for m in bpy.data.materials if m.name.startswith('M_SpareSheets_White'))}
    for i, l in enumerate(('', '_LOD1', '_LOD2')): ghost(O, '', 'Spare_Boo', 7, (i - 1) * 1.75, 0, -14, man=False, lod=l)
    picture('levels', 0, 8, (0, 0, 1.16), 5.3, 2.1, 0)


VIEWS = {'level-5-and-spare-sheets': side_by_side, 'all-six': six, 'one-spare-sheet': steps, 'take-one': stack_, 'flip-flops': slippers_, 'levels': levels,
         'boo': one('boo', 'luna', 'Spare_Boo', 7, -16, 7, (0, 0, 1.06), 2.75, 'Roses'),
         'run': one('run', 'finn', 'Spare_Run', 4, -42, 7, (0, 0, 1.0), 2.6),
         'catch': one('catch', 'coco', 'Spare_Catch', 9, -18, 7, (0, 0, 1.26), 3.0, 'Picnic'),
         'eyes': one('eyes', 'kip', 'Spare_Boo', 7, -14, 6, (0, -.2, 1.68), 1.15),
         'feet': one('feet', 'kip', 'Spare_Run', 4, -40, 10, (0, 0, .28), .95)}
go()
