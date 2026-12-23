"""python run.py pictures [name ...]: each piece on its own, and the evolution next to level 5, into work/"""
W5 = os.path.join(ART, 'more-weapons', 'tornado-drift.blend'); ME = ROOT + '/walkies.blend'
WANT = [a for a in ARGS_ if not a.isdigit()]; PX = next((int(a) for a in ARGS_ if a.isdigit()), 1600); SPP = int(os.getenv('SPP', '40'))


def him(clip_='Fluffy_Loop', f=13, x=0, turn=0, k=1): return bring_in(ME, ['Walkies_Mesh'], clip_, f, T((x, 0, 0), (0, 0, turn), k))
def kid(clip_, f, M):
    # the approved surfer, in the clips he already has
    return bring_in(os.path.join(ART, 'more-weapons', 'surfer-actions.blend'), ['Kip'], clip_, f, M)


def front(): him(); return dict(az=12, el=4)
def back(): him(f=7); return dict(az=148, el=10)
def face(): him(); return dict(az=8, el=1, target=(0, .7, 4.5), view=4.6)
def collar(): him(); return dict(az=24, el=9, target=(.05, -.9, 2.55), view=3.9)
def washer():
    bring_in(W5, ['Washer_Base', 'Washer_Case', 'Washer_Drum', 'Washer_Knob', 'Washer_Sock'], 'Washer_Idle', 13); bring_in(ME, ['LeadKnot_Mesh'], None, 1, T((0, 0, .74 - .06), (0, 0, 60)))
    for i in range(2): bring_in(ME, ['Lead_Meter'], None, 1, T((0, 0, .74 - .06 + .13), (0, 0, 60)) @ T((0, .30 + i, 0), (4, 0, 0), (1.3, 1, 1.3)))
    return dict(az=150, el=20, target=(-.22, .12, .50), view=1.75)
def compare():
    # both at the size of level 5, a catch radius of 4.5 m, with the surfer as a ruler
    bring_in(W5, ['Tornado_Mesh'], 'Tornado_Loop', 5, T((-6.6, 0, 0), s=1.5)); him(x=6.6, k=1.5); kid('Surfer_HotFeet', 4, T((0, -3.2, 0))); return dict(az=0, el=5, aspect=1.6)
def clips():
    for i, (c, f) in enumerate((('Appear', 9), ('Appear', 13), ('Appear', 18), ('Loop', 13), ('Loop', 25), ('Shake', 10), ('Shake', 13), ('Shake', 33))): him('Fluffy_' + c, f, i * 8.6)
    return dict(az=10, el=5, aspect=3.4)


for n in WANT or ('front', 'back', 'face', 'collar', 'washer', 'compare', 'clips'): s = fresh(); FLOOR = 0; k = globals()[n](); closeup('close-' + n, px=int(PX * 1.25) if k.get('aspect', 1) > 1.2 else PX, spp=SPP, **k)
