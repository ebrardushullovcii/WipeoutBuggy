"""All 41 parts that weapons put on a car: 27 weapons and 14 super weapons. Name: weapon, file, and whose places a super weapon takes over."""
PARTS = {
    'WaveTaps': ('Personal wave',), 'ChumBucket': ('Shark pack',), 'BeachBlaster': ('Beach ball',), 'Mortar': ('Coconut mortar',), 'DuckDispenser': ('Rubber duck army',), 'Catcher': ('Boomerang surfboard',), 'WhaleSignal': ('Whale drop',),
    'Washer': ('Tornado drift',), 'Tuba': ('Bubble blower',), 'Rex': ('Meteor landing',), 'HotSauce': ('Fire trail',), 'Speakers': ('Loud speakers',), 'Podium': ('Disco ball',), 'Kennel': ('Harpoon chain',), 'Octopus': ('Giant octopus',),
    'Arcade': ('UFO',), 'Tub': ('Black hole drain',), 'FryBox': ('Seagull swarm',), 'Toolbox': ('Crab crew',), 'Flamingo': ('Inflatable flamingo',), 'SawFish': ('Saw wheels',), 'Snowman': ('Frost exhaust',), 'Ant_L': ('Laser headlights',),
    'Coffin': ('Sunscreen slick',), 'Cat': ('Lightning link',), 'IroningBoard': ('Ghost cars',), 'BabySeat': ('Roof tower',),
    'PinballMachine': ('Pinball', 'BeachBlaster', 'Catcher'), 'TsunamiFlippers': ('Tsunami', 'WaveTaps', 'WhaleSignal'), 'SharkWasher': ('Sharknado', 'ChumBucket', 'Washer'), 'BathTub': ('Nuclear ducks', 'DuckDispenser', 'Tuba'),
    'RexMortar': ('Meteor shower', 'Mortar', 'Rex'), 'SauceDancer': ('Fire tornado', 'HotSauce', 'Washer'), 'KrakenKennel': ('Kraken', 'Octopus', 'Kennel'), 'DJBooth': ('Dance floor', 'Podium', 'Speakers'),
    'NightShift': ('Ghost army', 'IroningBoard', 'BabySeat'), 'LaserCat': ('Storm grid', 'Cat', 'Ant_L'), 'MumPhone': ('Alien abduction', 'Arcade', 'Tub'), 'CrabTower': ('Crab bombers', 'FryBox', 'Toolbox'),
    'JudgeDesk': ('Slip and slide', 'Coffin', 'Snowman'), 'MusicBlender': ('Flamingo blender', 'Flamingo', 'SawFish')}
NEW = {'KrakenKennel': 'super-weapons/kraken', 'DJBooth': 'super-weapons/dance-floor', 'NightShift': 'super-weapons/ghost-army', 'LaserCat': 'super-weapons/storm-grid', 'MumPhone': 'super-weapons-cloud/alien-abduction/alien-abduction',
       'CrabTower': 'super-weapons-cloud/crab-bombers/crab-bombers', 'JudgeDesk': 'super-weapons-cloud/slip-and-slide/slip-and-slide', 'MusicBlender': 'super-weapons-cloud/flamingo-blender/flamingo-blender'}
def gone(n): return PARTS[n][1:]
assert len(PARTS) == 41
