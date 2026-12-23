"""Where everything sits on the Beachcomber's 2048 picture: name -> (x, y, width, height) in pixels from the top left. The same layout for all three maps."""
# the body, laid out like one surfer of ../../surfers/crowd/source/atlas.py, so the crowd's own UVs fit
R = {'face': (0, 0, 1024, 512), 'torso': (0, 512, 512, 256), 'bottom': (512, 512, 512, 256), 'arm': (0, 768, 256, 256), 'skin': (256, 768, 256, 256), 'leg': (512, 768, 256, 256), 'eye': (768, 768, 256, 256)}
R.update({'hat': (1024, 0, 1024, 384), 'coat': (1024, 384, 1024, 384), 'mine': (1024, 768, 384, 256), 'disc': (1408, 768, 256, 256), 'cup': (1664, 768, 128, 128), 'label': (1792, 768, 128, 128), 'map': (1920, 768, 128, 128), 'patch1': (1664, 896, 128, 128), 'patch2': (1792, 896, 128, 128), 'patch3': (1920, 896, 128, 128)})
R['cloth'] = (0, 1280, 2048, 768)      # the sack, once around
# plain colours
SWATCH = ('nose', 'nostril', 'lash', 'white', 'brow', 'hair', 'hairdk', 'zinc', 'sock', 'sockband', 'sole', 'sandal', 'belt', 'trim', 'pocket', 'flap',
          'phone', 'cushion', 'band', 'hose', 'hosedk', 'shaft', 'joint', 'rim', 'lamp', 'lampon', 'steel', 'spoon', 'brass', 'cord', 'strap', 'rope',
          'inside', 'glow', 'violet', 'magenta', 'lilac', 'hatband', 'lure', 'lure2', 'bottle', 'cap', 'seam', 'blade', 'handle', 'leaf', 'leaf2', 'ink',
          'neck', 'hand', 'lining', 'horn', 'cap2', 'phone2')
for i, k in enumerate(SWATCH): R[k] = (128 * (i % 16), 1024 + 64 * (i // 16), 128, 64)
