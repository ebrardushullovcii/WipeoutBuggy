"""The loose pieces of the bosses on the new maps, baked by bake_bosses.py. Part of build_content.py, run by build_round.py with its helpers, after build_items.py."""


def make_bosses(): say('bosses', *loose_pieces('bosses', 'boss_props', 'M_Boss'))


ROUND_STAGES += (('bosses', make_bosses),)
