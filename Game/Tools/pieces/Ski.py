"""The ski valley's own models. docs/map-pieces.md says how such a list works."""
PIECES = {
    'map-ski/events/events': dict(Avalanche_Front_A={}, Avalanche_Front_B={}, Avalanche_Lump=dict(shadow=0), Avalanche_Catch={}, Slope_Crack=dict(shadow=0), Slope_Pennant={}, Head_Groove=dict(shadow=0)),
    # What the shark rider pushes up, in place of the sand
    'bosses/shark-rider-ski/snow': dict(Snow_Fin={}, Snow_Bulge=dict(shadow=0), Snow_Wake=dict(shadow=0)),
}
LOOPS = r'^Fin_Run$|^Wake$'
