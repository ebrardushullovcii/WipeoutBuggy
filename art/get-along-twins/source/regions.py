# One 2048 picture per map for both twins, always with the same layout.
SW = {  # name: (bottom colour, top colour, roughness, metallic, desert, dam)     None = like on the coast
 'cloth':  ('f0ae08','ffd428',.82,0,('5cc49a','9cf0cc'),('e88aa8','ffbccf')),   # the giant shirt
 'inside': ('8a5204','b87808',.95,0,('1c5a48','2c7c64'),('7c3450','a04c6c')),   # what you see from below
 'hairdk': ('3a1608','5e2810',.55,0,None,None), 'hairlt':('5a260e','8e4a20',.45,0,None,None),
 'skin':   ('f2ae86','ffc8a4',.50,0,None,None), 'ink':('070d18','131e30',.45,0,None,None),
 'mask':   ('0a7f94','20c4d0',.30,0,('d8e4e6','ffffff'),('1c4e9c','3c84e0')),
 'glass':  ('6fd0f0','d8f8ff',.06,0,None,None),
 'tube':   ('e8eef0','ffffff',.30,0,('0a7f94','20c4d0'),('ffd22a','ffe878')),
 'tip':    ('ff2a5c','ff6a86',.35,0,('1446b0','3c7cf0'),('ffd22a','ffe878')),
 'tipdk':  ('0b1b30','1c3a58',.40,0,None,None),
 'scoop':  ('f05a94','ffa0c4',.40,0,('f0dca8','fff8e0'),('f0c040','ffe48c')),    # strawberry, vanilla, spaghetti
 'scoopdk':('d83c7c','f67cac',.40,0,('dcbc7c','f6e4b4'),('d89a20','f4c850')),
 'cone':   ('c87830','f0ac5c',.75,0,None,('e4ecf0','ffffff')),
 'sauce':  ('c41a1a','f04030',.30,0,None,None), 'meat':('4a2010','8a4a26',.75,0,None,None),
 'boot':   ('0b1b30','2a5078',.28,0,None,None), 'bootsole':('d8c8a0','fff0cc',.70,0,None,None),
 'beak':   ('f07a08','ffa838',.35,0,None,None), 'white':('dfe6e6','ffffff',.35,0,None,None),
 'sprinkA':('1f7fd0','56b8ff',.35,0,None,None), 'sprinkB':('f4e03a','fff48a',.35,0,None,None), 'sprinkC':('ffffff','ffffff',.35,0,None,None),
}
R = {k: ((i % 16) * 128, 512 + (i // 16) * 128, 128, 128) for i, k in enumerate(SW)}
R.update({
 'look1':  (0, 0, 1024, 512),            # body, face, board: laid out like one look of the crowd, at half size
 'waffle': (1024, 0, 256, 256), 'rib': (1280, 0, 256, 256), 'sleeve': (1536, 0, 512, 256),
 'print':  (0, 1024, 2048, 1024),        # front and back of the shirt, 2 m wide and 1 m high
})
PRINT = (-1.0, .36, 1.0, 1.36)           # x0, z0, x1, z1 of that picture on the shirt, in metres
