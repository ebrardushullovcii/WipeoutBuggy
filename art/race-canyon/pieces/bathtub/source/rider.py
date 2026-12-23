"""What the surfer in the tub does: two clips on the crowd's shared 21-bone skeleton, frame by frame with the tub's own. Every look can play them.

python package.py writes them into ../surfer-bathtub.blend. Kip, with his desert mask and snorkel, is only there to look at."""
from base import *
import surfers as ride
from surfers import Poses, pose, _clip, bone_to, E3

CROWD = os.path.join(ART, 'surfers', 'crowd-desert', 'surfer-desert.blend')


def bring(who=('surfer-kip_LOD0',)):
    with bpy.data.libraries.load(CROWD) as (x, y): y.objects = ['surfer-desert', *who]; y.actions = ['Idle', 'Ride']
    for o in y.objects:
        bpy.context.scene.collection.objects.link(o); o.hide_set(False); o.hide_render = False
        if o.animation_data: [o.animation_data.nla_tracks.remove(t) for t in list(o.animation_data.nla_tracks)]
    for p in y.objects[0].pose.bones: p.rotation_mode = 'QUATERNION'
    return y.objects[0], y.objects[1:], dict(zip(('Idle', 'Ride'), y.actions))


def sit(arm, rig):
    """Puts him on the tub's bone `seat`, facing the taps, as big as the tub."""
    arm.parent = rig; arm.parent_type = 'BONE'; arm.parent_bone = 'seat'; bpy.context.view_layer.update(); b = rig.data.bones['seat']; arm.matrix_parent_inverse = (b.matrix_local @ Matrix.Translation((0, b.length, 0))).inverted(); arm.matrix_basis = Matrix.Translation(V(SEAT)) @ rot('Z', 180) @ scale(SIZE); bpy.context.view_layer.update()


# One pose is a row of numbers, so poses can be mixed. Limbs are directions in his own space, right side first
def P(lean=-14, hip=(0, 0, 0), spine=(0, 0, 0), chest=(0, 0, 0), head=(0, 0, 0), ua=((-.5, -.3, -.8), (.5, -.3, -.8)), fa=((-.4, -.8, .1), (.4, -.8, .1)), th=((-.24, -.86, .42), (.24, -.86, .42)), ca=((.02, -.62, -.72), (-.02, -.62, -.72))):
    return np.concatenate([np.ravel(q).astype(float) for q in ((lean,), hip, spine, chest, head, ua, fa, th, ca)])
RIM = ((-.62, .10, .02), (.62, .10, .02)); GRIP = ((-.55, -.55, -.38), (.55, -.55, -.38))       # both hands on the edge of the tub
HIDE = P(lean=6, hip=(0, .12, -.05), spine=(24, 0, 0), chest=(38, 0, 0), head=(26, 0, 0), ua=((-.35, -.75, .1), (.35, -.75, .1)), fa=((.35, -.45, .75), (-.35, -.45, .75)), th=((-.2, -.62, .74), (.2, -.62, .74)), ca=((0, -.3, -.95), (0, -.3, -.95)))
YAY = P(lean=-10, spine=(-6, 0, 0), chest=(-14, 0, 0), head=(-14, 0, 0), ua=((-.55, -.15, .85), (.55, -.15, .85)), fa=((-.25, -.2, .95), (.25, -.2, .95)))
def hello(s, turn=1.): return P(lean=-12, chest=(-6, 4 * s, -16 * turn), head=(-6, 8 * s, -22 * turn), ua=((-.80, -.12, .48), RIM[1]), fa=((-.22 + .62 * s, -.25, .92), GRIP[1]))
OVER = P(lean=16, hip=(-.10, -.10, .10), spine=(14, 18, 0), chest=(22, 26, 14), head=(44, 14, 24), ua=((-.75, -.55, -.12), (.60, .05, .2)), fa=((-.35, -.35, -.75), (.55, -.55, -.35)), th=((-.24, -.70, .30), (.24, -.80, .30)))
GULP = P(lean=-6, hip=(0, 0, .04), chest=(-4, 0, -18), head=(-8, 0, -26), ua=((-.62, -.2, -.35), (.62, -.2, -.35)), fa=((.42, -.45, .68), (-.42, -.45, .68)))
FALL = P(lean=-6, hip=(0, .05, .42), spine=(-6, 0, 0), chest=(-10, 0, 0), head=(20, 0, 0), ua=((-.40, .05, .95), (.40, .05, .95)), fa=((-.18, .05, 1.), (.18, .05, 1.)), th=((-.34, -.75, .60), (.34, -.75, .60)), ca=((-.10, -.35, .80), (.10, -.35, .80)))
SOAK = P(lean=10, hip=(0, .05, -.06), spine=(18, 0, 0), chest=(26, 0, 0), head=(18, 0, 0), ua=((-.35, -.35, -.85), (.35, -.35, -.85)), fa=((-.25, -.65, -.65), (.25, -.65, -.65)))
def lounge(s, w=0.):
    """As if all of it had been planned: leaning back, feet up on the taps, one arm along the edge."""
    return P(lean=-24, hip=(0, .0, -.02), chest=(4, 2 * s, 4), head=(20, 5 * s, -10 - 8 * w), ua=((-.70, .10, .25 + .20 * w), (.80, .28, .05)), fa=((-.30 + .5 * s * w, -.35, .50 + .5 * w), (.70, -.45, .22)), th=((-.16, -.93, .22), (.20, -.88, .34)), ca=((.03, -.95, .10), (-.05, -.95, -.05)))


def make(Q):
    arm = Q.arm; w = lambda x: sin(tau * x)
    def show(p, f, loose=0.):
        k = p + 0.; v = lambda i: tuple(k[i:i + 3]); lim = lambda i: ((k[i], k[i + 1], k[i + 2]), (k[i + 3], k[i + 4], k[i + 5]))
        ua, fa, th, ca = (lim(i) for i in (13, 19, 25, 31))
        if loose: j = [.22 * loose * sin(f * q + r) for q, r in ((2.1, 0), (1.7, 1), (1.9, 2), (2.3, 3))]; fa = tuple(tuple(a + d for a, d in zip(x, (j[i], 0, j[1 - i]))) for i, x in enumerate(fa)); ca = tuple(tuple(a + d for a, d in zip(x, (j[2 + i], 0, 0))) for i, x in enumerate(ca))
        pose(arm, (k[0], 0, 0), (k[1], k[2], k[3] - .58), v(4), v(7), v(10), ua=ua, fa=fa, th=th, ca=ca, foot=((-20, 0, 0), (-20, 0, 0)))
        # his board stands in the tub behind him
        Q.board(Matrix.Translation((.06, .66, .62)) @ rot('X', 74))
    def between(f, K):
        if f <= K[0][0]: return K[0][1]
        for (a, x), (c, y) in zip(K, K[1:]):
            if f <= c: return x + (y - x) * ease((f - a) / (c - a))
        return K[-1][1]
    def launch(f):
        h = hello(w((f - TOP) / 9.)); K = ((OUT + 1, HIDE), (OUT + 7, YAY), (TOP - 3, YAY), (TOP + 3, h), (LOOK - 3, h), (LOOK + 3, OVER), (DROP - 6, OVER), (DROP - 3, GULP), (DROP + 1, GULP), (DROP + 7, FALL), (SPLASH, FALL), (SPLASH + 5, SOAK), (UP + 6, SOAK), (UP + 18, lounge(0)), (END, lounge(0)))
        show(between(f, K), f, .5 * (OUT + 5 < f < TOP) + 1. * (DROP + 5 < f < SPLASH + 1))
    _clip(arm, 'Tub_Rider_Launch', END, launch, 1)
    def afloat(f): t = (f - 1) / 60; show(lounge(w(4 * t) if t < .5 else 0., ease(clamp(5 * t)) * ease(clamp(5 * (.5 - t)))), f)
    _clip(arm, 'Tub_Rider_Float', 61, afloat, 2)
