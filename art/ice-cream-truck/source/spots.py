"""Where weapon parts go on the ice cream truck. Truck space, metres, Blender axes, +X is the truck's left. Part: [(position, turn about Z in degrees, name)], best place first."""
from math import cos, radians
RT, DECK = 2.325, 1.425
SEAT = lambda dy=0, a=0, z=.96: ((.33, .04 + .42 + dy, z + .22), a, 'Passenger seat')
HOOD = lambda a=0: ((0, -1.12, 1.375), a, 'Hood')
TAIL = lambda a=0: ((0, 3.26, .54), a, 'Behind the spoon')
FL, FR = (1.03, -1.60, 1.345), (-1.03, -1.60, 1.345)
BACK_L, BACK_R = (1.14, 1.44, 1.675), (-1.14, 1.47, 1.675)
PLACES = {
    'Speakers': [((0, 1.63, DECK), 0, 'Deck behind the seats'), ((0, -1.44, 1.335), 0, 'Hood, front')],
    'WaveTaps': [((1.06, -.06, .70), 0, 'Both running boards')],
    'ChumBucket': [((0, 3.00, .50), 180, 'Tow hitch')],
    'BeachBlaster': [((.42, .30, RT), 0, 'Roof, left half'), HOOD(), ((-1.14, 1.58, 1.675), 0, 'Right rear fender'), ((1.14, 1.56, 1.675), 0, 'Left rear fender')],
    'Catcher': [((-.40, .40, RT), 0, 'Roof, right half'), HOOD()],
    'PinballMachine': [((0, .20, RT + .02), 0, 'Whole roof')],
    'Mortar': [(BACK_L, 0, 'Left rear fender'), HOOD(), ((1.0, -1.60, 1.345), 0, 'Left front fender')], 'RexMortar': [((1.14, 1.30, 1.675), 0, 'Left rear fender'), HOOD(180), ((-1.10, -1.36, 1.345), 0, 'Right front fender'), ((1.10, -1.36, 1.345), 0, 'Left front fender'), ((0, 3.42, .56), 180, 'Behind the spoon')],
    'DuckDispenser': [(BACK_R, 0, 'Right rear fender')], 'BathTub': [(FR, 180, 'Right front fender'), (FL, 180, 'Left front fender')],
    'WhaleSignal': [(FL, 0, 'Left front fender')], 'Tuba': [(FR, 32, 'Right front fender'), (FL, -32, 'Left front fender')],
    'Washer': [((0, .42, RT), 0, 'Roof, middle'), SEAT(0, 180), HOOD(), (FR, 180, 'Right front fender'), (FL, 180, 'Left front fender')], 'SharkWasher': [((0, .42, RT), 0, 'Roof, middle'), HOOD(), (FR, 180, 'Right front fender'), (FL, 180, 'Left front fender'), ((0, 3.16, .54), 0, 'Behind the spoon')],
    'Octopus': [((0, .42, RT), 180, 'Roof, middle'), HOOD(180), (FR, 180, 'Right front fender'), (FL, 180, 'Left front fender'), ((-1.14, 1.58, 1.675), 180, 'Right rear fender'), ((1.14, 1.56, 1.675), 180, 'Left rear fender')],
    'Rex': [HOOD(180), (FR, 180, 'Right front fender'), (FL, 180, 'Left front fender'), TAIL(180), ((-1.14, 1.58, 1.675), 180, 'Right rear fender')],
    'Podium': [((0, .42, RT), 180, 'Roof, middle'), HOOD(180), (FR, 180, 'Right front fender'), (FL, 180, 'Left front fender'), ((-1.14, 1.58, 1.675), 180, 'Right rear fender'), ((1.14, 1.56, 1.675), 180, 'Left rear fender')],
    'Kennel': [HOOD(), SEAT(0, 180), ((0, .42, RT), 0, 'Roof, middle'), TAIL(180), (FR, 180, 'Right front fender'), (FL, 180, 'Left front fender')],
    'Arcade': [SEAT(0, 0, .93), HOOD(), TAIL(), (FR, 180, 'Right front fender'), (FL, 180, 'Left front fender')], 'Tub': [HOOD(180), TAIL(), ((0, .42, RT), 180, 'Roof, middle'), (FR, 180, 'Right front fender'), (FL, 180, 'Left front fender'), ((-1.14, 1.58, 1.675), 180, 'Right rear fender')],
    'FryBox': [HOOD(180), TAIL(), ((0, .42, RT), 180, 'Roof, middle'), (FL, 180, 'Left front fender'), (FR, 180, 'Right front fender'), ((-1.14, 1.56, 1.675), 180, 'Right rear fender'), ((1.14, 1.56, 1.675), 180, 'Left rear fender')], 'Toolbox': [SEAT(-.06, -90), TAIL(), HOOD(180), (FR, 180, 'Right front fender'), (FL, 180, 'Left front fender')],
    'Flamingo': [((0, .42, RT), 180, 'Roof, middle'), HOOD(180), TAIL(), (FR, 180, 'Right front fender'), (FL, 180, 'Left front fender')],
    'HotSauce': [((-1.02, 2.70, .64), 0, 'Right exhaust'), ((1.02, 2.70, .64), 0, 'Left exhaust')], 'SauceDancer': [((-1.02, 2.70, .64), 0, 'Right exhaust'), ((1.02, 2.70, .64), 0, 'Left exhaust')],
    'Snowman': [((1.02, 2.70, .64), 0, 'Left exhaust'), ((-1.02, 2.70, .64), 0, 'Right exhaust')],
    'SawFish': [((0, 0, 0), 0, 'All four hubs')], 'Ant_L': [((.63, -2.30, 1.15), 0, 'Both headlights')],
    'TsunamiFlippers': [((0, -.02, .18), 0, 'Both running boards')],
}
HUBS = {'F': 1.23, 'R': 1.40}; LAMP_SCALE = 1.0          # how far out the saw wheels sit, and how much bigger the headlight ants are than on the buggy
REPLACES = {'PinballMachine': ('BeachBlaster', 'Catcher'), 'TsunamiFlippers': ('WaveTaps', 'WhaleSignal'), 'SharkWasher': ('ChumBucket', 'Washer'), 'BathTub': ('DuckDispenser', 'Tuba'), 'RexMortar': ('Mortar', 'Rex'), 'SauceDancer': ('HotSauce', 'Washer')}
