"""Where weapon parts go on Cannonball. Truck space, metres, Blender axes, +X is the truck's left. Part: [(position, turn about Z in degrees, name)], best place first."""
RT, FZ, BZ = 2.99, 2.345, 2.33
ROOF = lambda a=0: ((0, .16, RT), a, 'Roof, middle')
SEAT = lambda dy=0, a=0, z=.96: ((.33, .16 + dy, z + .90), a, 'Passenger seat')
F1L, F1R = lambda a=0: ((1.06, -1.98, FZ), a, 'Left front fender, front'), lambda a=0: ((-1.06, -1.98, FZ), a, 'Right front fender, front')
F2L, F2R = lambda a=0: ((1.08, -1.02, FZ), a, 'Left front fender, back'), lambda a=0: ((-1.08, -1.02, FZ), a, 'Right front fender, back')
BL, BR = lambda a=0: ((1.12, 1.98, BZ), a, 'Bed rail, left'), lambda a=0: ((-1.12, 1.98, BZ), a, 'Bed rail, right')
TAIL = lambda a=0: ((0, 3.20, 1.16), a, 'Behind the bumper')
PLACES = {
    'Rex': [((0, 2.41, 2.25), 180, 'Tailgate'), F1R(180), F1L(180), F2R(180), F2L(180)],
    'WaveTaps': [((1.05, .05, 1.47), 0, 'Steps on the side tanks')],
    'ChumBucket': [((0, 3.02, 1.14), 180, 'Tow hitch')],
    'BeachBlaster': [((0, -.10, RT), 0, 'Roof, front'), F1L(), F1R()],
    'Catcher': [((0, .98, 2.95), 0, 'Roof rack'), F1R(), F1L()],
    'PinballMachine': [((0, .42, RT), 0, 'Whole roof')],
    'Mortar': [((1.10, 1.95, BZ), 0, 'Bed rail, left'), F1L(), F1R()], 'RexMortar': [((1.15, 2.36, BZ), 180, 'Bed rail, left'), F1L(), F1R()],
    'DuckDispenser': [((-1.10, 1.95, BZ), 0, 'Bed rail, right'), F2R(), F2L()], 'BathTub': [((-1.12, 1.95, BZ), 180, 'Bed rail, right'), F1R(180), F1L(180), F2R(180), F2L(180)],
    'Washer': [SEAT(0, 180), ROOF(), F2L(), F2R()], 'SharkWasher': [ROOF(), F2R(), F2L(), F1L(), F1R(), TAIL()],
    'Tuba': [((-1.06, -1.62, FZ), 32, 'Right front fender'), ((1.06, -1.62, FZ), -32, 'Left front fender')],
    'WhaleSignal': [((1.06, -1.78, 2.35), 0, 'Left front fender'), F2L(), F2R()],
    'Speakers': [ROOF(), F2L(), F2R(), F1L(), F1R(), BL(), BR()],
    'Podium': [ROOF(180), F2R(180), F2L(180), F1R(180), F1L(180), BL(180), BR(180)],
    'Octopus': [ROOF(180), F2R(180), F2L(180), F1R(180), F1L(180), BL(180), BR(180)],
    'Flamingo': [ROOF(180), F1R(180), F1L(180), F2L(180), F2R(180), BL(180), BR(180)],
    'Kennel': [F1R(), F1L(), SEAT(0, 180), ROOF(), F2R(), F2L()],
    'Arcade': [SEAT(0, 0, .93), F2L(), F2R(), TAIL()], 'Tub': [F2R(180), F2L(180), TAIL(), F1R(180), F1L(180), BR(180), BL(180)],
    'FryBox': [F2L(180), F2R(180), TAIL(), F1L(180), F1R(180), BL(180), BR(180)], 'Toolbox': [SEAT(-.06, -90), TAIL(), F2R(180), F2L(180), F1R(180), F1L(180)],
    'HotSauce': [((-.56, 2.60, 1.41), 0, 'Right tailpipe'), ((.56, 2.60, 1.41), 0, 'Left tailpipe')], 'SauceDancer': [((-.56, 2.60, 1.41), 0, 'Right tailpipe'), ((.56, 2.60, 1.41), 0, 'Left tailpipe')],
    'Snowman': [((.56, 2.60, 1.41), 0, 'Left tailpipe'), ((-.56, 2.60, 1.41), 0, 'Right tailpipe')],
    'SawFish': [((0, 0, 0), 0, 'All four hubs')], 'Ant_L': [((1.0, -2.685, 2.0), 0, 'Both headlights')],
    'TsunamiFlippers': [((0, -.14, .75), 0, 'Steps on the side tanks')],
}
HUBS = {'F': 1.74, 'R': 1.74}; LAMP_SCALE = 1.25          # how far out the saw wheels sit, and how much bigger the headlight ants are than on the buggy
REPLACES = {'PinballMachine': ('BeachBlaster', 'Catcher'), 'TsunamiFlippers': ('WaveTaps', 'WhaleSignal'), 'SharkWasher': ('ChumBucket', 'Washer'), 'BathTub': ('DuckDispenser', 'Tuba'), 'RexMortar': ('Mortar', 'Rex'), 'SauceDancer': ('HotSauce', 'Washer')}
# every place as an empty in the .blend: Spot_Rex, Spot_Rex_2 and so on
SPOTS = {n + ('_%d' % (i + 1) if i else ''): q[:2] for n, L in PLACES.items() for i, q in enumerate(L) if n != 'WaveTaps'}
SPOTS.update(WaveTap_L=((1.05, .05, 1.47), 0), WaveTap_R=((-1.05, .05, 1.47), 0))
