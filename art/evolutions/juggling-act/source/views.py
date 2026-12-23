# Views for studio.py
ACT = 'evolutions/juggling-act/juggling-act'; AIR = 'evolutions/juggling-act/surfer-juggled'


def juggler(clip, f, M=I4):
    for m in ('Juggler_Mesh', 'Juggler_Chair'): piece(ACT, m, clip, f, M)


def juggling(f=20):
    base = T(0, .08, .25); juggler('Juggler_Juggle', f)
    for c in ('Juggle_L', 'Juggle_R'): piece(ACT, 'GrabArm_Mesh', c, f, base)
    for j in range(3): surfer(LOOKS[j], AIR, 'Surfer_Juggled', 1 + 7 * j, upright(base @ bone(ACT, 'JuggledSurfers_Rig', 'Juggle_Surfers', f, 'surfer_%d' % (j + 1))))


def grab(f=18):
    piece(ACT, 'GrabArm_Mesh', 'Arm_Grab', f); surfer('luna', AIR, 'Surfer_Juggled', 12, upright(bone(ACT, 'GrabArm_Rig', 'Arm_Grab', f, 'hold') @ Matrix.Rotation(radians(90), 4, 'Y')) @ T(turn=180))


VIEWS = {
    'octopus': (lambda: juggler('Juggler_Juggle', 20), 6, 8, 1.12),
    'paper-down': (lambda: [juggler('Juggler_PaperDown', f, T(x)) for f, x in ((6, -1.05), (15, 0), (31, 1.05))], 10, 9, 1.06),
    'grabbing-arm': (grab, 62, 14, 1.08),
    'juggling': (juggling, 164, 10, 1.06),
    'hand': (grab, 128, 12, 1, (lambda: bone(ACT, 'GrabArm_Rig', 'Arm_Grab', 18, 'hold').translation, 3.6, 1.2)),
}
