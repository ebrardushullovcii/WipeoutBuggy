"""Atlas layout of Alien abduction, 4096 x 4096, origin top left.

R maps a name to (x, y, w, h). The first rows hold flat paint swatches, the rest is hand-drawn art.
"""

# Swatches. name: (bottom colour, top colour, roughness, metallic). Same recipes as the other weapons, plus Mum's own colours.
SW = {
    'cream': ('e6cfa2', 'fff4d8', .45, 0), 'white': ('dfe6e6', 'ffffff', .35, 0), 'navy': ('0b1b30', '1c3a58', .38, 0), 'ink': ('070d18', '131e30', .45, 0),
    'orange': ('e2560f', 'ffa02a', .36, 0), 'yellow': ('f59a06', 'ffd63c', .34, 0), 'red': ('b5161d', 'f8413a', .36, 0), 'coral': ('e23a2c', 'ff7a58', .38, 0),
    'teal': ('04706c', '17b8a6', .38, 0), 'mint': ('3fc4ae', 'a6f2dc', .40, 0), 'aqua': ('1597cf', '5fe0f4', .28, 0), 'blue': ('0f56b8', '2f9af0', .32, 0),
    'gold': ('e08a08', 'ffd640', .24, .32), 'chrome': ('6d7f8d', 'e6f1f4', .20, .90), 'steel': ('445260', '8c9caa', .36, .80), 'grey': ('6f8494', 'b9cad4', .50, 0),
    'mouth': ('2a0716', '6d1230', .50, 0), 'tongue': ('d53a55', 'ff8a92', .30, 0), 'tooth': ('f3e6c4', 'fffdf0', .22, 0), 'rubber': ('10141c', '2b3440', .70, 0),
    'rope': ('a88149', 'ecd6a0', .80, 0), 'foam': ('d6f3fb', 'ffffff', .45, 0), 'soap': ('8fdcf5', 'e9fbff', .20, 0), 'pink': ('ee5f9a', 'ffa9cc', .38, 0),
    'hotpink': ('d81f78', 'ff6fb0', .32, 0), 'alien': ('2f9a34', 'a4ee5a', .32, 0), 'aliendk': ('14603a', '2f9a3c', .40, 0), 'hairdk': ('3a1470', '6a35b4', .50, 0),
    'glove': ('f0a408', 'ffe04a', .22, 0), 'glovedk': ('c97804', 'f0a81c', .30, 0), 'shadow': ('1b7fc0', '6fd4f4', .30, 0), 'lace': ('f2dfe6', 'fffafc', .60, 0),
    'glowgold': ('ff9a0c', 'ffd84a', .30, 0), 'glowwhite': ('fff0c0', 'fffbe8', .30, 0), 'glowpink': ('ff4fa0', 'ffb0d6', .30, 0), 'glowteal': ('12d8c4', 'a8fff2', .30, 0),
    'beam': ('fff3a0', 'c8ffe8', .20, 0), 'glass': ('9fe6ff', 'e6fbff', .06, 0), 'brown': ('43230f', '7a4a22', .60, 0), 'wood': ('8a4420', 'd58a45', .55, 0),
}
R = {name: ((i % 16) * 128, (i // 16) * 192, 128, 192) for i, name in enumerate(SW)}
R.update({
    'skin': (0, 576, 1024, 768), 'hair': (1024, 576, 512, 512), 'gown': (1536, 576, 512, 512), 'curler': (1024, 1088, 256, 256), 'gauge': (1280, 1088, 256, 256),
    'dial': (1536, 1088, 256, 256), 'window': (1792, 1088, 256, 256), 'eye': (2048, 0, 512, 512), 'five': (2560, 0, 512, 512), 'nag': (3072, 0, 768, 512),
    'sign': (2048, 512, 1536, 320), 'callmum': (2048, 832, 768, 192), 'board1': (3584, 512, 256, 576), 'board2': (3840, 512, 256, 576),
    'bag': (2048, 1088, 1024, 1024), 'patch': (3072, 1088, 512, 512),
    'hull': (0, 2112, 4096, 768), 'rim': (0, 2880, 4096, 256), 'under': (0, 3136, 4096, 640), 'nozzle': (0, 3776, 2048, 256),
})
