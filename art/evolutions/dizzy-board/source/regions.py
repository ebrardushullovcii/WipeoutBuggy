"""Atlas layout of Dizzy Board, origin top left. Counted on a sheet of 4096 x 4096 like the other weapons and saved at 2048 x 2048.

R maps a name to (x, y, w, h). The first rows hold flat paint swatches, the rest is hand-drawn art.
"""
MAPS = 'DizzyBoard'

# Swatches. name: (bottom colour, top colour, roughness, metallic). The colours of the boomerang and its glove
SW = {
    'cream': ('e6cfa2', 'fff4d8', .45, 0), 'white': ('dfe6e6', 'ffffff', .35, 0), 'navy': ('0b1b30', '1c3a58', .38, 0), 'ink': ('070d18', '131e30', .45, 0),
    'orange': ('f07a10', 'ffb02c', .30, 0), 'coral': ('d92f22', 'f8553c', .32, 0), 'teal': ('04706c', '17b8a6', .34, 0), 'brass': ('9a5a12', 'f0b03c', .27, .85),
    'tongue': ('d53a55', 'ff8a92', .28, 0), 'mouth': ('2a0716', '6d1230', .50, 0), 'tooth': ('f3e6c4', 'fffdf0', .24, 0), 'gold': ('ff9a0c', 'ffd84a', .30, 0),
    'wind': ('bfeef4', 'f4ffff', .55, 0), 'winddk': ('5cc8de', 'a8ecf4', .55, 0), 'sand': ('c99a5c', 'ecd0a0', .80, 0), 'green': ('4c9a3a', '9fd65a', .40, 0),
}
R = {name: (i * 256, 0, 256, 384) for i, name in enumerate(SW)}
R.update({
    'arm': (0, 384, 3072, 960),            # one arm: u from the hub to the tip, v across
    'face': (0, 1344, 2048, 2048),         # the round hub from the front
    'eye': (2048, 1344, 768, 768), 'spiral': (2816, 1344, 768, 768),
})
