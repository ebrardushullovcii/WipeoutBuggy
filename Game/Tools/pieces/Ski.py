"""The ski valley's own models. docs/map-pieces.md says how such a list works."""
PIECES = {
    'map-ski/events/events': dict(Avalanche_Front_A={}, Avalanche_Front_B={}, Avalanche_Lump=dict(shadow=0), Avalanche_Catch={}, Slope_Crack=dict(shadow=0), Slope_Pennant={}, Head_Groove=dict(shadow=0)),
    # What the shark rider pushes up, in place of the sand
    'bosses/shark-rider-ski/snow': dict(Snow_Fin={}, Snow_Bulge=dict(shadow=0), Snow_Wake=dict(shadow=0)),
    # Who sits in the chairlifts, and King Kelvin's ski school
    'map-ski/people/people': dict(Lift_Rider_A=dict(shadow=0), Lift_Rider_B=dict(shadow=0), Lift_Rider_C=dict(shadow=0), Ski_Pupil_A={}, Ski_Pupil_B={}, Ski_Pupil_C={}, Ski_Teacher={}),
    # Only to look at
    'map-ski/animals/animals': dict(Ski_Marmot=dict(shadow=0), Ski_Hare=dict(shadow=0), Ski_Ibex={}, Ski_Chough=dict(shadow=0)),
}
HATS = {
    'map-ski/hats/ski-hats': dict(Hat_FonduePot={}, Hat_SnowmanHead={}, Hat_SnowyPeak={}),
}
LOOPS = r'^Fin_Run$|^Wake$|^Wave$|^Scream$|^Teach$|^Peek$|^Hop$|^Chew$|^Fly$'
