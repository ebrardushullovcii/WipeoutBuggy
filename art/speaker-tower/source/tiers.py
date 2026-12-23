"""Which part shows at which tier. One table for the game, the pictures and the checks. a = Big Talk, b = Audiobook."""
SHEETS = ['MV_Sheet_' + n for n in ('Nobody', 'Riptide', 'BrainFreeze', 'Gusto', 'Livewire', 'BigPhony', 'Gurgle', 'Kicker', 'Glare', 'Whistler')]
def group(names, rule): return [(n, rule) for n in names.split()]
def armset(pre, rule, right=('Point', 'Thumb', 'Fist'), left=('Open', 'Point')): return group(' '.join([pre + 'Tape', '%sUpArm_R %sForearm_R %sUpArm_L %sForearm_L' % ((pre,) * 4)] + [pre + 'Hand_R_' + h for h in right] + [pre + 'Hand_L_' + h for h in left]), rule)
PARTS = group('MV_Stage MV_Chart ' + ' '.join(SHEETS) + ' MV_Legs MV_Torso', lambda a, b: True) + group('MV_Trousers', lambda a, b: a < 3) + group('MV_Knobs', lambda a, b: b < 1) + group('MV_Chest MV_Tie MV_Head MV_Cone MV_Eye_L MV_Lid_L MV_Brow_L MV_Eye_R MV_Lid_R MV_Brow_R MV_Hair MV_Headset', lambda a, b: a < 6) + group('MV_Jacket', lambda a, b: a < 3 and b < 3)
PARTS += group('MV_UpArm_R MV_Forearm_R MV_Hand_R_Point MV_Hand_R_Thumb MV_Hand_R_Fist MV_Tape', lambda a, b: a < 3 and b < 3) + group('MV_UpArm_L MV_Forearm_L MV_Hand_L_Open MV_Hand_L_Point', lambda a, b: a < 3 and b < 2)
PARTS += group('B1_Pump B1_Bellows B1_Pedal', lambda a, b: a >= 1) + group('B1_Hose', lambda a, b: 1 <= a < 5) + group('B2_Reel', lambda a, b: a >= 2) + group('B2_Bundle', lambda a, b: 2 <= a < 6) + group('B2_Link', lambda a, b: 2 <= a < 5)
PARTS += group('B3_Trousers B3_Jacket B3_Pads', lambda a, b: 3 <= a < 6) + group('B3_Sign B3_Bulbs', lambda a, b: 3 <= a < 6) + group('B3_Plug', lambda a, b: 3 <= a < 5) + armset('B3_', lambda a, b: 3 <= a < 6)
PARTS += group('B4_Hug_1 B4_Hug_2 B4_Hug_3 B4_Hug_4', lambda a, b: a >= 4) + group('B5_Books B5_Lines', lambda a, b: a >= 5)
PARTS += group('B6_Trousers B6_Jacket B6_Chest B6_Cone B6_Head B6_Eye_L B6_Lid_L B6_Brow_L B6_Eye_R B6_Lid_R B6_Brow_R B6_Hair B6_Dial B6_Needle', lambda a, b: a >= 6) + armset('B6_', lambda a, b: a >= 6)
PARTS += group('A1_Deck A1_Reel_L A1_Reel_R', lambda a, b: b >= 1) + group('A2_Pencil', lambda a, b: b >= 2) + group('A2_UpArm_L A2_Forearm_L A2_Hand_L_Fist A2_Hand_L_Point', lambda a, b: b == 2 and a < 3)
PARTS += group('A3_Jacket A3_Flap_L A3_Flap_R', lambda a, b: b >= 3) + armset('A3_', lambda a, b: b >= 3, ('Fist', 'Point', 'Thumb'), ('Fist', 'Point')) + group('A4_Dice', lambda a, b: b >= 4) + group('A4_Aerial', lambda a, b: 4 <= b < 6)
PARTS += group('A5_Stand A5_Boom', lambda a, b: b >= 5) + group('A6_Mast A6_Sign A6_SignLit A6_Dish_L A6_Dish_R', lambda a, b: b >= 6)
def legal(a, b): return min(a, b) <= 2 and 0 <= min(a, b) and max(a, b) <= 6
LIFTED = ('MV_Legs', 'B3_Sign')
def lift(a, b): return 4.0 if a >= 5 else 0.0       # from Bestseller on he stands on his books: LIFTED parts are 4 m higher
def visible(a, b): return [n for n, f in PARTS if f(a, b)]
