NE, WI = 'evolutions/nest-egg/nest-egg.blend', 'weapons-and-items/weapons.blend'
def E(clip_, f, M=I4): return [(still(NE, n, clip_, f), M) for n in ('NestEgg_Mesh', 'NestEgg_Chute')]
def R_(f, M=I4): return [(still(NE, 'Recruit_Mesh', 'Recruit_March', f), M)]
def machine(M=I4): return [((lambda me, o: (me.transform(o.matrix_basis), me)[1])(o.data.copy(), o), M) for o in (lib(WI)['DuckDispenser_' + k] for k in ('Body', 'Globe', 'Crank'))]
VIEWS.update({
    'group': (lambda: E('Egg_Wait', 20, T((-.05, 0, 0), (0, 0, -4))) + R_(4, T((-1.35, -.35, 0), (0, 0, 24))) + E('Egg_Hatch', 19, T((1.75, .35, 0), (0, 0, -16))) + E('Egg_Drop', 16, T((.85, .9, -.75), (0, 0, -8))), 0, 9, 1.3, 1.10, None),
    'egg': (lambda: E('Egg_Wait', 20), 14, 10, 1.1, 1.14, None), 'parachute': (lambda: E('Egg_Drop', 15, T((0, 0, -.6))), 16, 7, .8, 1.14, lambda p: p.z > .3),
    'recruit': (lambda: R_(4), -20, 7, .85, 1.14, None), 'recruit-back': (lambda: R_(11), 146, 10, .85, 1.14, None),
    'hatching': (lambda: sum((E('Egg_Hatch', f, T((1.9 * i, 0, 0), (0, 0, 0))) for i, f in enumerate((8, 14, 19, 25, 29, 36))), []), 0, 8, 3.6, 1.05, None),
    'sergeant': (lambda: machine(T(r=(0, 0, 180))) + [(still(NE, 'BroodShelf_Mesh'), T(r=(0, 0, 60))), (still(NE, 'BroodNest_Mesh', 'Brood_Guard', 1), T((.658, -.38, .39), s=.8))], 6, 10, 1.05, 1.12, None),
    'sergeant-drill': (lambda: [(still(NE, 'BroodNest_Mesh', 'Brood_Drill', 12), I4)], 16, 8, .85, 1.12, None)})
