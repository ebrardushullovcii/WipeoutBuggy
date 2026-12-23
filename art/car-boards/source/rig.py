"""Bones and clips, the same for all six boards. 30 frames a second."""
from shape import *

CLIPS = {'Board_Flip_Out': 18, 'Board_Surf': 49, 'Board_Land': 17, 'Board_Fold_In': 16}


def bones(B):
    z = DECK - B.thick * .5
    return {'root': ((0, 0, 0), None), 'car': ((0, 0, 0), 'root'), 'board': ((0, 0, 0), 'root'), 'middle': ((0, 0, 0), 'board'),
            'wing.L': ((B.hinge, 0, z), 'middle'), 'wing.R': ((-B.hinge, 0, z), 'middle'), 'nose': ((0, B.front, z), 'middle'), 'tail': ((0, B.back, z), 'middle'),
            'fins': ((0, B.back + B.tail * .35, z), 'tail'), 'foam.L': ((B.w, B.front, z), 'root'), 'foam.R': ((-B.w, B.front, z), 'root'), 'foam.back': ((0, B.back + B.tail * .6, z), 'root')}


def pose(rig, wing=0, nose=0, tail=0, low=0, size=1, fins=1, foam=1, car=0, pitch=0, roll=0, flap=(0, 0), sway=0):
    """wing, nose, tail: degrees folded down, 180 is flat under the middle. low: how deep the board is. car: how high the car hops."""
    turn = [('X', pitch), ('Y', roll)]
    move(rig, 'board', turn=turn, size=size, shift=(0, 0, low)); move(rig, 'car', turn=turn, shift=(0, 0, car))
    thin = 1 - .5 * clamp((max(nose, 0) - 90) / 90)     # nose and tail are wider than the gap between the wheels, so they grow while they swing out
    move(rig, 'wing.L', turn=[('Y', wing + flap[0])]); move(rig, 'wing.R', turn=[('Y', -wing - flap[1])])
    move(rig, 'nose', turn=[('X', nose)], size=(thin, 1, 1)); move(rig, 'tail', turn=[('X', -tail)], size=(1 - .5 * clamp((max(tail, 0) - 90) / 90), 1, 1)); move(rig, 'fins', size=fins)
    for n, s in (('foam.L', 1), ('foam.R', -1), ('foam.back', 0)): move(rig, n, size=(max(.01, foam * (1 + .06 * sin(sway * tau + 1.5 * s))), max(.01, foam), max(.01, foam * (1 + .16 * sin(sway * tau * 2 + 2 * s)))), shift=(0, .0, .03 * sin(sway * tau + s)))


def clips(rig, B, belly):
    def out(f):
        pose(rig, wing=keys(f, [(2, 180), (9, -16), (12, 7), (15, -2), (17, 0)]), nose=keys(f, [(1, 180), (6, -22), (10, 9), (14, -3), (17, 0)]), tail=keys(f, [(1, 180), (7, -20), (11, 8), (15, -2), (17, 0)]),
             low=keys(f, [(1, belly), (3, -.75), (5, -.8), (9, .06), (11, 0)]), size=keys(f, [(1, .34), (4, 1)]), fins=keys(f, [(7, .01), (11, 1.25), (14, 1)]),
             car=keys(f, [(5, 0), (10, .34), (16, 0)]), foam=keys(f, [(5, .01), (11, 1.25), (17, 1)]), pitch=keys(f, [(6, 0), (10, -4), (15, 0)]))
    def surf(f):
        t = (f - 1) / 48; a = tau * t
        pose(rig, wing=1.5 * sin(2 * a), nose=-1.6 * sin(2 * a + 1), tail=1.2 * sin(2 * a + 2), low=.035 * sin(2 * a), car=.035 * sin(2 * a), pitch=-1.2 * cos(2 * a) + 1.2, roll=1.7 * sin(a), sway=t)
    def land(f):
        d = keys(f, [(1, 0), (4, 1), (9, -.35), (13, .12), (17, 0)])
        pose(rig, wing=0, nose=-15 * d, tail=-13 * d, low=-.2 * max(d, d * .4), car=-.2 * max(d, d * .4), foam=1 + .5 * max(0, d), pitch=0)
    def fold(f):
        pose(rig, wing=keys(f, [(3, 0), (11, 180)]), nose=keys(f, [(4, 0), (12, 180)]), tail=keys(f, [(4, 0), (12, 180)]), low=keys(f, [(1, 0), (5, -.8), (11, -.75), (16, belly)]), size=keys(f, [(9, 1), (16, .34)]), fins=keys(f, [(1, 1), (5, .01)]), foam=keys(f, [(1, 1), (8, .01)]), car=0)
    for n, fn in (('Board_Flip_Out', out), ('Board_Surf', surf), ('Board_Land', land), ('Board_Fold_In', fold)): clip(rig, n, CLIPS[n], fn, 1)
