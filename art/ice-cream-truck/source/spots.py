"""Where weapon parts go on the ice cream truck. Truck space, metres, Blender axes, +X is the truck's left. Part: [(position, turn about Z in degrees, name)], best place first."""
from math import cos, radians
RT, DECK = 2.325, 1.425
SEAT = lambda dy=0, a=0, z=.96: ((.33, .04 + .42 + dy, z + .22), a, 'Passenger seat')
HOOD = lambda a=0: ((0, -1.12, 1.375), a, 'Hood')
TAIL = lambda a=0: ((0, 3.26, .54), a, 'Behind the spoon')
FL, FR = (1.03, -1.60, 1.345), (-1.03, -1.60, 1.345)
BACK_L, BACK_R = (1.14, 1.44, 1.675), (-1.14, 1.47, 1.675)
PLACES = {
    'Speakers': [((0, 1.55, DECK), 0, 'Deck behind the seats'), ((0, -1.44, 1.335), 0, 'Hood, front')],
    'WaveTaps': [((1.06, -.06, .70), 0, 'Both running boards')],
    'ChumBucket': [((0, 3.00, .50), 180, 'Tow hitch')],
    'BeachBlaster': [((.42, .30, RT), 0, 'Roof, left half'), HOOD()],
    'Catcher': [((-.40, .40, RT), 0, 'Roof, right half'), HOOD()],
    'PinballMachine': [((0, .20, RT + .02), 0, 'Whole roof')],
    'Mortar': [(BACK_L, 0, 'Left rear fender'), HOOD()], 'RexMortar': [((1.14, 1.30, 1.675), 0, 'Left rear fender'), HOOD(180)],
    'DuckDispenser': [(BACK_R, 0, 'Right rear fender')], 'BathTub': [(FR, 180, 'Right front fender'), (FL, 180, 'Left front fender')],
    'WhaleSignal': [(FL, 0, 'Left front fender')], 'Tuba': [(FR, 32, 'Right front fender'), (FL, -32, 'Left front fender')],
    'Washer': [((0, .42, RT), 0, 'Roof, middle'), SEAT(0, 180), HOOD()], 'SharkWasher': [((0, .42, RT), 0, 'Roof, middle'), HOOD()],
    'Octopus': [((0, .42, RT), 180, 'Roof, middle'), HOOD(180), (FR, 180, 'Right front fender'), (FL, 180, 'Left front fender')],
    'Rex': [HOOD(180), (FR, 180, 'Right front fender'), (FL, 180, 'Left front fender'), TAIL(180)],
    'Podium': [((0, .42, RT), 180, 'Roof, middle'), HOOD(180), (FR, 180, 'Right front fender'), (FL, 180, 'Left front fender')],
    'Kennel': [HOOD(), SEAT(0, 180), ((0, .42, RT), 0, 'Roof, middle'), TAIL(180)],
    'Arcade': [SEAT(0, 0, .93), HOOD(), TAIL()], 'Tub': [HOOD(180), TAIL(), ((0, .42, RT), 180, 'Roof, middle'), (FR, 180, 'Right front fender')],
    'FryBox': [HOOD(180), TAIL(), ((0, .42, RT), 180, 'Roof, middle'), (FL, 180, 'Left front fender')], 'Toolbox': [SEAT(-.06, -90), TAIL(), HOOD(180)],
    'Flamingo': [((0, .42, RT), 180, 'Roof, middle'), HOOD(180), TAIL()],
    'HotSauce': [((-1.02, 2.70, .64), 0, 'Right exhaust'), ((1.02, 2.70, .64), 0, 'Left exhaust')], 'SauceDancer': [((-1.02, 2.70, .64), 0, 'Right exhaust'), ((1.02, 2.70, .64), 0, 'Left exhaust')],
    'TsunamiFlippers': [((0, -.02, .18), 0, 'Both running boards')],
}
REPLACES = {'PinballMachine': ('BeachBlaster', 'Catcher'), 'TsunamiFlippers': ('WaveTaps', 'WhaleSignal'), 'SharkWasher': ('ChumBucket', 'Washer'), 'BathTub': ('DuckDispenser', 'Tuba'), 'RexMortar': ('Mortar', 'Rex'), 'SauceDancer': ('HotSauce', 'Washer')}
