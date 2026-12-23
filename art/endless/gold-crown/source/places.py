"""Where the crown sits on each of the 18 finished towers. All in the space of the tower at rest: metres, Z up, front is -Y.

(tower, tiers): (part it hangs on, place of the crown's origin, tilt in degrees x y z, size, pieces)
pieces: c = velvet cushion, s = the surfer stuck in it, h = nothing holds the crown up, so it plays GC_Hover. The gold itself always shows.
"""
PLACES = {
    ('cannon', 6, 2): ('RT_Tilt_X', (0, .25, 23.5), (3, -5, 0), 1.35, 'cs'),
    ('cannon', 2, 6): ('RT_Tilt_X', (0, .04, 23.4), (4, 7, 0), 1.15, 'csh'),
    ('freezer', 6, 2): ('Core_Penguin_Yaw', (0, -1.25, 22.1), (5, 9, 0), 1.0, 'cs'),
    ('freezer', 2, 6): ('Core_Penguin_Yaw', (0, -.2, 16.1), (4, -5, 0), 1.0, 'cs'),
    ('fan', 6, 2): ('GF_H6_Hurricane', (0, .35, 20.9), (4, 6, 0), 1.2, 'cs'),
    ('fan', 2, 6): ('GF_T6_Carousel', (0, .6, 19.75), (0, 0, 0), 1.0, 'c'),
    ('lightning', 6, 2): ('LW_Head', (0, 0, 24.1), (4, -7, 0), 1.05, 'csh'),
    ('lightning', 2, 6): ('LW_Head', (.85, 0, 19.6), (3, 10, 0), .95, 'cs'),
    ('decoy', 6, 2): ('A6_Statue', (0, -.5, 24.35), (3, -7, 0), 1.1, 'cs'),
    ('decoy', 2, 6): ('BP_Body', (0, -.1, 13.7), (4, 6, 0), 1.15, 'cs'),
    ('ramp', 6, 2): ('KK_Head', (0, -.15, 15.7), (7, 0, 0), .66, 'cs'),
    ('ramp', 2, 6): ('KK_Head', (0, -.15, 15.7), (7, 0, 0), .66, 'cs'),
    ('lighthouse', 6, 2): ('S6_SmallHat', (0, 0, 24.2), (4, 9, 0), .85, 'cs'),
    ('lighthouse', 2, 6): ('GL_Yaw', (0, .35, 23.6), (3, 6, 0), 1.05, 'csh'),
    ('whirlpool', 6, 2): ('GU_Body', (0, .2, 17.9), (8, 5, 0), 1.1, 'csh'),
    ('whirlpool', 2, 6): ('GU_Lid', (0, .45, 16.45), (9, -8, 0), .85, 'cs'),
    ('lifeguard', 6, 2): ('R2_TaxiSign', (0, 1.75, 17.9), (3, -7, 0), 1.1, 'cs'),
    ('lifeguard', 2, 6): ('R6_Heli', (0, -.08, 22.62), (0, 0, 0), 1.0, 'cs'),
}
