"""Large pictures on a plain background: python studio.py [name ...] [px] -> work/studio-<name>.png    LOD=1 or 2 shows the lighter versions"""
import os
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'kit.py'), encoding='utf8').read())
exec(open(os.path.join(HERE, 'backdrop.py'), encoding='utf8').read())
LOD = '_LOD' + os.environ['LOD'] if os.getenv('LOD') else '_Mesh'
WS, LOUD = ROOT + '/wall-of-sound.blend', ART + '/more-weapons/loud-speakers.blend'
HOP, BREAK, OLD = ROOT + '/surfer-hop.blend', ROOT + '/breaker-hop.blend', ART + '/more-weapons/surfer-actions.blend'
turned = lambda x, y, z, a=0: Matrix.Translation((x, y, z)) @ Matrix.Rotation(radians(a), 4, 'Z')


def tower(kind, M, f=9): add(WS, 'SpeakerTower_' + kind + LOD, 'Tower_%s_Beat' % kind, f, M)


def fish(M):
    for n in ('Speakers_Box', 'Speakers_Front', 'Speakers_Cone', 'Speakers_Knob', 'Speakers_Bass', 'Speakers_RoofArms'): add(LOUD, n, 'Speakers_Beat', 7, M @ turned(.89, -.10, 2.0))


def towers(): tower('A', turned(-3.0, 0, 0, 8), 9); tower('B', turned(3.0, 0, 0, -8), 33); return 0, 6, None, None, 1.45
def mole(): tower('A', I4, 14); return 14, 3, (.42, 0, 5.52), 2.9, 1
def back(): tower('A', turned(-3.0, 0, 0), 9); tower('B', turned(3.0, 0, 0), 33); return 160, 9, None, None, 1.45
def duck():
    """Somebody is driving past: the same tower up, and both with their heads down. The floor hides the rest of them"""
    tower('B', turned(-5.6, 0, 0, 8), 9)
    add(WS, 'SpeakerTower_A' + LOD, 'Tower_A_DuckBeat', 9, turned(0, 0, 0), measure=False); add(WS, 'SpeakerTower_B' + LOD, 'Tower_B_DuckBeat', 33, turned(5.4, 0, 0, -8), measure=False)
    return 0, 8, (0, 0, 2.7), 18, 2


def hop():
    for k, f in enumerate((1, 4, 7, 13, 20)): crowd_member(LOOKS[k], HOP, 'Surfer_BeatHop', f, turned((k - 2.6) * 1.55, 0, 0, 12))
    add(BREAK, 'Knuckles', 'Breaker_BeatHop', 12, turned(5.0, .4, 0, -10)); return 0, 6, None, None, 1.8
def versus():
    """Left: the loud speakers at level 5, whose ring reaches 18 m in the game and 8 m here. Right: the evolution. Seen from behind the cars, so left is +X"""
    LX, RX = 10, -10
    q = random.Random(9)
    car(turned(LX, 0, 0)); fish(turned(LX, 0, 0))
    for n in ('BeatRing_Bars_1', 'BeatRing_Bars_2', 'BeatRing_Bars_3', 'BeatRing_Bars_4', 'BeatRing_Notes'): add(LOUD, n, 'BeatRing_Pulse', 12, turned(LX, 0, 0))
    for k in range(12): a = tau * k / 12 + .3; r = 4.8; crowd_member(LOOKS[k % 6], OLD, 'Surfer_Loud', (1, 9, 14)[k % 3], turned(LX + r * cos(a), r * sin(a), 0, 180 + q.uniform(-40, 40)))
    car(turned(RX, 0, 0)); fish(turned(RX, 0, 0))
    for x, y, k, f in ((-4.6, -7.0, 'A', 9), (4.6, -7.0, 'B', 33), (-7.4, 3.4, 'B', 9), (7.4, 3.4, 'A', 33)):
        tower(k, turned(RX + x, y, 0, 180 + 2 * x), f)
        for j in range(6): a = tau * j / 6 + x; crowd_member(LOOKS[(j + int(x)) % 6], HOP, 'Surfer_BeatHop', (7, 10, 13)[j % 3], turned(RX + x + 3.2 * cos(a), y + 3.2 * sin(a), 0, 180 + q.uniform(-50, 50)))
    return 180, 20, (-1.2, 0, 2.5), 40, 1.9


run_views(globals(), ('towers', 'mole', 'back', 'duck', 'hop', 'versus'))
