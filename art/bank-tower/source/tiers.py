"""One table for the export, the pictures, the checks and the README. (s, l) = Savings tier, Loan shark tier."""
always = lambda s, l: True
never = lambda s, l: False
bank = lambda s, l: l < 3                       # her own little bank
own = lambda s, l: s < 3                        # her own shell, not the golden one
old = lambda s, l: 3 <= l < 6                   # the shark's bank, before the takeover


def shark_names(pre, legs):
    about = dict(Body='Suit, turns at the hips', Head='Head, pivot in the neck', Jaw='Lower jaw, local X', Lid_L='Eyelid, local X', Lid_R='Eyelid, local X', Arm_L='Upper arm', Arm_R='Upper arm', Fore_L='Forearm', Fore_R='Forearm', Hand_L='Hand', Hand_R='Hand with the briefcase',
                 Case='Briefcase, pivot in the handle', CaseFront='Its front half with teeth, opens at the bottom on local X', Thigh_L='Thigh', Thigh_R='Thigh', Shin_L='Shin and shoe', Shin_R='Shin and shoe')
    where = dict(L3='the shark in the window', L6='the shark in his office', X='the shark on his feet. Own root')[pre]
    return [(pre + '_Shark', 'Empty. Holds ' + where)] + [(f'{pre}_Shark_{n}', t) for n, t in about.items() if legs or n[:2] not in ('Th', 'Sh')]


PARTS = [                                       # name, when it shows, what it is
    ('CL_Ground', always, 'Root, origin on the ground: stone square with a brass edge'),
    ('CL_Steps', always, 'Marble steps, the blocks under the columns, number plate, opening hours'),
    ('CL_Bank', bank, 'The little bank with its counter and barred window'),
    ('CL_Columns', bank, 'Two marble columns'),
    ('CL_Beam', bank, 'Stone beam with the name'),
    ('CL_Head', always, 'Empty. Holds all of her. Its place and size change with some tiers, see "place" in parts.json'),
    ('CL_Nod', always, 'Empty. Leans and nods in the moves'),
    ('CL_Shell', own, 'Lower half of the shell, with her lower lip'),
    ('CL_Jaw', own, 'Empty at the hinge. Local X: 0 is shut, -50 as built'),
    ('CL_Lid', own, 'Upper half of the shell, with her upper lip'),
    ('CL_Hat', own, 'Hat with a net. Turns against the shell, so it stays upright'),
    ('CL_Curls', always, 'Her hair: brass hinge and curls'),
    ('CL_Cushion', always, 'Red velvet cushion'),
    ('CL_Eye_L', always, 'Pearl, turns about its middle'), ('CL_Eye_R', always, 'Pearl, turns about its middle'),
    ('CL_Upper_L', always, 'Eyelid with lashes, local X'), ('CL_Upper_R', always, 'Eyelid with lashes, local X'),
    ('CL_Brow_L', always, 'Eyebrow'), ('CL_Brow_R', always, 'Eyebrow'),
    ('CL_Pearls', always, 'Pearl necklace with an XP star, swings on local X'),
    ('CL_Arm_L', always, 'Upper arm, pivot in the shoulder'), ('CL_Arm_R', always, 'Upper arm, pivot in the shoulder'),
    ('CL_Fore_L', always, 'Forearm, pivot in the elbow'), ('CL_Fore_R', always, 'Forearm, pivot in the elbow'),
    ('CL_Hand_L', always, 'Satin glove'), ('CL_Hand_R', always, 'Satin glove'),
    ('CL_Star', always, 'The XP star between two fingers'),
    ('CL_Pile_1', never, 'Savings, up to a quarter full. The game shows one of the four, or none'),
    ('CL_Pile_2', never, 'Savings, up to half full'), ('CL_Pile_3', always, 'Savings, up to three quarters full'), ('CL_Pile_4', never, 'Savings, full'),
    ('CL_Glow', never, 'Violet light between the two halves. Only while she is nearly shut and has savings'),
    ('CL_KO_Padlock', never, 'Knocked out: chain and padlock'), ('CL_KO_Sign', never, 'Knocked out: CLOSED FOR LUNCH'), ('CL_KO_Spill', never, 'Knocked out: XP on the steps'),
    *[(f'S1_Arm_{k}', lambda s, l: s >= 1, 'Folding arm, stretches along local Z') for k in (1, 2, 3, 4)],
    *[(f'S1_Glove_{k}', lambda s, l: s >= 1, 'White glove with a net, at the end of the folding arm') for k in (1, 2, 3, 4)],
    ('S2_Vault', lambda s, l: s >= 2, 'Steel vault door, 5 m across'), ('S2_Wheel', lambda s, l: s >= 2, 'Its wheel, turns around the axis 0.8, -0.6, 0'),
    ('S3_Shell', lambda s, l: s >= 3, 'Golden lower half'), ('S3_Jaw', lambda s, l: s >= 3, 'Empty at the hinge. Local X: 0 is shut, -80 as built'), ('S3_Lid', lambda s, l: s >= 3, 'Golden upper half'), ('S3_Hat', lambda s, l: s >= 3, 'The same hat'),
    ('S3_Cards', lambda s, l: 3 <= s < 6, 'Fan of seven golden cards'),
    ('S4_Register', lambda s, l: 4 <= s < 6, 'Cash register'), ('S4_Drawer', lambda s, l: 4 <= s < 6, 'Its drawer, slides on local Y, 0 to -0.8'), ('S4_Coupons', lambda s, l: 4 <= s < 6, 'Strip of coupons down to the ground'),
    ('S5_Umbrella', lambda s, l: s == 5, 'Umbrella upside down, full of coins'), ('S5_Glass', lambda s, l: s == 5, 'Its see-through canopy'),
    ('S6_Fountain', lambda s, l: s == 6, 'Three golden shells above each other'), ('S6_XP', lambda s, l: s == 6, 'The XP in them'), ('S6_Falls', lambda s, l: s == 6, 'XP that runs from one to the next'),
    ('S6_Stars', lambda s, l: s == 6, 'Stars on the falls. Slide down 1.05 m and start again'), ('S6_Gown', lambda s, l: s == 6, 'Evening gown, legs and a train'),
    ('L1_Contracts', lambda s, l: l >= 1, 'Two contracts that roll down the steps'), ('L1_Pen', lambda s, l: l >= 1 and not (s >= 2 and l == 6), 'Fountain pen on a chain. Makes room for the vault door at Loan shark 6'),
    ('L2_CashMachine', lambda s, l: l >= 2, 'Cash machine around the left column'),
    ('L3_Bank', old, 'The bank in black marble, a floor higher, with a big window'), ('L3_Columns', old, 'Black marble columns'), ('L3_Beam', old, 'Black beam'), ('L3_Neon', old, 'Neon sign, EASY MONEY'),
    *[(n, old, t) for n, t in shark_names('L3', False)],
    ('L4_CashMachine', lambda s, l: l >= 4, 'The second cash machine'), ('L4_Carpet', lambda s, l: l >= 4, 'Red carpet and velvet ropes'),
    ('L5_Fish_1', lambda s, l: l >= 5, 'Pilot fish who pushes the hand truck'), ('L5_Fish_2', lambda s, l: l >= 5, 'Pilot fish with the paperwork'), ('L5_HandTruck', lambda s, l: l >= 5, 'Hand truck with boards and pots, pivot at the wheels'),
    ('L6_Tower', lambda s, l: l == 6, 'Skyscraper in the shape of a shark fin, with the office'), ('L6_Desk', lambda s, l: l == 6, 'His desk and chair'), ('L6_Reception', lambda s, l: l == 6, 'Reception desk under her'),
    *[(n, lambda s, l: l == 6, t) for n, t in shark_names('L6', True)],
    ('X_Sack', never, 'Sack of XP that flies to the car, 0.8 m. Own root'), ('X_Coupon', never, 'Coupon on a spring for the roof of another tower, 2.5 m. Own root'), ('X_Contract', never, 'Contract that wraps around a surfer. Own root'),
    *[(n, never, t) for n, t in shark_names('X', True)],
]


def legal(s, l): return min(s, l) <= 2
def visible(s, l): return [n for n, rule, _ in PARTS if rule(s, l)]


def place(s, l):
    'how far CL_Head moves from where it was built, and its size'
    if s == 6: return (0, .55, 13.25), .60
    if l == 6: return (0, -1.6, -.42), .62
    if l >= 3: return (0, 0, 3.25), 1.
    return (0, 0, 0), 1.
