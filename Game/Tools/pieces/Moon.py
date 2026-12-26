"""The moon's own models. docs/map-pieces.md explains the form."""
PIECES = {
    # The lamps of the gravity lever: all three switched off in one piece, and each one lit. They stand in the space of the lever's arm, so all four have the same place. The dial and the arm for the back of the post. And the popcorn that rains down.
    'map-moon/pieces/moon-pieces': dict(Lever_lamps={}, Lever_lit_low=dict(shadow=0), Lever_lit_high=dict(shadow=0), Lever_lit_why=dict(shadow=0), Lever_back_dial=dict(shadow=0), Lever_back_arm=dict(shadow=0), Moon_popcorn=dict(shadow=0)),
    # Only to look at. The cow is always far away, so her lighter mesh is enough
    'map-moon/animals/moon-animals': dict(MoonCow=dict(root='MoonCow_Rig', lod=1, first='Run'), MoonMouse=dict(root='MoonMouse_Rig', first='Nibble')),
}
HATS = {
    'map-moon/hats/moon-hats': {'Hat_' + n: dict(root=f'Hat_{n}_Rig') for n in ('MoonBoot', 'TinfoilHat', 'FishBowl')},
}
LOOPS = r'Run|Nibble'
