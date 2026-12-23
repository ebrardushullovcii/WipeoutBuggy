"""One table drives the export, the pictures, the checks and the README. (t, s) = Team spirit tier, Star signing tier."""
N_ = lambda t, s: False
A_ = lambda t, s: True
PARTS = [  # name, rule, what it is
    ('TT_Ground', A_, 'Root, origin on the ground: floor plate, number plate, two flag poles'),
    ('TT_Counter', lambda t, s: t < 5, 'Sales counter with rolled shirts and two signs'),
    ('TT_Piles', lambda t, s: t < 2, 'Folded shirts on the counter'),
    ('TT_Flag_L', lambda t, s: t < 6 and s < 6, 'Flag, swings on local Z'),
    ('TT_Flag_R', lambda t, s: t < 6 and s < 6, 'Flag, swings on local Z'),
    ('TT_Coil', A_, 'Rolled-up tail with two socks and one shoe, turns on X'),
    ('TT_Body', A_, 'Torso. Everything above the tail hangs from it. Turns on Z to aim'),
    ('TT_Shirt', lambda t, s: t < 3, 'The tank top that is far too tight'),
    ('TT_Fin', lambda t, s: s < 3, 'Back fin, flutters on Z'),
    ('TT_Neck1', A_, 'Lower half of the neck'), ('TT_Neck2', A_, 'Upper half of the neck'),
    ('TT_Head', A_, 'Head with upper lip, teeth and lower lids'), ('TT_Jaw', A_, 'Lower jaw, X: 0 grin, +16 shouting'),
    ('TT_Cheek_L', A_, 'Cheek, scale 1 to 1.55 before a shot'), ('TT_Cheek_R', A_, 'Cheek, scale 1 to 1.55 before a shot'),
    ('TT_Eye_L', A_, 'Eyeball, turns about its center'), ('TT_Eye_R', A_, 'Eyeball, turns about its center'),
    ('TT_Lid_L', A_, 'Upper lid, local X: 0 as built (open), +95 shut'), ('TT_Lid_R', A_, 'Upper lid, local X: 0 as built (open), +95 shut'),
    ('TT_Brow_L', A_, 'Eyebrow'), ('TT_Brow_R', A_, 'Eyebrow'),
    ('TT_Visor', A_, 'Foam visor, slides over the eyes when he is out'),
    ('TT_Snout', lambda t, s: s < 4, 'The cannon. Pivot at the base, squashes along local Y'),
    ('TT_Loaded', lambda t, s: s < 4, 'The shirt in the snout. Hide it when it leaves'),
    ('TT_Upper_L', A_, 'Upper arm, pivot in the shoulder'), ('TT_Upper_R', A_, 'Upper arm, pivot in the shoulder'),
    ('TT_Fore_L', A_, 'Forearm, pivot in the elbow'), ('TT_Fore_R', A_, 'Forearm, pivot in the elbow'),
    ('TT_Hand_L', lambda t, s: s < 2, 'Fin with four fingers, pivot in the wrist'), ('TT_Hand_R', lambda t, s: s < 2, 'Fin with four fingers, pivot in the wrist'),
    ('TT_Foam', lambda t, s: s < 2 and t < 4, 'Giant foam finger'),
    ('T1_Rail', lambda t, s: 1 <= t < 6, 'Clothes rail, 8 m, with 17 shirts'),
    ('T2_Can', lambda t, s: t >= 2, 'Giant can of spray starch'), ('T2_Board', lambda t, s: t >= 2, 'Ironing board and iron'), ('T2_FX_Spray', N_, 'A puff of starch, while a shot gets ready'),
    ('T3_Washer', lambda t, s: t >= 3, 'Washing machine instead of a belly'), ('T3_Drum', lambda t, s: t >= 3, 'Drum with shirts, spins on Y'), ('T3_Glass', lambda t, s: t >= 3, 'Round glass door'),
    ('T3_Shirt', lambda t, s: t >= 3, 'What the washing machine left of his shirt'), ('T3_Snout_L', lambda t, s: t >= 3, 'Second snout'), ('T3_Snout_R', lambda t, s: t >= 3, 'Third snout'),
    ('T4_Pom_L', lambda t, s: t >= 4, 'Pompom'), ('T4_Pom_R', lambda t, s: t >= 4, 'Pompom'),
    ('T4_Crabs_A', lambda t, s: 4 <= t < 6, 'Three cheering crabs, hop on Z'), ('T4_Crabs_B', lambda t, s: 4 <= t < 6, 'The two crabs in between'),
    ('T5_Box', lambda t, s: t >= 5, 'Donation box as big as a garage'),
    ('T6_Stands', lambda t, s: t == 6, 'Four curved grandstands'), ('T6_Lights', lambda t, s: t == 6, 'Four floodlight masts'), ('T6_Score', lambda t, s: t == 6, 'Scoreboard'),
] + [(f'T6_Fans_{i}', lambda t, s: t == 6, f'Block {i} of 8 of the crowd, jumps on Z for the wave') for i in range(1, 9)] + [
    ('S1_Tape', lambda t, s: s >= 1, 'Measuring tape as a scarf'), ('S1_Pole', lambda t, s: 1 <= s < 6, 'Pole on his back'), ('S1_Shirt', lambda t, s: 1 <= s < 6, 'A shirt that could fit the buggy, sways on Y'),
    ('S2_Glove_L', lambda t, s: s >= 2, 'Goalkeeper glove'), ('S2_Glove_R', lambda t, s: s >= 2, 'Goalkeeper glove'), ('S2_Pads', lambda t, s: s >= 2, 'Two shin pads on one tail'), ('S2_Guard', lambda t, s: s >= 2, 'Mouthguard on a string'),
    ('S3_Coat', lambda t, s: s >= 3, "Coach's coat"), ('S3_Upper_L', lambda t, s: s >= 3, 'Sleeve'), ('S3_Upper_R', lambda t, s: s >= 3, 'Sleeve'), ('S3_Fore_L', lambda t, s: s >= 3, 'Sleeve'), ('S3_Fore_R', lambda t, s: s >= 3, 'Sleeve'),
    ('S3_Board', lambda t, s: 3 <= s < 6, 'Tactics board, 8 m wide'), ('S3_Bench', lambda t, s: s >= 3, "Substitutes' bench"), ('S3_Subs', lambda t, s: s >= 3, 'Three substitutes, bounce on Z'), ('S3_Headset', lambda t, s: s >= 3, 'Headset'),
    ('S4_Cannon', lambda t, s: s >= 4, 'A real cannon instead of the snout'), ('S4_Loaded', lambda t, s: s >= 4, 'The XXXL shirt in the cannon. Hide it when it leaves'), ('S4_FX_Fuse', lambda t, s: s >= 4, 'Spark on the fuse'),
    ('S5_Cabinet', lambda t, s: s >= 5, 'Trophy cabinet, 9 m tall'), ('S5_Glass', lambda t, s: s >= 5, 'Its glass doors'),
    ('S6_Seat', lambda t, s: s == 6, 'Golden helicopter seat'), ('S6_Rotor', lambda t, s: s == 6, 'Rotor, spins on Z'), ('S6_TailRotor', lambda t, s: s == 6, 'Tail rotor, spins on X'),
    ('S6_Pen', lambda t, s: s == 6, 'Golden pen, as tall as he is. Pivot at the nib'), ('S6_Contract', lambda t, s: s == 6, 'The contract'), ('S6_Booms', lambda t, s: s == 6, 'Arms for the cameras'),
] + [(f'S6_Cam_{i}', lambda t, s: s == 6, f'TV camera {i}, turns about its center') for i in range(1, 5)] + [
    ('S6_Poles', lambda t, s: s == 6, 'Two golden poles, 25 m'), ('S6_Sail', lambda t, s: s == 6, 'The shirt between them. Unrolls: scale Z from 0.05 to 1'),
    ('TT_Tongue', N_, 'Tongue, only when he is knocked out'), ('TT_Folded', N_, 'His folded shirt, on his belly when he is knocked out'), ('TT_Tail_Flat', N_, 'The tail unrolled, takes the place of TT_Coil when he is knocked out'),
    ('X_Shirt_Roll', N_, 'The rolled-up shirt that flies, 1.2 m, pivot in the middle'),
]


def legal(t, s): return min(t, s) <= 2 and max(t, s) <= 6
def visible(t, s): return [n for n, f, _ in PARTS if f(t, s)]
