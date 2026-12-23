"""Atlas layout of the goat. Written in 4096 units with the origin top left, saved at 2048. R maps a name to (x, y, w, h)."""

# Swatches. name: (bottom colour, top colour, roughness, metallic). The recipes of the road items, plus hooves and horn.
SW = {
    'white': ('dfe6e6', 'ffffff', .45, 0), 'cream': ('e6cfa2', 'fff4d8', .45, 0), 'ink': ('070d18', '131e30', .45, 0), 'navy': ('0b1b30', '1c3a58', .38, 0),
    'hoof': ('1a1d2c', '4a4a62', .34, 0), 'hoofdk': ('0c0e18', '20222f', .5, 0), 'tan': ('d9805a', 'f7b48c', .42, 0), 'tandk': ('b85a40', 'd98463', .48, 0),
    'skin': ('d98a70', 'f7bda4', .46, 0), 'nose': ('c9525a', 'f58e8a', .26, 0), 'pink': ('e58a8c', 'ffc4bc', .45, 0), 'gum': ('b8304e', 'ec6a7c', .24, 0), 'tooth': ('efe2c0', 'fffdf0', .18, 0),
    'mouth': ('2a0716', '6d1230', .50, 0), 'lid': ('b9a7a8', 'e9dcd6', .48, 0), 'lash': ('3a2430', '5c3a44', .50, 0), 'red': ('b5161d', 'f8413a', .36, 0),
    'yellow': ('f59a06', 'ffd63c', .34, 0), 'glowgold': ('ff9a0c', 'ffd84a', .30, 0), 'orange': ('e2560f', 'ffa02a', .36, 0), 'glowwhite': ('fff0c0', 'fffbe8', .30, 0),
}
R = {name: ((i % 16) * 128, (i // 16) * 192, 128, 192) for i, name in enumerate(SW)}
R.update({
    'eye': (2048, 0, 512, 512), 'brow': (2560, 0, 512, 512), 'leg': (3072, 0, 512, 512),
    'fleece': (0, 576, 1024, 1024), 'face': (1024, 576, 1024, 1024), 'horn': (2048, 576, 512, 1024),
    'towel': (0, 1664, 3072, 768), 'inside': (0, 2496, 3072, 768),
})
