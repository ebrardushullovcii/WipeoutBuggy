"""The icons of the ten weapons only Road Trip has: python icons.py [name ...], then python finish.py [name ...]. PX and SPP make it quicker to try something."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from stage import *

I = {}


def icon(name, az=25, el=12):
    def keep(make): I[name] = (make, az, el); return make
    return keep


@icon('couch-surfing', 22, 10)
def couch():
    return (model('burps', 'Sofa_LOD0', turn=(0, -14, 0)) + eyes((.72, -.34, 1.62), .36, (0, -1, .15), look=(-.5, -.3), brow=-10, up=(-.24, 0, 1))
            + tube([(1.55, 0, 1.25), (2.0, -.2, 1.6), (2.3, -.3, 1.3), (2.75, -.4, 1.75)], .075, 'ffb92a') + tube([(1.5, -.42, .95), (1.5, 0, 1.5), (1.5, .4, .95)], .07, 'ffb92a'))


@icon('hold-the-line', 24, 8)
def phone():
    return (model('burps', 'TelephoneBox_LOD0', turn=(0, -7, 0)) + eyes((-.28, -1.12, 2.35), .4, look=(.6, -.5), brow=16)
            + handset((1.75, -1.5, 1.15), 1.25, (10, -38, 10), 'ffb92a') + coil((.55, -1.1, .75), (1.4, -1.5, .7), 6, .2, .06, '24384c', .5))


@icon('loan-shark', 42, 6)
def shark():
    return model('bank', 'X_Shark')


@icon('moving-day', 20, 8)
def moving():
    return (model('burps', 'Fridge_LOD0', (.95, .95, 1.0), (0, 20, 12), .9) + model('burps', 'LeftBoot_LOD0', (-1.1, .75, 1.35), (0, -26, 30), .62)
            + model('burps', 'Piano_LOD0', turn=(0, -12, 0)) + eyes((.34, -.62, 1.72), .34, look=(0, -.9), brow=-22, up=(-.2, 0, 1)))


@icon('angry-goose', 12, 6)
def goose():
    return model('goose', 'GooseMarshal')


@icon('lost-property', 24, 10)
def lost():
    return (model('burps', 'FishingRod_LOD0', (.7, .9, .7), (0, 8, 80), .9) + model('burps', 'WeedyChest_LOD0', (.55, .75, 0), (0, 0, 8), 1.25)
            + model('burps', 'LeftBoot_LOD0', (-.6, -.3, 0), (0, -10, 26), .95) + eyes((-.85, -.98, 2.0), .37, (.38, -1, 0), look=(.4, -.3), brow=14))


@icon('pass-the-corn', 14, 6)
def corn():
    out = model('corn', 'HotEar', turn=(0, 16, 0)); z = max((o.matrix_world @ v.co).z for o in out for v in o.data.vertices)
    for x, y, r in ((-.34, .88, .10), (.42, .40, .085), (-.42, .48, .07), (.30, 1.0, .08), (.46, .70, .06)):
        for dx, dz in ((0, 0), (.8, .35), (-.5, .7), (.2, .95)): out += ball((x * z + dx * r * z, -.1, y * z + dz * r * z), r * z * .72, 'fff3cf' if dz else 'ffd65a', .5)
    return out


@icon('bath-time', 38, 14)
def tub():
    return model('burps', 'Bathtub_LOD0', turn=(-8, 0, 0)) + eyes((0, -1.40, .98), .36, (0, -1, -.12), look=(.5, -.2), brow=18)


@icon('bus-line', 36, 9)
def bus():
    return model('norbert', 'Bus')


@icon('crater-mice', 20, 10)
def mouse():
    m = model('mice', 'CraterMouse'); s = max((o.matrix_world @ v.co).z for o in m for v in o.data.vertices)
    for o in m: bpy.data.objects.remove(o)
    return model('mice', 'MouseBurrow_LOD0', size=.75) + model('mice', 'CraterMouse', (0, 0, .0), clip='Mouse_Idle', frame=5)


if __name__ == '__main__':
    begin()
    for n, (make, az, el) in I.items():
        if len(sys.argv) < 2 or n in sys.argv[1:]: snap(n, make(), az, el, int(os.getenv('PX', '768')), int(os.getenv('SPP', '48')))
