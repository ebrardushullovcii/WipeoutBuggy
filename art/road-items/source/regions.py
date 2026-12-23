"""Atlas layout of the road items, 4096 x 4096, origin top left. R maps a name to (x, y, w, h).

The first rows hold flat paint swatches, the rest is hand-drawn art.
"""

# Swatches. name: (bottom colour, top colour, roughness, metallic). Same recipes as the weapons, plus skin and knitwear in Nana's colours.
SW = {
    'cream': ('e6cfa2', 'fff4d8', .45, 0), 'white': ('dfe6e6', 'ffffff', .35, 0), 'navy': ('0b1b30', '1c3a58', .38, 0), 'ink': ('070d18', '131e30', .45, 0),
    'orange': ('e2560f', 'ffa02a', .36, 0), 'yellow': ('f59a06', 'ffd63c', .34, 0), 'red': ('b5161d', 'f8413a', .36, 0), 'coral': ('e23a2c', 'ff7a58', .38, 0),
    'teal': ('04706c', '17b8a6', .38, 0), 'tealdk': ('03474a', '0a8078', .45, 0), 'mint': ('3fc4ae', 'a6f2dc', .40, 0), 'blue': ('0f56b8', '2f9af0', .32, 0),
    'gold': ('e08a08', 'ffd640', .24, .32), 'chrome': ('6d7f8d', 'e6f1f4', .20, .90), 'brass': ('b8720c', 'ffcf4a', .22, .55), 'grey': ('6f8494', 'b9cad4', .50, 0),
    'pearl': ('e4d3c4', 'fffaf0', .16, 0), 'gum': ('d8405e', 'ff8a98', .22, 0), 'tooth': ('efe2c0', 'fffdf0', .18, 0), 'mouth': ('2a0716', '6d1230', .50, 0),
    'rubber': ('10141c', '2b3440', .70, 0), 'rope': ('a88149', 'ecd6a0', .80, 0), 'wood': ('9a4e22', 'e09a50', .50, 0), 'woodlt': ('c98a48', 'f6cf8c', .50, 0),
    'brown': ('43230f', '7a4a22', .60, 0), 'pink': ('ee5f9a', 'ffa9cc', .38, 0), 'hotpink': ('d81f78', 'ff6fb0', .32, 0), 'silver': ('8d93b4', 'e6e8f6', .50, 0),
    'silverdk': ('5d6088', 'a3a7c8', .55, 0), 'tan': ('d9805a', 'f7b48c', .42, 0), 'tandk': ('b85a40', 'd98463', .48, 0), 'nose': ('d9604a', 'f79a7c', .36, 0),
    'lip': ('a04a3a', 'c4684e', .42, 0), 'glowgold': ('ff9a0c', 'ffd84a', .30, 0), 'glowwhite': ('fff0c0', 'fffbe8', .30, 0), 'glowteal': ('12d8c4', 'a8fff2', .30, 0),
    'glowpink': ('ff4fa0', 'ffb0d6', .30, 0), 'steam': ('d6f3fb', 'ffffff', .60, 0), 'reddk': ('7d0f1c', 'b5202a', .45, 0), 'golddk': ('a35a04', 'd98e12', .40, .20),
}
R = {name: ((i % 16) * 128, (i // 16) * 192, 128, 192) for i, name in enumerate(SW)}
R.update({
    'eye': (2048, 0, 512, 512), 'shout': (2560, 0, 768, 512), 'five': (3328, 0, 384, 384),
    'skin': (0, 576, 1024, 768), 'hair': (1024, 576, 512, 512), 'canvas': (1536, 576, 512, 1024), 'paper': (2048, 576, 768, 1024),
    'sign': (2816, 576, 1024, 448), 'quiet': (2816, 1024, 1152, 576), 'sock': (3840, 576, 256, 448),
    'tag': (0, 1344, 512, 256), 'check': (512, 1344, 512, 128), 'hanky': (1024, 1088, 512, 512),
    'leather': (0, 1600, 1024, 1024), 'dots': (1024, 1600, 1024, 1024), 'purse': (2048, 1600, 1024, 1024),
    'shorts': (3072, 1600, 512, 512), 'vest': (3584, 1600, 512, 512), 'lining': (3072, 2112, 512, 512), 'tinlid': (3584, 2112, 512, 512),
    'night': (2048, 2624, 1024, 1024), 'tin': (0, 2624, 1536, 256), 'bingo': (1536, 2624, 384, 512),
})
