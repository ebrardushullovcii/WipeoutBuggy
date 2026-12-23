"""The pictures of Joyride on a plain background, for studio.py."""
FILE = ROOT + '/joyride.blend'
PARTS = ('Joyride_Mesh', 'Joyride_Net')
# who sits where in the net: bone, look, clip, frame, turn, and how far from the bone
LOAD = [('net_1', 'finn', 'Surfer_Netted', 5, (0, 0, 30), (0, 0, 0)), ('net_2', 'bo', 'Surfer_Netted', 14, (24, 0, -40), (0, .22, -.22)), ('net_3', 'june', 'Surfer_Netted', 20, (0, 80, 200), (0, 0, 0)),
        ('net_4', 'coco', 'Surfer_NetRide', 4, (0, 0, -28), (-.12, -.36, .55)), ('net_5', 'luna', 'Surfer_NetRide', 13, (0, 0, 62), (.18, -.10, .47)), ('net_6', 'kip', 'Surfer_NetRide', 19, (0, 0, 175), (0, .34, .43))]


def loaded(action='Joyride_FlyFull', frame_=1, M=I4, net=True, who=6):
    obs = put(FILE, [n + LOD for n in ('Joyride', 'Joyride_Net')] if LOD else PARTS, action, frame_, M)
    if net:
        for b_, w_, c, f, r, off in LOAD[:who]:
            B_, h = bone(FILE, 'Joyride_Rig', action, frame_, b_); obs.append(surfer(w_, c, f, M @ B_ @ Matrix.Translation(h + V(off)) @ T(r=r)))
    return obs


def beside(gap=2.9):
    """Level 5 on the left with the one surfer its claw can hold, the evolution on the right. Same scale, same light."""
    U = ART + '/more-weapons/ufo.blend'; a = put(U, ['UFO_Mesh', 'UFO_Dome'], 'UFO_Carry', 9, T((-gap, .6, 0), (0, 0, 8))); B_, h = bone(U, 'UFO_Rig', 'UFO_Carry', 9, GRIP); a.append(surfer('kip', 'Surfer_Clawed', 9, T((-gap, .6, 0), (0, 0, 8)) @ B_ @ Matrix.Translation(h)))
    return a + loaded(frame_=4, M=T((gap * .55, 0, 0), (0, 0, -6)))


GRIP = 'claw'
VIEWS = {
    'joyride': (lambda: loaded(frame_=4), 24, 3, None, None, 1),
    'joyride-back': (lambda: loaded(frame_=28), 152, 10, None, None, 1),
    'driver': (lambda: loaded(frame_=1), 14, 5, (.12, 0, 1.0), 3.0, 1.25),
    'level-5-and-joyride': (beside, 4, 4, None, None, 1.25),
    'net': (lambda: loaded(frame_=30), 20, 2, (0, 0, -2.45), 3.9, 1),
}
