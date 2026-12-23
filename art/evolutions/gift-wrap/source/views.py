# Views for studio.py
WRAP = 'evolutions/gift-wrap/gift-wrap'; CLIPS = 'evolutions/gift-wrap/surfer-wrapped'; OLD = 'more-weapons/harpoon-chain'


def parcel(clip='Bundle_Drag', f=4, M=I4):
    piece(WRAP, 'GiftBundle_Mesh', clip, f, M)
    for k in range(6): surfer(LOOKS[k], CLIPS, 'Surfer_Wrapped', 1 + 4 * k, M @ bone(WRAP, 'GiftBundle_Rig', clip, f, 'seat_%d' % (k + 1)) @ Matrix.Rotation(tau * k / 6, 4, 'Z'))


def dog(clip, f, M=I4):
    for m in ('WrapDog_Mesh', 'WrapDog_Bow'): piece(WRAP, m, clip, f, M)


def kennel():
    for m in ('Kennel_Base', 'Kennel_House', 'Kennel_WinchPlate', 'Kennel_Winch', 'Hound_Mesh'): piece(OLD, m, 'Kennel_Wait', 1)
    piece(WRAP, 'Kennel_Bow_Mesh', M=T(z=.075))


def opening():
    parcel('Bundle_Tie', 11, T(-3.0)); parcel('Bundle_Drag', 1); parcel('Bundle_Open', 10, T(3.4))


VIEWS = {
    'parcel': (parcel, 14, 9, 1.08),
    'parcel-from-the-car': (parcel, 152, 28, 1.08),
    'tie-drag-open': (opening, 0, 10, 1.04),
    'dog': (lambda: dog('Dog_Lap', 7), 62, 10, 1.10),
    'kennel': (kennel, 24, 14, 1.10),
}
