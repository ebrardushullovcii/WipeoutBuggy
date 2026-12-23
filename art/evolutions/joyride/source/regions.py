"""Atlas layout of Joyride, 2048 x 2048, origin top left. R maps a name to (x, y, w, h)."""

# Swatches. name: (bottom colour, top colour, roughness, metallic). Same recipes as the UFO's own map.
SW = {
    'cream': ('e6cfa2', 'fff4d8', .45, 0), 'white': ('dfe6e6', 'ffffff', .35, 0), 'navy': ('0b1b30', '1c3a58', .38, 0), 'ink': ('070d18', '131e30', .45, 0),
    'orange': ('e2560f', 'ffa02a', .36, 0), 'yellow': ('f59a06', 'ffd63c', .34, 0), 'red': ('b5161d', 'f8413a', .36, 0), 'coral': ('e23a2c', 'ff7a58', .30, 0),
    'teal': ('04706c', '17b8a6', .38, 0), 'mint': ('3fc4ae', 'a6f2dc', .40, 0), 'aqua': ('1597cf', '5fe0f4', .28, 0), 'pink': ('ff4f8a', 'ff9dbb', .40, 0),
    'gold': ('e08a08', 'ffd640', .24, .32), 'chrome': ('8494a2', 'eef6f8', .16, .85), 'steel': ('445260', '8c9caa', .36, .8), 'grey': ('6f8494', 'b9cad4', .5, 0),
    'alien': ('37a838', 'a8f05c', .32, 0), 'aliendk': ('14603a', '2f9a3c', .40, 0), 'tongue': ('d53a55', 'ff8a92', .28, 0), 'mouth': ('2a0716', '6d1230', .5, 0),
    'tooth': ('f3e6c4', 'fffdf0', .22, 0), 'rope': ('c9a05a', 'fff0c0', .75, 0), 'ropedk': ('9a7038', 'd8b070', .8, 0), 'leather': ('5a2a12', 'a85a28', .5, 0),
    'cork': ('ff6a14', 'ffa63c', .6, 0), 'glowgold': ('ff9a0c', 'ffd84a', .3, 0), 'glowpink': ('ff4fa0', 'ffb0d6', .3, 0), 'glowmint': ('18d8b4', 'a8fff0', .3, 0),
    'glowred': ('f0140c', 'ff6a3c', .25, 0), 'glowwhite': ('fff0c0', 'fffbe8', .3, 0), 'glass': ('9fe6ff', 'e6fbff', .06, 0), 'fish': ('0f7fb4', '6fe4ee', .25, 0),
}
R = {name: ((i % 16) * 128, (i // 16) * 128, 128, 128) for i, name in enumerate(SW)}
R.update({
    'hull': (0, 256, 2048, 384), 'under': (0, 640, 2048, 192), 'rim': (0, 832, 2048, 96), 'roof': (0, 928, 1024, 96), 'scarf': (1024, 928, 1024, 96),
    'grin': (0, 1024, 512, 384), 'goggle': (512, 1024, 384, 384), 'plate': (896, 1024, 640, 200), 'five': (1536, 1024, 256, 256), 'seat': (1792, 1024, 256, 256),
    'face': (0, 1408, 1024, 640), 'fisheye': (1024, 1408, 256, 256), 'shirt': (1280, 1408, 384, 384),
})
