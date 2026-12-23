"""Where weapon parts go on the truck. Truck space, metres, Blender axes, +X is the truck's left. Name: [(position, turn about Z, place)], first choice first."""
ROOF, HOOD, SEAT, STEP = (0, -.12, 2.425), (0, -1.45, 1.62), (.33, -.06, 1.28), (1.22, 2.70, .65)
HIP_L, HIP_R, FEN_L, FEN_R = (1.14, 1.50, 1.83), (-1.14, 1.50, 1.83), (1.02, -1.70, 1.69), (-1.02, -1.70, 1.69)
NAME = {ROOF: 'Roof', HOOD: 'Hood', SEAT: 'Passenger seat', STEP: 'Tail step', HIP_L: 'Left hip', HIP_R: 'Right hip', FEN_L: 'Left front fender', FEN_R: 'Right front fender'}


def at(*q): return [(p, a, NAME[p]) for p, a in q]
def spare(a): return at((HIP_L, a), (HIP_R, a), (FEN_L, a), (FEN_R, a))       # any of these is free when its own weapon isn't on board


SPOTS = {
    'WaveTaps': [((1.02, .02, .855), 0, 'Both side steps')],
    'ChumBucket': at(((1.22, 2.70, .65), 180)) + spare(180),
    'BeachBlaster': at((ROOF, 0), (HOOD, 0)) + spare(0),
    'Mortar': at((HIP_L, 0)),
    'DuckDispenser': at((HIP_R, 0)),
    'Catcher': at((HOOD, 0), (ROOF, 0)) + spare(0),
    'WhaleSignal': at((FEN_L, 0)),
    'Washer': at((ROOF, 0), (SEAT, 180)) + spare(0),
    'Tuba': [(FEN_R, 32, 'Right front fender')],
    'Rex': at((HOOD, 0), (ROOF, 180)) + spare(180),
    'HotSauce': [((-1.16, 2.60, .745), 0, 'Tailpipe')],
    'Speakers': at((HOOD, 0), (ROOF, 180)) + spare(180) + at((STEP, 180)),
    'Podium': at((HOOD, 180), (ROOF, 180)) + spare(180) + at((STEP, 180)),
    'Kennel': [((0, 1.66, 1.32), 180, 'His own porch, under the boom')],
    'Octopus': at((ROOF, 180), (HOOD, 180)) + spare(180),
    'Arcade': at((STEP, 0), (SEAT, 0)) + spare(0),
    'Tub': at((STEP, 0), (HOOD, 180)) + spare(0),
    'FryBox': at((STEP, 0), (ROOF, 0)) + spare(0),
    'Toolbox': at((STEP, 0), (SEAT, -90)) + spare(0),
    'PinballMachine': [((0, -.52, 2.47), 0, 'Whole roof')],
    'TsunamiFlippers': [((0, -.35, .15), 0, 'Both side steps')],
    'SharkWasher': at((ROOF, 0), (STEP, 0), (HIP_L, 0), (FEN_L, 0)),
    'BathTub': at((HIP_R, 180)),
    'RexMortar': at((HIP_L, 0)),
    'SauceDancer': [((-1.16, 2.60, .745), 0, 'Tailpipe')],
}
