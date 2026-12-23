"""Layout of the shared paint of Juggling Act, Gift Wrap and Synchronised Sharks: 2048 x 2048, origin top left. name: (x, y, w, h)"""
SIZE = 2048

# plain paint, dark foot and light head: name: (bottom colour, top colour, roughness)
SW = {
    'a_pink': ('ee2f7f', 'ff86b4', .34), 'a_pinkdk': ('a8145a', 'e23a80', .4), 'a_pinklt': ('ff9cc4', 'ffe2ee', .4), 'a_red': ('b80f22', 'ff3b40', .26),
    'a_reddk': ('6d0818', 'b81a2c', .4), 'a_cream': ('ecd9b0', 'fffaea', .45), 'a_sun': ('ff9d00', 'ffe03a', .34), 'a_aqua': ('18a4d8', '8af0fa', .22),
    'a_foam': ('d2f2fa', 'ffffff', .5), 'a_leaf': ('2c8f3c', '8fdc4a', .45), 'a_tile': ('0d6fae', '35b4e6', .2), 'a_shadow': ('cc6a10', 'ffa62a', .4),
    'a_lid': ('17b6b0', '8ff0dc', .3), 'a_print': ('b9b2a0', 'f2ead6', .7), 'a_paper': ('0a8f8c', '25c9b8', .42), 'a_paperin': ('d9c69a', 'f7ecd0', .6),
}
R = {k: (128 * i, 1728, 128, 192) for i, k in enumerate(SW)}
R.update({
    'a_pool': (0, 0, 1024, 1024), 'a_wrap': (1024, 0, 1024, 512), 'a_band': (1024, 512, 1024, 192), 'a_tri': (1024, 704, 512, 320), 'a_tag': (1536, 704, 512, 320),
    'a_coping': (0, 1024, 1024, 128), 'a_side': (0, 1152, 1024, 128), 'a_sign': (1024, 1024, 640, 192), 'a_rules': (1664, 1024, 384, 480),
    'a_cuff': (0, 1280, 512, 192), 'a_ruff': (512, 1280, 512, 192), 'a_cap': (1024, 1216, 640, 288),
    'a_ribbon': (0, 1472, 512, 256), 'a_ribbonin': (512, 1472, 512, 256),
})
