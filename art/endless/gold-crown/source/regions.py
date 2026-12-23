"""Atlas layout of the crown, in units of 4096 x 4096, origin top left. R maps a name to (x, y, w, h). The finished maps are 2048."""

# Swatches. name: (bottom colour, top colour, roughness, metallic)
SW = {
    'gold': ('d27a04', 'ffc21e', .22, .55), 'golddk': ('8a4703', 'd98c12', .30, .55), 'goldlt': ('f0a010', 'ffd94a', .18, .50),
    'foam': ('cfeef8', 'ffffff', .45, 0), 'pearl': ('dfe9f2', 'ffffff', .12, 0), 'velvetdk': ('3d0410', '7d0c1c', .75, 0),
    'coral': ('d3242b', 'ff6a4d', .14, 0), 'teal': ('04706c', '1fd0bc', .14, 0), 'cream': ('e6cfa2', 'fff4d8', .45, 0), 'navy': ('0b1b30', '1c3a58', .30, 0),
}
R = {name: (i * 128, 0, 128, 192) for i, name in enumerate(SW)}
R['words'] = (0, 208, 4096, 440)                # once around the band, starting at the front
R['boardA'] = (0, 672, 860, 1760)               # surfboard, nose up. A is coral, B is teal
R['boardB'] = (880, 672, 860, 1760)
R['velvet'] = (1760, 672, 2336, 1000)           # the cushion, once around and from the band to the middle
R['shorts'] = (1760, 1700, 1100, 640)
R['gemA'] = (2900, 1700, 360, 360)
R['gemB'] = (3280, 1700, 360, 360)
WORDS = ('KING', 'OF', 'THE', 'WHOLE', 'BEACH')
