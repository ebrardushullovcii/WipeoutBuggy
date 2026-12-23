"""Where Sublet bends. Metres on the standing tower, Z up, front is -Y. L is his left (+X), that is the huge claw's side. Used by the model, the moves and the README."""
from mathutils import Vector as V

SIDE = {'L': 1, 'R': -1}
LEGS = [s + str(k) for s in 'LR' for k in (1, 2, 3)]            # 1 front, 2 middle, 3 back
BODY = V((0, .1, 6.3))                                          # middle of the shell
RADII = (3.2, 3.1, 1.75)
HOUSE = V((0, 1.2, 7.0))                                        # every house stands on this point
THIGH, SHIN = 3.0, 4.3                                          # hip to knee, knee to ankle
ANKLE = .75
HIP = {s + str(k): V((SIDE[s] * 2.45, y, 5.75)) for s in 'LR' for k, y in ((1, -1.9), (2, .2), (3, 2.3))}
STAND = {s + str(k): V((SIDE[s] * x, y, 0)) for s in 'LR' for k, x, y in ((1, 4.15, -3.4), (2, 5.45, .2), (3, 4.15, 3.8))}      # feet while he stands and walks
FOLD = {s + str(k): V((SIDE[s] * x, y, 0)) for s in 'LR' for k, x, y in ((1, 3.25, -2.7), (2, 3.45, .15), (3, 3.25, 3.0))}      # feet at home on the square
POLE = lambda leg: V((SIDE[leg[0]] * 12, 0, 9))                 # from the hip: the knee bends this way
HOME_DROP = -3.5                                                # how much lower the body is at home
PARCEL_LIFT = .8                                                # Always moving 6 stands a little higher, for the drill
SHOULDER = {'L': V((2.45, -2.35, 5.85)), 'R': V((-2.4, -2.4, 5.8))}
WRIST = {'L': V((4.95, -4.5, 7.2)), 'R': V((-4.1, -4.3, 6.5))}
ARM = {'L': (2.45, 2.45), 'R': (2.0, 2.0)}
ELBOW_POLE = {'L': V((2, -4, -3.4)), 'R': V((-4, -2.5, -3.0))}  # from the shoulder
STALK = {s: V((SIDE[s] * 1.4, -2.05, 7.2)) for s in 'LR'}
EYE = {s: V((SIDE[s] * 1.62, -2.85, 10.75)) for s in 'LR'}
EYE_R = 1.12

# every house has its own places for the chimney (P2_Chimney) and for the shutter that falls when he is knocked out
CHIMNEY = {'hut': V((3.85, 2.75, 9.3)), 'villa': V((5.62, 3.95, 9.3)), 'hotel': V((5.52, 3.95, 9.3)), 'van': V((4.35, 1.45, 7.0)), 'parcel': V((4.62, 2.6, 9.3))}
SHUTTER = {'hut': ((0, -1.62, 11.75), (1.0, 1.0, 1.0)), 'villa': ((0, -2.05, 11.6), (1.25, 1, .96)), 'hotel': ((0, -3.62, 14.3), (1.62, 1, 1.45)), 'van': ((0, -2.35, 10.8), (1.42, 1, 1.22)), 'parcel': ((0, -2.35, 9.9), (1.62, 1, .98))}
SPREAD = {'hotel': 17}                                          # the eye stalks lean apart, so the front door is free
WHEEL = {n: V((x, y, 2.2)) for n, x, y in (('FL', 4.02, -1.55), ('FR', -4.02, -1.55), ('BL', 4.02, 4.55), ('BR', -4.02, 4.55))}
WHEEL_R, WHEEL_W = 2.2, 1.3
