"""Which parts show at which tier. Pure Python, no Blender. PROP is Property ladder, MOVE is Always moving."""
legal = lambda prop, move: min(prop, move) <= 2
house = lambda prop, move: 'hotel' if prop >= 6 else 'villa' if prop >= 3 else 'parcel' if move >= 6 else 'van' if move >= 3 else 'hut'
mode = lambda prop, move: {'hotel': 'hotel', 'parcel': 'parcel', 'van': 'van'}.get(house(prop, move), 'legs')
SIDES = ('L', 'R')
LEGS = [s + str(k) for s in SIDES for k in (1, 2, 3)]
always = lambda p, m: True
PARTS = [(n, always) for n in ['HC_Body', 'HC_Mouth', 'HC_Collar', 'HC_Tie', 'HC_Doorbell'] + ['HC_%s_%s' % (n, s) for s in SIDES for n in ('Cheek', 'Stalk', 'Eye', 'Lid', 'Brow', 'UpArm', 'Forearm', 'Claw', 'Finger')]]
PARTS += [('HC_Spikes', lambda p, m: house(p, m) != 'van'), ('HC_Plate', lambda p, m: p < 6), ('HC_Clipboard', always), ('HC_Hut', lambda p, m: house(p, m) == 'hut')]
PARTS += [('HC_%s_%s' % (n, l), lambda p, m: house(p, m) != 'van') for l in LEGS for n in ('Thigh', 'Shin')] + [('HC_Foot_' + l, lambda p, m: m < 1) for l in LEGS]
PARTS += [('P1_Knocker', lambda p, m: p >= 1), ('P1_Ring', lambda p, m: p >= 1), ('P2_Chimney', lambda p, m: p >= 2)]
PARTS += [('P2_Rope_' + h.capitalize(), lambda p, m, h=h: p >= 2 and house(p, m) == h) for h in ('hut', 'villa', 'hotel', 'van', 'parcel')]
PARTS += [('P3_Villa', lambda p, m: 3 <= p < 6), ('P3_Lounger', lambda p, m: 3 <= p < 5)] + [(n, lambda p, m: 4 <= p < 6) for n in ('P4_Balcony', 'P4_Lobster_L', 'P4_Lobster_R', 'P4_Pot_L', 'P4_Pot_R')]
PARTS += [(n, lambda p, m: p == 5) for n in ('P5_Extension', 'P5_Mast', 'P5_Crane', 'P5_Load')] + [(n, lambda p, m: p >= 6) for n in ('P6_Hotel', 'P6_Door', 'P6_Chute')]

PARTS += [('M1_Shoe_' + l, lambda p, m: m >= 1 and house(p, m) != 'van') for l in LEGS] + [('M2_Blanket', lambda p, m: m >= 2 and house(p, m) != 'van'), ('M2_Map', lambda p, m: m >= 2)]
VAN = lambda p, m: 3 <= m < 6
PARTS += [(n, VAN) for n in ['M3_Van', 'M3_Awning', 'M3_Shoes'] + ['M3_%s_%s' % (n, w) for w in ('FL', 'FR', 'BL', 'BR') for n in ('Strut', 'Wheel')]]
PARTS += [(n, lambda p, m: m >= 4) for n in ('M4_Keys', 'M4_Duck')] + [('M5_Mate_' + n, lambda p, m: m == 5) for n in ('Teapot', 'Boot', 'Bucket')]
PARTS += [(n, lambda p, m: m >= 6) for n in ('M6_Parcel', 'M6_Drill')]


def visible(prop, move): return [n for n, rule in PARTS if rule(prop, move)]


MIXES = [(p, m) for p in range(7) for m in range(7) if legal(p, m)]


def together(a, b):
    """Can these two parts ever show at the same time?"""
    if a == b: return True
    rules = dict(PARTS)
    return a in rules and b in rules and any(rules[a](*q) and rules[b](*q) for q in MIXES)
