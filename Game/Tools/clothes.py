"""Who wears what on which map. export_clothes.py, bake_clothes.py and build_clothes.py read it.

In the game a mesh is called like the coast's with the place behind it: KipDesert, Gear2_KipDam. CrowdClothes.cpp looks for exactly these names, so whoever has none keeps the coast's clothes.
A map gets its clothes with one line for each file in FILES, called like the kind with the map behind it: surfer-moon, tower-breaker-moon and so on. Files that aren't in art yet are left out.
"""
# The maps with clothes of their own, as CrowdClothes.cpp calls them
ON = ('Desert', 'Dam', 'Ship', 'Corn', 'Airport', 'Ski', 'Moon')
# Written file: where it is in art, without .blend
FILES = {'surfer-desert': 'surfers/crowd-desert/surfer-desert', 'surfer-dam': 'surfers/crowd-dam/surfer-dam',
         'surfer-airport': 'surfers/crowd-airport/surfer-airport',
         **{f'{who}-airport': f'more-enemies-airport/{who}-airport' for who in ('tower-breaker', 'small-surfer', 'kite-surfer', 'crowd-carrier', 'car-hunter')},
         **{f'{who}-{on}': f'more-enemies-{on}/{who}-{on}' for who in ('tower-breaker', 'small-surfer', 'kite-surfer', 'crowd-carrier') for on in ('desert', 'dam')},
         **{f'car-hunter-{on}': f'car-hunters/car-hunter-{on}' for on in ('desert', 'dam')},
         'surfer-ship': 'surfers/crowd-ship/surfer-ship',
         'surfer-corn': 'surfers/crowd-corn/surfer-corn', **{f'{who}-corn': f'more-enemies-corn/{who}-corn' for who in ('tower-breaker', 'small-surfer', 'kite-surfer', 'crowd-carrier', 'car-hunter')},
         'surfer-ski': 'surfers/crowd-ski/surfer-ski', **{f'{who}-ski': f'more-enemies-ski/{who}-ski' for who in ('tower-breaker', 'small-surfer', 'kite-surfer', 'crowd-carrier', 'car-hunter')},
         'tough-desert': 'new-enemies/tough-desert', 'tough-dam': 'new-enemies-dam/tough-dam', 'rubber-desert': 'new-enemies/rubber', 'rubber-dam': 'new-enemies-dam/rubber-dam', 'leader-dam': 'new-enemies-dam/leader-dam',
         **{f'{who}-ship': f'more-enemies-ship/{who}-ship' for who in ('tower-breaker', 'small-surfer', 'kite-surfer', 'crowd-carrier', 'car-hunter')},
         'surfer-moon': 'map-moon/clothes/crowd/surfer-moon',
         **{f'{who}-moon': f'map-moon/clothes/others/{who}-moon' for who in ('tower-breaker', 'small-surfer', 'kite-surfer', 'crowd-carrier', 'car-hunter')}}
CROWD = ('Kip', 'Coco', 'Finn', 'Luna', 'Bo', 'June')
# Kind whose bones it has: file without its place, then every look with the start of its mesh names
KINDS = dict(Surfer=('surfer', {n: 'surfer-' + n.lower() for n in CROWD}), TowerBreaker=('tower-breaker', dict(Breaker='tower-breaker')), CarHunter=('car-hunter', dict(Hunter='car-hunter')),
             KiteSurfer=('kite-surfer', dict(Kite='kite-surfer')), CrowdCarrier=('crowd-carrier', dict(Carrier='crowd-carrier')), SmallSurfer=('small-surfer', {n: 'small-surfer' for n in ('SmallA', 'SmallB', 'SmallC')}),
             Gear=('tough', dict(Gear1='tough1', **{'Gear2_' + n: 'tough2-' + n.lower() for n in CROWD})),
             RubberSurfer=('rubber', dict(Rubber='surfer-rubber')), SurferLeader=('leader', dict(Leader='chest-leader', LeaderBare='surfer-leader')))
# The looks with a picture of their own beside the file's: in the art folder. Those of the newer maps lie beside their file and are found by themselves: small-surfer-<map>-color-b.png and -c.png
PICTURES = {f'Small{c.upper()}{on}': f'more-enemies-{on.lower()}/source/maps/small-surfer-{on.lower()}-color-{c}.png' for c in 'bc' for on in ('Desert', 'Dam')}
PICTURES['RubberDesert'] = 'new-enemies/source/maps/NewEnemies_Desert.png'  # he only changes his colors there
