"""Which part shows at which tier. One table for the game, the pictures and the checks. a = Scenic route, b = Rush hour."""
PARTS = [(n, lambda a, b: True) for n in 'NB_Base NB_Bucket NB_Body NB_Head NB_Mouth NB_Eye_L NB_Eye_R NB_Lid_L NB_Lid_R NB_Brow_L NB_Brow_R NB_Tusk NB_Big NB_Arm_R NB_Fin_R NB_Map NB_Cord_L NB_Cord_R'.split()]
PARTS += [(n, lambda a, b: not 4 <= a <= 5) for n in ('NB_Arm_L', 'NB_Fin_L', 'NB_Umbrella')]
PARTS += [('NB_Grass', lambda a, b: not 3 <= a <= 5 and b < 6)]
for k in range(1, 9):
    PARTS += [('NB_Arrow_%d' % k, lambda a, b: a < 3 and b < 1), ('R1_Arrow_%d' % k, lambda a, b: a < 3 and 1 <= b < 6)]
PARTS += [
    ('S1_Machine', lambda a, b: 1 <= a < 6), ('S1_Tickets', lambda a, b: a >= 1),
    ('S2_Post', lambda a, b: 2 <= a < 6), ('S2_Telescope', lambda a, b: 2 <= a < 6), ('S2_Rack', lambda a, b: 2 <= a < 6 and not 3 <= b < 6), ('S2_Cards', lambda a, b: 2 <= a < 6 and not 3 <= b < 6), ('S2_Rack_Low', lambda a, b: a == 2 and 3 <= b < 6), ('S2_Cards_Low', lambda a, b: a == 2 and 3 <= b < 6),
    ('S3_Island', lambda a, b: 3 <= a < 6), ('S3_Posts', lambda a, b: 3 <= a < 6), ('S3_Ring', lambda a, b: 3 <= a < 6), ('S3_Carousel', lambda a, b: 3 <= a < 6),
    ('S4_Arm_L', lambda a, b: 4 <= a < 6), ('S4_Fin_L', lambda a, b: 4 <= a < 6), ('S4_Umbrellas', lambda a, b: 4 <= a < 6), ('S4_Open', lambda a, b: 4 <= a < 6), ('S4_Headsets', lambda a, b: 4 <= a < 6), ('S4_Headset', lambda a, b: a >= 4),
    ('S5_Sign', lambda a, b: a == 5),
    ('S6_Roads', lambda a, b: a >= 6), ('S6_Pillars', lambda a, b: a >= 6), ('S6_Lamps', lambda a, b: a >= 6), ('S6_Cars', lambda a, b: a >= 6),
    ('R1_Swing', lambda a, b: a < 3 and 1 <= b < 6), ('R1_Rim', lambda a, b: b >= 1), ('R1_Weights', lambda a, b: b >= 1 and 3 <= a < 6),
    ('R2_Bucket_R', lambda a, b: b >= 2), ('R2_Bucket_L', lambda a, b: b >= 2 and not 4 <= a <= 5), ('R2_Bucket_L2', lambda a, b: b >= 2 and 4 <= a <= 5), ('R2_Roller', lambda a, b: b == 2), ('R2_Line', lambda a, b: b >= 2),
    ('R3_Shelter', lambda a, b: 3 <= b < 6), ('R3_Cap', lambda a, b: b >= 3),
    ('R4_Post', lambda a, b: 4 <= b < 6), ('R4_Button', lambda a, b: 4 <= b < 6), ('R5_Deck', lambda a, b: b == 5),
    ('R6_Station', lambda a, b: b >= 6), ('R6_Buses', lambda a, b: b >= 6), ('R6_Clock', lambda a, b: b >= 6)]
PARTS += [('R6_%s_%d' % (n, k), lambda a, b: b >= 6) for n in ('Hour', 'Minute') for k in range(1, 5)]
LOOSE = ['NB_Mouth_Talk', 'NB_KO_Sign']                        # no tier shows these, the moves and the game do
LIFT = 4.6                                                     # at Rush hour 6 he stands on the roof of the bus station
LIFTED = ('NB_Bucket', 'S1_Machine', 'S2_Post', 'S2_Rack')     # these four go up, and everything on them


def legal(a, b): return 0 <= min(a, b) <= 2 and max(a, b) <= 6
def visible(a, b): return [n for n, rule in PARTS if rule(a, b)]
def lift(a, b): return LIFT if b >= 6 else 0.
MIXES = [(a, b) for a in range(7) for b in range(7) if legal(a, b)]
