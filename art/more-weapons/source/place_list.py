# One list of all weapon parts and their places on the buggy: (position, turn about Z, name). First place first.
WP='weapons-and-items/weapons.blend';MW='more-weapons/'
PARTS={
 'WaveTaps':dict(weapon='Personal wave',root='WaveTap_L',root2='WaveTap_R',shift2=(-2.24,0,0),spots=[((1.12,.02,.72),0,'Both sills')]),
 'ChumBucket':dict(weapon='Shark pack',root='ChumBucket',spots=[((0,1.98,.44),180,'Tow hitch')]),
 'BeachBlaster':dict(weapon='Beach ball',root='BeachBlaster',spots=[((0,-.42,2.13),0,'Roof, front')]),
 'Mortar':dict(weapon='Coconut mortar',root='Mortar',aim='Mortar_Turntable',step=5,spots=[((.93,1.02,1.31),0,'Left rear fender')]),
 'DuckDispenser':dict(weapon='Rubber duck army',root='DuckDispenser',spots=[((-.93,1.02,1.31),0,'Right rear fender')]),
 'Catcher':dict(weapon='Boomerang surfboard',root='Catcher',step=2,spots=[((0,1.0,2.24),0,'Roof, rear')]),
 'WhaleSignal':dict(weapon='Whale drop',root='WhaleSignal',spots=[((.86,-1.2,1.14),0,'Left front fender')]),
 'Washer':dict(weapon='Tornado drift',root='Washer',spots=[((0,.28,2.18),0,'Roof, middle'),((.33,.04,.96),180,'Passenger seat')]),
 'Tuba':dict(weapon='Bubble blower',root='Tuba',spots=[((-.76,-1.24,1.165),32,'Right front fender'),((-.80,.26,2.0),180,'Right edge of the roof')]),
 'Rex':dict(weapon='Meteor landing',root='Rex',spots=[((.07,1.72,1.505),180,'Rear wing, middle'),((0,-1.06,1.035),0,'Hood, middle')]),
 'HotSauce':dict(weapon='Fire trail',root='HotSauce',spots=[((-.56,1.835,.78),0,'Right exhaust'),((.56,1.835,.78),0,'Left exhaust')]),
 'Speakers':dict(weapon='Loud speakers',root='Speakers',step=3,spots=[((.89,-.10,2.0),0,'Left edge of the roof'),((0,-1.02,1.045),0,'Hood, middle')]),
 'Podium':dict(weapon='Disco ball',root='Podium',step=3,spots=[((-.80,.13,2.0),180,'Right edge of the roof'),((0,-1.02,1.045),180,'Hood, middle'),((0,-2.08,.60),180,'Front bumper')]),
 'Kennel':dict(weapon='Harpoon chain',root='Kennel',step=3,skip=('Kennel_Fire','Kennel_Home'),spots=[((0,1.60,1.505),180,'Rear wing, middle'),((.33,.04,.96),180,'Passenger seat'),((0,-2.08,.60),0,'Front bumper')]),
 'Octopus':dict(weapon='Giant octopus',root='Octopus',step=4,spots=[((0,.35,2.18),180,'Roof, middle'),((0,-1.02,1.045),180,'Hood, middle'),((.33,-.06,.96),0,'Passenger seat')]),
 'Arcade':dict(weapon='UFO',root='Arcade',step=4,skip=('Arcade_Fire',),spots=[((0,2.37,.50),0,'Rear bumper'),((.33,.04,.93),0,'Passenger seat'),((-1.45,-.02,.42),90,'Right running board')]),
 'Tub':dict(weapon='Black hole drain',root='Tub',step=4,spots=[((0,2.42,.50),0,'Rear bumper'),((0,-1.02,1.045),180,'Hood, middle'),((0,-2.08,.60),180,'Front bumper')]),
 'FryBox':dict(weapon='Seagull swarm',root='FryBox',step=4,spots=[((0,2.38,.50),0,'Rear bumper'),((.09,1.62,1.505),0,'Rear wing, middle'),((1.50,-.02,.42),-90,'Left running board')]),
 'Toolbox':dict(weapon='Crab crew',root='Toolbox',step=3,spots=[((0,2.40,.50),0,'Rear bumper'),((.33,-.02,.96),-90,'Passenger seat'),((0,-2.08,.60),180,'Front bumper')]),
 'PinballMachine':dict(weapon='Pinball',root='PinballMachine',spots=[((0,.30,2.18),0,'Whole roof')],replaces=('BeachBlaster','Catcher')),
 'TsunamiFlippers':dict(weapon='Tsunami',root='TsunamiFlippers',spots=[((0,0,0),0,'Both sills')],replaces=('WaveTaps','WhaleSignal')),
 'SharkWasher':dict(weapon='Sharknado',root='SharkWasher',spots=[((0,.28,2.18),0,'Roof, middle'),((0,2.27,.47),0,'Rear bumper')],replaces=('ChumBucket','Washer')),
 'BathTub':dict(weapon='Nuclear ducks',root='BathTub',spots=[((-1.04,1.06,1.31),180,'Right rear fender')],replaces=('DuckDispenser','Tuba')),
 'RexMortar':dict(weapon='Meteor shower',root='RexMortar',spots=[((1.02,1.04,1.31),0,'Left rear fender')],replaces=('Mortar','Rex')),
 'SauceDancer':dict(weapon='Fire tornado',root='SauceDancer',spots=[((-.56,1.835,.78),0,'Right exhaust')],replaces=('HotSauce','Washer')),
}
FILES={WP:['WaveTaps','ChumBucket','BeachBlaster','Mortar','DuckDispenser','Catcher'],'whale-drop/whale-signal.blend':['WhaleSignal'],MW+'tornado-drift.blend':['Washer'],MW+'bubble-blower.blend':['Tuba'],MW+'meteor-landing.blend':['Rex'],MW+'fire-trail.blend':['HotSauce'],
 MW+'loud-speakers.blend':['Speakers'],MW+'disco-ball.blend':['Podium'],MW+'harpoon-chain.blend':['Kennel'],MW+'giant-octopus.blend':['Octopus'],MW+'ufo.blend':['Arcade'],MW+'black-hole-drain.blend':['Tub'],MW+'seagull-swarm.blend':['FryBox'],MW+'crab-crew.blend':['Toolbox'],'super-weapons/sharknado.blend':['SharkWasher'],'super-weapons/nuclear-ducks.blend':['BathTub'],'super-weapons/meteor-shower.blend':['RexMortar'],'super-weapons/fire-tornado.blend':['SauceDancer'],'super-weapons/pinball.blend':['PinballMachine'],'super-weapons/tsunami.blend':['TsunamiFlippers']}
CARMESH=('Wheel_FL','Wheel_FR','Wheel_RL','Wheel_RR','Tub and rails','Front clip','Cage','Flight deck','Motor | Flat four','Transom','Beach pennant','Grille and lids','Hood duck','Surfboard','Roof rack','Cooler and life ring')
