# Atlas layout of Strike!, 2048 x 2048, origin top left. name: (x, y, w, h)
# swatches: name: (bottom colour, top colour, roughness, metallic). Most are the sunscreen slick's own
SW = {'cream': ('e6cfa2', 'fff4d8', .40, 0), 'white': ('dfe6e6', 'ffffff', .22, 0), 'navy': ('0b1b30', '1c3a58', .34, 0), 'ink': ('070d18', '131e30', .40, 0), 'red': ('b5161d', 'f8413a', .26, 0), 'orange': ('e2560f', 'ffa02a', .30, 0),
      'yellow': ('f59a06', 'ffd63c', .22, 0), 'teal': ('04706c', '17b8a6', .30, 0), 'gutter': ('06303e', '0c6a78', .12, 0), 'gold': ('e08a08', 'ffd640', .22, .32), 'chrome': ('6d7f8d', 'e6f1f4', .2, .9), 'mouth': ('2a0716', '6d1230', .45, 0),
      'tongue': ('d53a55', 'ff8a92', .3, 0), 'lotion': ('eee6d2', 'ffffff', .12, 0), 'walnut': ('4a2010', '8a4622', .3, 0), 'hole': ('03040c', '0a0c1c', .5, 0), 'rim': ('1a0c4a', '5a3ad0', .14, 0), 'letter': ('ff7a00', 'fff25a', .20, 0),
      'letterside': ('a80f1c', 'e8302c', .3, 0), 'membrane': ('8a1230', 'ee4a62', .4, 0), 'bat': ('141a34', '34406e', .34, 0), 'violet': ('3a1f9a', '8a6cff', .2, 0), 'lid': ('30168a', '6a48e0', .14, 0), 'wood': ('5a2810', 'a85c2c', .4, 0)}
R = {k: ((i % 32) * 64, (i // 32) * 96, 64, 96) for i, k in enumerate(SW)}
R.update({'lane': (0, 192, 2048, 512), 'arrows': (0, 704, 2048, 512), 'ball': (0, 1216, 1024, 512), 'eyebig': (1024, 1216, 320, 320), 'eyevamp': (1344, 1216, 320, 320), 'curb': (0, 1728, 512, 256)})
