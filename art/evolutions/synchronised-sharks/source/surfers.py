"""The clip for the surfers in the middle of the pool: python surfers.py -> surfer-huddled.blend and .glb"""
import os

HOME = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
exec(open(os.path.join(HOME, '..', 'juggling-act', 'source', 'surfers.py'), encoding='utf8').read())


def huddled(arm, f):
    """On tiptoe in cold water, knees together, fists under his chin, looking for the next fin. Root on the ground."""
    a = tau * (f - 1) / 24; q = sin(8 * a); look = tanh(2.2 * sin(a))
    pose(arm, (4, 2 * sin(2 * a), 3 * look), (.010 * q, 0, .03 + .012 * sin(4 * a)), (6, 0, 5 * look), (7, 0, 9 * look), (-4, 5 * look, 30 * look),
         ua=((-.40, -.42, -.80), (.40, -.42, -.80)), fa=((.34, -.52, .78), (-.34, -.52, .78)), th=((.02, -.24, -.97), (-.02, -.24, -.97)), ca=((.03 + .02 * q, .26, -.97), (-.03 + .02 * q, .26, -.97)), foot=((30, 0, 10), (30, 0, -10)))


if __name__ == '__main__':
    save('surfer-huddled', {'Surfer_Huddled': (24, huddled)})
