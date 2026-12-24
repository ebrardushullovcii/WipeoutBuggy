# The pictures themselves, run by shots.py
def her(clip, frame, loc, ang=0): return prop('Granny', loc, ang, clip, frame, 'Granny_Rig') + prop('Granny_Leash', loc, ang, clip, frame, 'Granny_Rig')
if SHOT == 'size':
    airport(); kid(); baggage(0, 'Walk', 1, (0, 0, 0), -4); baggage(1, 'Mid_Roll', 1, (-11.8, -3, 0), 8); baggage(2, 'Small_Run', 1, (-6.2, -8.5, 0), 14); tiny((14.8, -.5, 0), -14); buggy((5.4, -9.5, 0), 28); surfer((9.8, -8, 0), -10); shoot((1.2, -44, 6.6), (1.2, 0, 6.0), 41)
if SHOT == 'from-the-car': airport(); kid(); baggage(0, 'Walk', 8, (3.5, 3, 0), -12); buggy((0, -26, 0), 180); [surfer((x, y, 0), a, f) for x, y, a, f in ((-7, -8, 10, 4), (-4.5, -12, 20, 9), (10.5, -9, -20, 14))]; shoot((-1.8, -37, 5.2), (1.4, 0, 5.4), 30)
if SHOT == 'face': plain('f0c9a4'); baggage(0, 'Belt', 1, (0, 0, 0), 0); shoot((-7.5, -19, 9.2), (.1, -1, 8.0), 44)
if SHOT == 'middle': plain('ffe3b0'); baggage(1, 'Mid_Roll', 5, (0, 0, 0), 0); shoot((-5.2, -17, 5.4), (0, 0, 4.2), 44, (1400, 1300))
if SHOT == 'small': plain('bfe6e6'); baggage(2, 'Small_Run', 14, (0, 0, 0), 0); shoot((-2.4, -7.2, 2.3), (0, 0, 1.45), 50, (1400, 1300))
if SHOT == 'weak-spots':
    plain('d9ecf5'); baggage(0, 'Check_In', 34, (-9, 0, 0), 14); baggage(0, 'Timber_Loop', 12, (9.5, 8, 0), 16); shoot((0, -38, 18), (1.6, 1.5, 5.8), 34)
if SHOT == 'damage':
    plain('e9e2f3')
    for i, (s, d, c, f) in enumerate(((0, 0, 'Belt', 1), (0, 1, 'Belt', 1), (1, 0, 'Mid_Roll', 1), (1, 1, 'Mid_Stunned', 20), (2, 0, 'Small_Run', 14), (2, 1, 'Small_Stunned', 14), (3, 0, 'Wipeout', 60))): baggage(s, c, f, ((-21.5, -8.8, 1.2, 9.2, 15, 18.9, 22.9)[i], (0, 0, -1, -1, -2, -2, -2)[i], 0), (8, 5, 0, -4, -6, -8, -10)[i], bool(d))
    shoot((.4, -66, 8), (.4, 0, 6.3), 38, (2000, 760))
if SHOT == 'moves':
    plain('d3ead9'); W4 = 17
    for i, (s, c, f, z) in enumerate(((0, 'Entrance', 48, 0), (0, 'Check_In', 41, 0), (0, 'Timber', 41, 0), (0, 'Attack', 34, 0), (0, 'Burst_1', 22, 0))): baggage(s, c, f, (-2 * W4 + i * W4, -4, 0), 16)
    for i, (s, c, f) in enumerate(((1, 'Burst_1', 46), (1, 'Mid_Check_In', 30), (1, 'Mid_Laundry', 24), (1, 'Mid_Attack', 24), (1, 'Mid_Stunned', 20))): baggage(s, c, f, (-23 + i * 11.5, -26, 0), 16)
    for i, (c, f) in enumerate((('Small_Run', 6), ('Small_Bite', 17), ('Small_Hang', 10), ('Small_Attack', 10), ('Small_Stunned', 14))): baggage(2, c, f, (-12.4 + i * 6.2, -40, 0), 16)
    shoot((0, -92, 36), (0, -17, 3), 38, (2000, 1160))
if SHOT == 'ending':
    airport(); baggage(3, 'Wipeout', 148, (0, -8, 0)); her('Granny_Fetch', 148, (0, -8, 0)); shoot((1.6, -15.8, 2.2), (1.2, -8, 1.45), 38)
if SHOT == 'photo':
    airport(); baggage(3, 'Wipeout', 60, (0, -8, 0)); shoot((-.9, -13.6, 4.3), (0, -8, 1.75), 42, (1400, 1100))
if SHOT == 'pieces':
    plain('ffe0cf'); prop('Baggage_Case', (-9, 0, 0), 18); prop('Baggage_Flying', (-4.6, -6, 1.9), 24, pitch=-14, roll=12); prop('Baggage_Sock', (-2.2, -7, .3), 20); prop('Baggage_Sock', (-1.2, -6.2, .3), -70); prop('Baggage_Shell_Big', (3.4, 2, 0), -24); prop('Baggage_Shell_Middle', (12.4, -1, 0), -28); her('Granny_Wave', 1, (.6, -8, 0), 10); shoot((0, -34, 11), (2.6, 0, 1.6), 38, (1800, 800))
if SHOT == 'lods':
    plain('e3e6ea')
    for l in range(3): baggage(0, 'Belt', 1, (-15 + 13 * l, 0, 0), 14, lod=l); baggage(1, 'Mid_Roll', 1, (22 + 8 * l, 0, 0), 14, lod=l); baggage(2, 'Small_Run', 14, (21.5 + 5.4 * l, -9, 0), 14, lod=l)
    shoot((9, -74, 9), (9, 0, 6), 39, (2000, 640))
if SHOT == 'towers':
    plain('f3e6c4')
    for i, (c, f) in enumerate((('Souvenir', 40), ('Wash', 30), ('Refuse', 45), ('Wrestled', 60))): baggage(0, c, f, (-25.5 + 17 * i, 0, 0), (16, 8, 0, -8)[i])
    shoot((0, -84, 13), (0, 0, 6.4), 41, (2000, 700))
