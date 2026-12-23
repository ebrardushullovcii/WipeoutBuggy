# What stands where in the pictures on a plain background. Run by tools/gulls-crabs/studio.py finders-keepers
FK = 'evolutions/finders-keepers/finders-keepers.blend'; OLD = 'more-weapons/seagull-swarm.blend'
BOX = ('FryBox_Base', 'FryBox_Carton_Mesh', 'FryBox_Spoon', 'FryBox_SpoonPost', 'Guard_Mesh')


def thief(clip, frame, M=T(), loot=None): piece(FK, ('Thief_Mesh',) + (('Loot_' + loot.title(),) if loot else ()), clip, frame, M)


def chase():
    thief('Thief_Haul', 4, T((0, -.7, 3.45), (0, -4, 6)), 'kip'); surfer('kip', 'Surfer_ChaseBoard', 4, T((.1, .1, 0)), 9)


def side_by_side():
    piece(OLD, ('Gull_Mesh', 'Gull_XP'), 'Gull_Fly', 3, T((-1.75, 0, 1.6), (0, 0, 8))); piece(OLD, ('Fry_Mesh',), 'Fry_Spin', 1, T((-1.75, -.1, .35), (0, 62, 20)))
    thief('Thief_Haul', 10, T((1.45, 0, 1.75), (0, 0, -6)), 'coco')


def row():
    for i, (look, clip, f, steam) in enumerate((('luna', 'Surfer_Robbed', 5, 0), ('finn', 'Surfer_Robbed', 13, 0), ('coco', 'Surfer_ChaseFist', 9, 14), ('june', 'Surfer_ChaseBoard', 10, 5), ('bo', 'Surfer_ChaseFist', 17, 20))): surfer(look, clip, f, T((1.75 * (i - 2), 0, 0)), steam)


CROWDS = {'desert': 'surfers/crowd-desert/surfer-desert.blend', 'dam': 'surfers/crowd-dam/surfer-dam.blend'}


def robber(where, loot, clip, frame, M=T()):
    """A thief with something from the desert or the dam"""
    thief(clip, frame, M); piece('evolutions/finders-keepers/loot-%s.blend' % where, ('Loot_' + loot.title(),), clip, frame, M)


def six(where):
    for i, look in enumerate(('kip', 'coco', 'finn', 'luna', 'bo', 'june')):
        robber(where, look, 'Thief_Haul', 4 + 4 * i, T((2.75 * (i % 3 - 1), 0, -2.75 * (i // 3)), (0, 0, 8 - 8 * (i % 3))))


def victims(where):
    for i, look in enumerate(('kip', 'coco', 'finn', 'luna', 'bo', 'june')): surfer(look, 'Surfer_Chase' + ('Board', 'Fist')[i % 2], 4 + 3 * i % 12, T((1.75 * (i - 2.5), 0, 0)), 5 + 3 * i, CROWDS[where])


def pursuit(where, look):
    robber(where, look, 'Thief_Haul', 4, T((0, -.7, 3.45), (0, -4, 6))); surfer(look, 'Surfer_ChaseBoard', 4, T((.1, .1, 0)), 9, CROWDS[where])


SHOTS = {
    'the-chase': (chase, dict(az=24, el=4, floor=0, aspect=.72)),
    'level-5-and-evolved': (side_by_side, dict(az=6, el=4, floor=-.6, aspect=1.6)),
    'close-up-thief': (lambda: thief('Thief_Haul', 4, loot='june'), dict(az=26, el=3, floor=None)),
    'close-up-face': (lambda: thief('Thief_Fly', 1), dict(az=16, el=4, floor=None, target=(0, -.3, .20), view=1.35)),
    'close-up-back': (lambda: thief('Thief_Haul', 13, loot='kip'), dict(az=152, el=14, floor=None)),
    'close-up-robbed-surfers': (row, dict(az=14, el=6, floor=0, aspect=2.4)),
    'close-up-fry-box': (lambda: piece(FK, BOX + ('Guard_Disguise', 'FryBox_Loot'), 'FryBox_Guard', 1), dict(az=160, el=12, floor=0)),
    'loot-desert': (lambda: six('desert'), dict(az=6, el=3, floor=None, aspect=1.45)),
    'loot-dam': (lambda: six('dam'), dict(az=6, el=3, floor=None, aspect=1.45)),
    'robbed-desert': (lambda: victims('desert'), dict(az=8, el=6, floor=0, aspect=2.6)),
    'robbed-dam': (lambda: victims('dam'), dict(az=8, el=6, floor=0, aspect=2.6)),
    'the-chase-desert': (lambda: pursuit('desert', 'june'), dict(az=24, el=4, floor=0, aspect=.72)),
    'the-chase-dam': (lambda: pursuit('dam', 'finn'), dict(az=24, el=4, floor=0, aspect=.72)),
}
