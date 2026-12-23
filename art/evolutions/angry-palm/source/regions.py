# Atlas layout, 2048 x 2048, origin top left. name: (x, y, w, h). Swatches: name: (bottom, top, roughness, metallic)
SW = {'bark': ('8a4618', 'e09a4a', .62, 0), 'barkdk': ('4a220c', '8a4a1e', .7, 0), 'barklt': ('c47a35', 'f6c070', .55, 0), 'leaf': ('167a34', '6fd03a', .42, 0), 'leafdk': ('0b5a30', '2fa040', .45, 0), 'leaflt': ('4fae2e', 'c4ee4a', .4, 0),
      'hot': ('d8a81c', 'ff2a08', .42, 0), 'hotlt': ('8fd02c', 'ff7410', .42, 0), 'stem': ('7a9a2a', 'd8e060', .5, 0), 'coco': ('4a2411', '8f5429', .75, 0), 'cocolt': ('9a5f30', 'd99a57', .75, 0), 'flesh': ('efe3cf', 'fffdf6', .4, 0),
      'mouth': ('2a0716', '5a1028', .5, 0), 'mouthdk': ('12030a', '2a0716', .7, 0), 'tongue': ('d53a55', 'ff8a92', .3, 0), 'tooth': ('f0dfb4', 'fffdf0', .25, 0),
      'brow': ('0a3a24', '1c7038', .5, 0), 'lid': ('a85e26', 'd68c40', .6, 0), 'rope': ('a88149', 'ecd6a0', .8, 0), 'wood': ('8a4420', 'd58a45', .55, 0), 'cream': ('e6cfa2', 'fff4d8', .45, 0), 'navy': ('0b1b30', '1c3a58', .38, 0),
      'foam': ('dfeaf0', 'ffffff', .5, 0), 'rock': ('8a5a34', 'd8a468', .85, 0), 'rockdk': ('5a3418', '96643a', .88, 0), 'gold': ('e08a08', 'ffd640', .24, .32), 'coral': ('e23a2c', 'ff7a58', .38, 0), 'cut': ('d9a860', 'ffe0a4', .6, 0)}
R = {k: ((i % 16) * 128, (i // 16) * 192, 128, 192) for i, k in enumerate(SW)}
R.update({'face': (0, 384, 1024, 1024), 'ring': (1024, 384, 1024, 256), 'shade': (1024, 640, 1024, 384), 'eye': (1024, 1024, 512, 512), 'end': (1536, 1024, 384, 384)})
