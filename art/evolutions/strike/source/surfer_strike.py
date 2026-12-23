# What Strike! does to a surfer: python run.py surfer_strike.py -> surfer-strike.blend and .glb
ATLAS = 'Strike'; import os; exec(open(os.path.dirname(os.path.abspath(__file__)) + '/kit.py', encoding='utf8').read())
def bowl(arm, f):       # on his belly, pulled along by the ball that used to be his head. The clip shrinks the head itself
    a = tau * (f - 1) / 12; j = sin(2 * a); q = sin(a)
    pose(arm, (80 + 2 * j, 7 * q, 4 * sin(a + 1)), (0, 0, 0), (-8, 0, 0), (-14 + 3 * j, 0, 4 * q), (0, 0, 0), ua=((-.86, -.05 + .18 * j, -.42), (.86, -.05 - .18 * j, -.42)), fa=((-.80, .30 + .30 * sin(2 * a + 1), -.35), (.80, .30 - .30 * sin(2 * a + 1), -.35)),
         th=((-.34, .30 + .22 * q, -.88), (.34, .30 - .22 * q, -.88)), ca=((-.22, .86 + .3 * sin(a + .8), -.50), (.22, .86 - .3 * sin(a + .8), -.50)), foot=((50 + 20 * j, 0, 0), (50 - 20 * j, 0, 0))); arm.pose.bones['head'].scale = (.001,) * 3
STIFF = dict(ua=((-.30, .02, -.95), (.30, .02, -.95)), fa=((-.02, -.02, -1), (.02, -.02, -1)), th=((.05, 0, -1), (-.05, 0, -1)), ca=((.03, .0, -1), (-.03, .0, -1)), foot=((0, 0, 8), (0, 0, -8)))
def wobble(arm, f):     # hit, but not over yet: stiff as a pin, leaning round in a circle
    a = tau * (f - 1) / 24; pose(arm, (13 * sin(a), 13 * cos(a), 0), (0, 0, 0), (0, 0, 0), (-3, 0, 0), (-6 * sin(a), -8 * cos(a), 0), **STIFF); R0 = E_(13 * sin(a), 13 * cos(a), 0); p = arm.pose.bones['pelvis']; h = p.bone.head_local; p.location = p.bone.matrix_local.to_3x3().transposed() @ ((R0 @ h) - h)
def fly(arm, f):        # and over: end over end, still stiff. For free flight, the root is the middle of his body
    a = 360 * (f - 1) / 12; pose(arm, (a, 0, 0), (0, 0, 0), (0, 0, 0), (0, 0, 0), (0, 0, 0), **STIFF); p = arm.pose.bones['pelvis']; h = p.bone.head_local; m = V((0, 0, .95)); R0 = E_(a, 0, 0); p.location = p.bone.matrix_local.to_3x3().transposed() @ ((R0 @ (h - m)) - h)
surfer_file({'Surfer_Bowl': (13, bowl, lambda f: .02), 'Surfer_PinWobble': (25, wobble, lambda f: 0), 'Surfer_PinFly': (13, fly, None)}, 'surfer-strike')
