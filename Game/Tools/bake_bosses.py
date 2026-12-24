"""Turns the loose pieces of the bosses on the new maps into plain meshes plus one small picture of all their movements, like bake_items.py does for what the car throws.

  python bake_bosses.py <art/bosses, with the .glb files from export_boss.py> <output folder>

boss_props.json has the same form as props.json. The bosses themselves are baked by bake_crowd.py.
"""
import json, os, re, sys
import bake_items, bake_props as B

B.LOOPS, B.ONCE = re.compile('^Granny_(?:Walk|Wave)$'), set()
flat, solid = dict(shadow=0), {}
# File, then per piece: root, only and shadow as in bake_props.py. In the files they lie side by side, and each one's own origin counts. What lies flat on the ground throws no shadow.
PIECES = {
    'lord-thermidor/thermidor-props': dict(Thermidor_Butter=flat, Thermidor_Band=solid, Thermidor_Tray=solid, Thermidor_BowTie=solid),
    'big-brenda/brenda-props': dict(Brenda_Egg=solid, Brenda_Egg_Cracked=solid, Brenda_Shell=solid, Brenda_Omelette=flat, Brenda_Feather=solid),
    'big-brenda/brenda-judge': dict(Brenda_Judge=dict(root='BJ_Rig')),
    'excess-baggage/baggage-props': dict(Baggage_Case=solid, Baggage_Flying=solid, Baggage_Sock=solid, Baggage_Shell_Big=solid, Baggage_Shell_Middle=solid, Granny=dict(root='Granny_Rig')),
    'cuckoo-klaus/klaus-props': dict(Klaus_Hand_Big=solid, Klaus_Hand_Small=solid, Klaus_Number_Seven=solid, Klaus_Spring=solid),
    'planet-gouda/gouda-props': dict(**{'Gouda_Ring_' + n: solid for n in ('Cheese_A', 'Cheese_B', 'Cheese_C', 'DeckChair', 'ParkingMeter', 'Surfer', 'PedalBoat', 'Popcorn', 'Satellite', 'Goldfish', 'Crumbs')}),
}

if __name__ == '__main__':
    src, out = sys.argv[1:3]; there = {f: p for f, p in PIECES.items() if os.path.exists(os.path.join(src, f + '.glb'))}
    for f in PIECES:
        if f not in there: print('missing', f)
    if not there: raise SystemExit('None of the files is there. Make them with: Import-Bosses.ps1 -Step export')
    pieces = bake_items.bake_all(src, out, there, 'boss_props', 'Boss_')
    json.dump(dict(pieces=pieces), open(os.path.join(out, 'boss_props.json'), 'w'), separators=(',', ':'))
