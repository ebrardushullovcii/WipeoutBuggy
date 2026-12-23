"""Atlas layout of Walkabout, 2048 x 2048, origin top left. R maps a name to (x, y, w, h)."""

# Swatches. name: (bottom colour, top colour, roughness, metallic). Same recipes as the drain's own map.
SW = {
    'cream': ('e6cfa2', 'fff4d8', .45, 0), 'white': ('dfe6e6', 'ffffff', .35, 0), 'navy': ('0b1b30', '1c3a58', .38, 0), 'ink': ('070d18', '131e30', .45, 0),
    'orange': ('e2560f', 'ffa02a', .36, 0), 'yellow': ('f59a06', 'ffd63c', .34, 0), 'red': ('b5161d', 'f8413a', .36, 0), 'coral': ('e23a2c', 'ff7a58', .38, 0),
    'teal': ('04706c', '17b8a6', .38, 0), 'mint': ('3fc4ae', 'a6f2dc', .40, 0), 'aqua': ('1597cf', '5fe0f4', .28, 0), 'blue': ('0f56b8', '2f9af0', .32, 0),
    'gold': ('e08a08', 'ffd640', .24, .32), 'chrome': ('8494a2', 'eef6f8', .16, .85), 'steel': ('445260', '8c9caa', .36, .8), 'grey': ('6f8494', 'b9cad4', .5, 0),
    'violet': ('3a1f96', '7a4fe8', .30, 0), 'violetdk': ('241068', '4a2ab4', .32, 0), 'violetlt': ('8a63f0', 'c0a4ff', .30, 0), 'rubber': ('1a212c', '3c4857', .55, 0),
    'tooth': ('f0e0b8', 'fffdf0', .20, 0), 'foam': ('d6f3fb', 'ffffff', .45, 0), 'swirl': ('0f7fb4', '6fe4ee', .20, 0), 'gum': ('a81f4a', 'e8506e', .28, 0),
}
R = {name: ((i % 16) * 128, (i // 16) * 128, 128, 128) for i, name in enumerate(SW)}
R.update({
    'pool': (0, 256, 1024, 1024), 'skin': (1024, 256, 1024, 512), 'lips': (1024, 768, 1024, 192), 'throat': (1024, 960, 1024, 320),
    'void': (0, 1280, 384, 384), 'eye': (384, 1280, 512, 512), 'tongue': (896, 1280, 320, 640), 'stalk': (1216, 1280, 256, 512), 'lid': (1472, 1280, 384, 384),
})
