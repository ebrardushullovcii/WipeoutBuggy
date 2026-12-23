# Atlas layout, 2048 x 2048, origin top left. name: (x, y, w, h). Swatches: name: (bottom, top, roughness, metallic)
SW = {'boot': ('ffb400', 'ffe81c', .17, 0), 'bump': ('ff9d00', 'ffc40a', .20, 0), 'cream': ('e6cfa2', 'fff4d8', .40, 0), 'navy': ('0b1b30', '1c3a58', .38, 0), 'ink': ('04070d', '0c1626', .7, 0),
      'coral': ('e23a2c', 'ff7a58', .24, 0), 'teal': ('04706c', '17b8a6', .26, 0), 'tealdk': ('03433f', '0a7f78', .5, 0), 'claw': ('e9d3a0', 'fffaf0', .22, 0), 'inside': ('060b14', '2a3550', .55, 0),
      'steel': ('445260', '8c9caa', .36, .8), 'lid': ('0c1c1c', '1f4a44', .5, 0)}
R = {k: ((i % 16) * 128, (i // 16) * 192, 128, 192) for i, k in enumerate(SW)}
R.update({'left': (0, 192, 2048, 256), 'also': (0, 448, 2048, 256), 'eye': (0, 704, 512, 512), 'print': (512, 704, 512, 512)})
