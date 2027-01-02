"""All sound effects together. Each file adds its own sounds to the same list."""
import importlib, os
from effects import LIST, build, files

for part in ("weapons", "loot", "enemies", "bosses", "towers", "breakers", "screens", "racing", "party", "pets", "cars", "weapons2", "bosses2", "towers2", "weapons3", "king", "finds", "supers3", "supers4", "finale", "evolutions", "drivers", "drivers2", "newcomers", "handbag", "evolutions2", "merged", "tricks", "merged2", "evolutions3", "mergefx", "maxvolume", "crowd10", "merged3", "merged4", "thermidor", "brenda", "baggage", "klaus", "gouda", "ouch", "sublet", "topps", "norbert", "clamantha", "events", "careffects", "newcars", "homecars", "steady", "places", "tide_fresh"):
for part in ("weapons", "loot", "enemies", "bosses", "towers", "breakers", "screens", "racing", "party", "pets", "cars", "weapons2", "bosses2", "towers2", "weapons3", "king", "finds", "supers3", "supers4", "finale", "evolutions", "drivers", "drivers2", "newcomers", "handbag", "evolutions2", "merged", "tricks", "merged2", "evolutions3", "mergefx", "maxvolume", "crowd10", "merged3", "merged4", "thermidor", "brenda", "baggage", "klaus", "gouda", "ouch", "sublet", "topps", "norbert", "clamantha", "events", "careffects", "newcars", "homecars", "steady", "places", "trip_arms", "trip_merges"):
    if os.path.exists(os.path.join(os.path.dirname(os.path.abspath(__file__)), part + ".py")):
        importlib.import_module(part)
