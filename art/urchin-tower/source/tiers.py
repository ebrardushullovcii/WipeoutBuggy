"""Which part shows at which tier. One table for the game, the pictures and the checks. a = Playtime, b = Sharp lessons."""
always = lambda a, b: True
PARTS = [(n, always) for n in '''AO_Ground AO_Fence AO_Days AO_Plate AO_Hooks AO_Body AO_Legs AO_Eye_L AO_Eye_R AO_Lid_L AO_Lid_R AO_LidLow_L AO_LidLow_R AO_Brow_L AO_Brow_R
AO_Glasses AO_Mouth AO_Mouth_Oh AO_Child'''.split()] + [
    ('AO_UpArm_L', lambda a, b: b < 2), ('AO_Arm_L', lambda a, b: b < 2), ('AO_UpArm_R', lambda a, b: b < 2), ('AO_Arm_R', lambda a, b: b < 2),
    ('AO_Apron', lambda a, b: b < 6), ('AO_Chair', lambda a, b: b < 6), ('AO_Slide', lambda a, b: a < 3), ('AO_Bun', lambda a, b: b < 3),
    ('AO_Spines', lambda a, b: b < 1), ('AO_Spines_BackL', lambda a, b: b < 1 and a < 4), ('AO_Spines_BackR', lambda a, b: b < 1 and a < 1), ('AO_Spines_Limp', lambda a, b: b < 1),
    ('S1_Spines', lambda a, b: 1 <= b < 3), ('S1_Spines_BackL', lambda a, b: 1 <= b < 3 and a < 4), ('S1_Spines_BackR', lambda a, b: 1 <= b < 3 and a < 1), ('S1_Spines_Limp', lambda a, b: 1 <= b < 3),
    ('P1_Bunk', lambda a, b: a >= 1), ('P2_Rope', lambda a, b: a >= 2),
    ('P3_Frame', lambda a, b: 3 <= a < 6), ('P3_Slide', lambda a, b: 3 <= a < 6), ('P3_SlideLegs', lambda a, b: 3 <= a < 6), ('P3_Hopscotch', lambda a, b: a >= 3),
    ('P4_Pole', lambda a, b: 4 <= a < 6), ('P4_Bell', lambda a, b: 4 <= a < 6), ('P4_Clapper', lambda a, b: 4 <= a < 6), ('P5_Tent', lambda a, b: a == 5),
    ('P6_School', lambda a, b: a >= 6), ('P6_Sign', lambda a, b: a >= 6), ('P6_Slide', lambda a, b: a >= 6), ('P6_Children', lambda a, b: a >= 6), ('P6_Tower', lambda a, b: a >= 6), ('P6_Bell', lambda a, b: a >= 6),
    ('S1_Sharpener', lambda a, b: 1 <= b < 6), ('S2_UpArm_L', lambda a, b: 2 <= b < 6), ('S2_Arm_L', lambda a, b: 2 <= b < 6), ('S2_UpArm_R', lambda a, b: 2 <= b < 6), ('S2_Arm_R', lambda a, b: 2 <= b < 6),
    ('S3_Crest', lambda a, b: 3 <= b < 5), ('S3_Crest_Limp', lambda a, b: 3 <= b < 5), ('S3_Band', lambda a, b: 3 <= b < 6), ('S3_Sister', lambda a, b: 3 <= b < 6), ('S3_SisterLids', lambda a, b: 3 <= b < 6), ('S3_SisterPhone', lambda a, b: 3 <= b < 6),
    ('S4_Chart', lambda a, b: b >= 4), ('S5_Crest', lambda a, b: b == 5), ('S5_Crest_Limp', lambda a, b: b == 5), ('S5_Shoes', lambda a, b: b == 5),
    ('S6_Desks', lambda a, b: b >= 6), ('S6_Seat', lambda a, b: b >= 6), ('S6_Gown', lambda a, b: b >= 6), ('S6_Crest', lambda a, b: b >= 6), ('S6_Crest_Limp', lambda a, b: b >= 6), ('S6_Cap', lambda a, b: b >= 6),
    ('S6_UpArm_L', lambda a, b: b >= 6), ('S6_Arm_L', lambda a, b: b >= 6), ('S6_UpArm_R', lambda a, b: b >= 6), ('S6_Arm_R', lambda a, b: b >= 6), ('S6_Beanbag', lambda a, b: b >= 6),
]


def lift(a, b):
    """How high AO_Lift goes: her seat, and everything around it."""
    return 11.0 if a >= 6 else 7.2 if a >= 3 else 6.7 if b >= 6 else 0.


def legal(a, b): return 0 <= min(a, b) <= 2 and max(a, b) <= 6


MIXES = [(a, b) for a in range(7) for b in range(7) if legal(a, b)]


def visible(a, b): return [n for n, f in PARTS if f(a, b)]
