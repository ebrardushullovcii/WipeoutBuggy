"""Who wears what on Redwater and at the dam. export_clothes.py, bake_clothes.py and build_clothes.py read it.

In the game a mesh is called like the coast's with the place behind it: KipDesert, Gear2_KipDam. CrowdClothes.cpp looks for exactly these names, so whoever has none keeps the coast's clothes.
"""
# Written file: where it is in art, without .blend
FILES = {'surfer-desert': 'surfers/crowd-desert/surfer-desert', 'surfer-dam': 'surfers/crowd-dam/surfer-dam',
         **{f'{who}-{on}': f'more-enemies-{on}/{who}-{on}' for who in ('tower-breaker', 'small-surfer', 'kite-surfer', 'crowd-carrier') for on in ('desert', 'dam')},
         **{f'car-hunter-{on}': f'car-hunters/car-hunter-{on}' for on in ('desert', 'dam')},
         'tough-desert': 'new-enemies/tough-desert', 'tough-dam': 'new-enemies-dam/tough-dam', 'rubber-desert': 'new-enemies/rubber', 'rubber-dam': 'new-enemies-dam/rubber-dam', 'leader-dam': 'new-enemies-dam/leader-dam'}
CROWD = ('Kip', 'Coco', 'Finn', 'Luna', 'Bo', 'June')
# Kind whose bones it has: file without its place, then every look with the start of its mesh names
KINDS = dict(Surfer=('surfer', {n: 'surfer-' + n.lower() for n in CROWD}), TowerBreaker=('tower-breaker', dict(Breaker='tower-breaker')), CarHunter=('car-hunter', dict(Hunter='car-hunter')),
             KiteSurfer=('kite-surfer', dict(Kite='kite-surfer')), CrowdCarrier=('crowd-carrier', dict(Carrier='crowd-carrier')), SmallSurfer=('small-surfer', {n: 'small-surfer' for n in ('SmallA', 'SmallB', 'SmallC')}),
             Gear=('tough', dict(Gear1='tough1', **{'Gear2_' + n: 'tough2-' + n.lower() for n in CROWD})),
             RubberSurfer=('rubber', dict(Rubber='surfer-rubber')), SurferLeader=('leader', dict(Leader='chest-leader', LeaderBare='surfer-leader')))
# The looks with a picture of their own beside the file's: in the art folder
PICTURES = {f'Small{c.upper()}{on}': f'more-enemies-{on.lower()}/source/maps/small-surfer-{on.lower()}-color-{c}.png' for c in 'bc' for on in ('Desert', 'Dam')}
PICTURES['RubberDesert'] = 'new-enemies/source/maps/NewEnemies_Desert.png'  # he only changes his colors there
