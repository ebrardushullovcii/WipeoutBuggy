# Views for studio.py
TEAM = 'evolutions/synchronised-sharks/synchronised-sharks'; CLIPS = 'evolutions/synchronised-sharks/surfer-huddled'; OLD = 'weapons-and-items/weapons'


def shark(clip, f, M=I4):
    for m in ('SynchroShark_Mesh', 'SynchroShark_Cap'): piece(TEAM, m, clip, f, M)


def show(clip, f):
    piece(TEAM, 'SynchroPool_Mesh', 'Pool_Loop', 7)
    for i in range(6): t = 60 * i + 30; shark(clip, f, T(3.4 * sin(radians(t)), -3.4 * cos(radians(t)), .30, t + (180 if clip == 'Synchro_Leap' else 90)))
    for k in range(7): t = 60 * k + 12; r = .8 if k else 0; surfer(LOOKS[k % 6 if k else 3], CLIPS, 'Surfer_Huddled', 1 + 3 * k, T(r * sin(radians(t)), -r * cos(radians(t)), 0, t if k else 0))


def bucket(): piece(OLD, 'ChumBucket_Mesh'); piece(TEAM, 'ChumBucket_Flowers_Mesh')


VIEWS = {
    'shark': (lambda: shark('Synchro_Circle', 1), 32, 12, 1.10),
    'shark-behind': (lambda: shark('Synchro_Circle', 18), 205, 30, 1.10),
    'circle': (lambda: show('Synchro_Circle', 14), 0, 30, 1.12),
    'leap': (lambda: show('Synchro_Leap', 14), 0, 24, 1.12),
    'bucket': (bucket, 18, 14, 1.12),
}
