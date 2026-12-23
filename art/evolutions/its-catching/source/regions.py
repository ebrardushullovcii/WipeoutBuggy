# Atlas layout of It's Catching, 2048 x 2048, origin top left. name: (x, y, w, h)
# swatches: name: (bottom colour, top colour, roughness, metallic). The mint and teal are the germs' own from the frost exhaust
SW = {'mint': ('3fc4ae', 'a6f2dc', .30, 0), 'teal': ('04706c', '17b8a6', .34, 0), 'tealdk': ('053f48', '0a7a78', .36, 0), 'mouth': ('2a0716', '6d1230', .45, 0), 'tongue': ('d53a55', 'ff8a92', .3, 0), 'tooth': ('f3e6c4', 'fffdf0', .22, 0),
      'nose': ('c21a34', 'ff6a62', .22, 0), 'fever': ('f0607a', 'ffa0a8', .5, 0), 'ice': ('8fd4f2', 'f4fcff', .10, 0), 'cream': ('e6cfa2', 'fffaf0', .8, 0), 'red': ('b5161d', 'f8413a', .75, 0), 'boot': ('7a3a1a', 'c8743a', .5, 0),
      'sole': ('10141c', '2b3440', .7, 0), 'fluff': ('dfe6ee', 'ffffff', .9, 0), 'yellow': ('f0a010', 'ffd84a', .8, 0), 'violet': ('5a2ac0', '9a6cff', .8, 0), 'pink': ('f0549a', 'ffa0cc', .8, 0), 'navy': ('0b1b30', '1c3a58', .8, 0), 'lid': ('2aa894', '6fe0c8', .32, 0)}
R = {k: ((i % 32) * 64, (i // 32) * 96, 64, 96) for i, k in enumerate(SW)}
R.update({'skin': (0, 192, 1024, 512), 'eyegerm': (1024, 192, 320, 320), 'knit1': (0, 704, 512, 256), 'knit2': (512, 704, 512, 256), 'knit3': (1024, 704, 512, 256), 'rib1': (0, 960, 512, 128), 'rib2': (512, 960, 512, 128), 'rib3': (1024, 960, 512, 128)})
