# What the pictures of each tower cover: (metres, metres below the ground at the lower edge). One frame per tower, so it still grows from tile to tile.
# Kicker and Big Phony are too tall and too deep for 28 m, Whistler and Gurgle only need more room in front of their feet.
FRAME={'decoy':(29,-2.5),'ramp':(32,-3.7),'whirlpool':(28,-2.0),'lifeguard':(28.5,-3.6),
 'max':(28.6,-2.75),'ouch':(28,-2.25),'sublet':(30.2,-3.35),'topps':(29.4,-2.6),'norbert':(29.6,-3.1),'clamantha':(28.6,-2.4)}
frame=lambda k:FRAME.get(k,(28.0,-1.8))
NEWER=('decoy','ramp','lighthouse','whirlpool','lifeguard')   # the five towers with a table of parts of their own
LATEST={'max':'speaker-tower','ouch':'urchin-tower','sublet':'hermit-crab-tower','topps':'shirt-tower','norbert':'signpost-tower','clamantha':'bank-tower'}   # these stand in a pose of their own: towers_latest.py
ASIDE={'topps-b5':38}   # seen from the other side, because what this tier adds stands behind the tower: his trophy cabinet. Everything else is seen from -32
