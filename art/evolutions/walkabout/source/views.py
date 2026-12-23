"""The pictures of Walkabout on a plain background, for studio.py."""
FILE = ROOT + '/walkabout.blend'
PARTS = ('Walkabout_Mesh',)


def stood(action='Walkabout_Roam', frame_=1, M=I4):
    return put(FILE, ['Walkabout' + LOD] if LOD else PARTS, action, frame_, M)


def beside(gap=4.7):
    """Level 5 on the left, the evolution on the right. Same scale, same light."""
    U = ART + '/more-weapons/black-hole-drain.blend'; names = ['Drain_' + n for n in ('Board', 'Bucket', 'Burp', 'Chain', 'Duck', 'Eyes', 'FlipFlop', 'Hole', 'Plug', 'Shorts', 'Water')]
    return put(U, names, 'Drain_Swirl', 14, T((-gap, 0, 0), (0, 0, 98))) + stood(frame_=4, M=T((gap, 0, 0)))


VIEWS = {
    'walkabout': (lambda: stood(frame_=4), 26, 15, None, None, 1.25),
    'walkabout-back': (lambda: stood(frame_=10), 146, 20, None, None, 1.25),
    'level-5-and-walkabout': (beside, 8, 26, None, None, 2),
    'face': (lambda: stood(frame_=1), 14, 9, (0, -.3, 2.1), 4.9, 1.25),
    'gulp': (lambda: stood('Walkabout_Gulp', 12), 30, 12, (0, -.2, 1.9), 6.6, 1.25),
}
