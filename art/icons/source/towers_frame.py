# What the pictures of each tower cover: (metres, metres below the ground at the lower edge). One frame per tower, so it still grows from tile to tile.
# Kicker and Big Phony are too tall and too deep for 28 m, Whistler and Gurgle only need more room in front of their feet.
FRAME={'decoy':(29,-2.5),'ramp':(32,-3.7),'whirlpool':(28,-2.0),'lifeguard':(28.5,-3.6)}
frame=lambda k:FRAME.get(k,(28.0,-1.8))
NEWER=('decoy','ramp','lighthouse','whirlpool','lifeguard')   # the five towers with a table of parts of their own
