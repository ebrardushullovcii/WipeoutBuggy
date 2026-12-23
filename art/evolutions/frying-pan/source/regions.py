"""Atlas layout of the frying pan, 2048 x 2048, origin top left. name: (x, y, width, height)"""
SW = {  # name: (bottom colour, top colour, roughness, metallic)
    'iron': ('10141b', '2c343f', .42, .35), 'irondk': ('07090d', '171c24', .50, .30), 'ironlt': ('38434f', '66747f', .34, .55), 'seasoned': ('1a1512', '3a2c22', .30, .30),
    'hot': ('ff3c00', '2a0a06', .60, .0), 'hotline': ('ff8a10', 'ff3c00', .60, 0), 'butter': ('ee9200', 'ffc414', .24, 0), 'butterlt': ('ffb400', 'ffda3c', .20, 0),
    'butterdk': ('c4680c', 'eb9c1c', .26, 0), 'foam': ('ffe9a8', 'fffbe2', .40, 0), 'brown': ('6b3208', 'b4640f', .34, 0), 'cream': ('e6cfa2', 'fff4d8', .45, 0),
    'ink': ('070d18', '131e30', .16, 0), 'coral': ('e23a2c', 'ff7a58', .34, 0), 'teal': ('04706c', '17b8a6', .38, 0), 'maroon': ('3a0a1c', '7a1734', .45, 0),
    'mouth': ('2a0716', '6d1230', .5, 0), 'tongue': ('d53a55', 'ff8a92', .35, 0), 'tooth': ('f3e6c4', 'fffdf0', .25, 0), 'blush': ('ff8a3c', 'ff9e58', .36, 0),
    'glint': ('dff6ff', 'ffffff', .10, 0), 'gold': ('d08410', 'ffd95a', .26, .75), 'white': ('dfe6e6', 'ffffff', .35, 0), 'navy': ('0b1b30', '1c3a58', .38, 0),
    'silver': ('8d9aa6', 'eef4f6', .24, .85), 'red': ('b5161d', 'f8413a', .36, 0),
}
R = {k: ((i % 16) * 128, (i // 16) * 192, 128, 192) for i, k in enumerate(SW)}
R.update({'pool': (0, 384, 1024, 1024), 'towel': (1024, 384, 1024, 512), 'foil': (1024, 896, 512, 512), 'body': (1536, 896, 512, 512)})
