"""Where everything is in Nap_Paint.png, counted on 2048 x 2048 with the origin top left: name -> (x, y, w, h). The picture itself is 1024 x 1024."""
SW = {'pink': ('d92f7c', 'ff6fae'), 'cream': ('ecd9b4', 'fff6e0'), 'navy': ('0f1e44', '22396e'), 'white': ('ffffff', 'ffffff'), 'lining': ('7d1f55', 'a8326f')}
R = {k: (i * 256, 1040, 256, 160) for i, k in enumerate(SW)}
R.update({'mask': (0, 0, 2048, 1024), 'bubble': (0, 1216, 2048, 832)})
