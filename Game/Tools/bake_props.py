"""Turns the animated weapon models into plain meshes plus one small picture of all their movements, like bake_crowd.py does for the surfers.

  python bake_props.py <folder with the GLB files> <output folder> [art folder]

Everything that moves counts as a bone, whether it hangs on a skeleton or is an object of its own. In props.exr every row is one frame and every bone takes three pixels.
The pieces lie below and beside each other in there, because a graphics card takes no picture higher than 16384. The number of a bone in a mesh counts from the left edge of the picture.
props.json says where each clip starts, and where named places such as the seats of the tornado are in every frame.
"""
import hashlib, json, os, re, shutil, struct, sys, tempfile, unicodedata
from pathlib import Path
import numpy as np
import finds_pieces, join_paints

FPS = 30
MAPS = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'art', 'last-weapons', 'source', 'maps')
TYPES = {5120: 'i1', 5121: 'u1', 5122: 'i2', 5123: 'u2', 5125: 'u4', 5126: 'f4'}
WIDTH = dict(SCALAR=1, VEC2=2, VEC3=3, VEC4=4, MAT4=16)
P3 = np.array([[1, 0, 0], [0, 0, 1], [0, 1, 0]], float)  # glTF is Y up, Unreal is Z up and mirrored

# File, then per piece: the node it hangs on. '^' in front: the object moves by itself, so its place is that of its parent.
# only / but: which meshes below that node. spots: places the game asks for. lod: use the lighter mesh. clips: only these, or 0 for none. hide: leave out what hangs on these bones. loop: clips that go round, all others stop at the end.
CREW = ['Arrive', 'Stand', 'Block', 'Flex', 'Run', 'Cheer', 'Grab', 'CarryRun', 'Toss', 'Repair', 'Hold', 'GoHome']  # the moves of Whistler's lifeguards that the game plays
PIECES = {
    'weapons': dict(Shark=dict(root='Shark', only=['Shark_Mesh']), Shark_Ripple=dict(shadow=0), ChumBucket={}, BeachBall=dict(root='BeachBall_Ball'), BeachBlaster={}, Coconut_Bomb={}, Coconut_Halves={}, Coconut_Target=dict(shadow=0),
                    Mortar=dict(but=['Mortar_Turntable', 'Mortar_Barrel']), MortarTop=dict(root='Mortar_Turntable', spots=['Mortar_Barrel']), Duck=dict(root='^Duck'), DuckDispenser={}, Boomerang=dict(root='^Boomerang'), Catcher={}, WaveTap_L={}, WaveTap_R={}),
    'items': dict(LootBox={}),
    'tornado-drift': dict(Tornado=dict(spots=['catch_1', 'catch_2', 'catch_3']), Washer={}),
    'bubble-blower': dict(Bubble=dict(shadow=0), Tuba=dict(but=['Tuba_RoofArms']), Tuba_RoofArms=dict(root='Tuba', only=['Tuba_RoofArms'], clips=0)),
    'meteor-landing': dict(Meteor={}, Footprint=dict(shadow=0), Rex={}),
    'fire-trail': dict(Flame_Orange=dict(root='Flame', only=['Flame_Orange'], shadow=0), Flame_Blue=dict(root='Flame', only=['Flame_Blue'], shadow=0), Trail_Orange=dict(shadow=0), Trail_Blue=dict(shadow=0), HotSauce={}),
    'loud-speakers': dict(BeatRing=dict(shadow=0), Speakers=dict(but=['Speakers_RoofArms']), Speakers_RoofArms=dict(root='Speakers', only=['Speakers_RoofArms'], clips=0)),
    'disco-ball': dict(DiscoBall=dict(but=['Disco_Beams'], shadow=0), Disco_Lights=dict(root='DiscoBall', only=['Disco_Beams'], shadow=0), Podium=dict(but=['Podium_RoofArms', 'Podium_BumperArms']), Podium_RoofArms=dict(root='Podium', only=['Podium_RoofArms'], clips=0), Podium_BumperArms=dict(root='Podium', only=['Podium_BumperArms'], clips=0)),
    'harpoon-chain': dict(HarpoonDog={}, Chain_Meter=dict(shadow=0), Kennel=dict(but=['Kennel_BumperArms'], spots=['Kennel_DogSpot', 'Kennel_Turn']), Kennel_BumperArms=dict(root='Kennel', only=['Kennel_BumperArms'], clips=0)),
    'giant-octopus': dict(OctoArm={}, Octopus=dict(spots=['Arm_Spot'])),
    'inflatable-flamingo': dict(Flamingo=dict(but=['Flamingo_Head_2', 'Flamingo_Head_3'])),
    'whale': dict(Whale={}), 'whale-pool': dict(Whale_Pool=dict(shadow=0)), 'squashed-surfer': dict(Squashed=dict(shadow=0)), 'splash': dict(Splash=dict(shadow=0)), 'whale-signal': dict(WhaleSignal={}),
    'marks': dict(Warning_Ring=dict(shadow=0), Whale_Shadow=dict(shadow=0), Whale_Puddle=dict(shadow=0)),
    'ufo': dict(UFO=dict(spots=['UFO_Grip']), Arcade=dict(but=['Arcade_HitchArms']), Arcade_HitchArms=dict(root='Arcade', only=['Arcade_HitchArms'], clips=0)),
    'crab-crew': dict(Crab={}, CrabKing={}, Toolbox=dict(but=['Toolbox_HitchArms', 'Toolbox_BumperArms']), Toolbox_HitchArms=dict(root='Toolbox', only=['Toolbox_HitchArms'], clips=0), Toolbox_BumperArms=dict(root='Toolbox', only=['Toolbox_BumperArms'], clips=0)),
    # The vampire and his five bottles are drawn by WeaponSunscreen.cpp, so nothing here is called Coffin like in places.json.
    'sunscreen-slick': dict(Slick=dict(shadow=0), Slick_Sun=dict(shadow=0), Glob=dict(lod=1), Coffin_Count=dict(root='Coffin', but=['Bottle_']), Coffin_Bald=dict(root='Coffin', but=['Bottle_'], hide=['shade']), **{f'Bottle_{i}': {} for i in range(1, 6)}),
    'pinball': dict(Boing=dict(lod=1), Bonk=dict(lod=1), PinballMachine=dict(lod=1, spots=['Ball_Spawn'])),
    'lifeguard': dict(Guard=dict(root='Lifeguard', only=['Lifeguard_Body', 'Lifeguard_Hair', 'Lifeguard_Float'], lod=1, clips=CREW), GuardCap=dict(root='Lifeguard', only=['Lifeguard_Body', 'Lifeguard_Cap', 'Lifeguard_Float'], lod=1, clips=CREW)),
    'lifeguard-muscle': dict(GuardMuscle=dict(root='Muscle', only=['Muscle_Body', 'Muscle_Cap'], lod=1, clips=CREW + ['Grab_Carrier', 'CarryRun_Carrier', 'Toss_Carrier'])),
    'lifeguard-hunk': dict(GuardHunk=dict(root='Hunk', only=['Hunk_Body', 'Hunk_Cap'], lod=1, clips=['Arrive', 'Stand', 'Block', 'Flex', 'Run', 'Cheer', 'ScoopUp', 'ArmfulRun', 'ArmfulToss', 'Wrestle', 'GoHome'])),
    'urchin-small': dict(Urchin_Small=dict(root='Urchin', only=['Urchin_Small']), Urchin_Yellow=dict(root='Urchin', only=['Urchin_Yellow'])),
    'urchin-sister': dict(Urchin_Sister=dict(root='UrchinSister', only=['Urchin_Sister'])),
    'urchin-beanbag': dict(Urchin_Beanbag={}, Urchin_Beanbag_Popped={}), 'urchin-seatbelt': dict(Urchin_SeatBelt={}),
    'tsunami': dict(FloWave=dict(lod=1, spots=['RideSpot_1', 'RideSpot_2', 'RideSpot_3', 'RideSpot_4']), TsunamiFlippers=dict(lod=1), BigFlo=dict(root='FloWave', only=['FloWave_Flo'], lod=1)),
    # The Big One: one closed wave from the same piece laid end to end, its two outer ends, and the foam around each giant Flo. BigFlo above is Flo without her piece of the ring.
    'big-one': dict(BigWave=dict(shadow=0, clips=0), BigWaveEnd_L=dict(shadow=0, clips=0), BigWaveEnd_R=dict(shadow=0, clips=0), BigFoam=dict(shadow=0, clips=0), **{'BigWaveFoam_%d' % q: dict(shadow=0, clips=0) for q in (1, 2, 3, 4)}),
    # WeaponFrostExhaust.cpp draws both snowmen itself. Once they are contagious, the ice bag goes and somebody else sits on the head.
    'frost-exhaust': dict(Snowman_Cold=dict(root='Snowman'), Snowman_Host=dict(root='Snowman', hide=['bag'], spots=['head']), FrostCloud=dict(shadow=0), FrostCloud_Plain=dict(root='FrostCloud', but=['FrostCloud_Germs'], shadow=0), IceBlock=dict(shadow=0)),
    # WeaponLaserHeadlights.cpp draws the ants itself, because their heads turn. So they aren't called Ant_L and Ant_R like in places.json, or the arsenal would draw them too.
    'laser-headlights': dict(Ant_Left=dict(root='Ant_L', spots=['Ant_L_Beam']), Ant_Right=dict(root='Ant_R', spots=['Ant_R_Beam']), LaserBeam=dict(shadow=0), BurnSpot=dict(shadow=0)),
    'seagull-swarm': dict(Gull=dict(but=['Gull_XP']), Gull_XP=dict(root='Gull', only=['Gull_XP'], shadow=0), Fry={}, FryBox=dict(but=['FryBox_HitchArms']), FryBox_HitchArms=dict(root='FryBox', only=['FryBox_HitchArms'], clips=0)),
    'black-hole-drain': dict(Drain=dict(shadow=0, spots=['Drain_Mouth']), Tub=dict(but=['Tub_HitchArms', 'Tub_BumperArms']), Tub_HitchArms=dict(root='Tub', only=['Tub_HitchArms'], clips=0), Tub_BumperArms=dict(root='Tub', only=['Tub_BumperArms'], clips=0)),
    # Ghost cars: every sheet in three patterns. The ironing board's second and third sheet come one by one, with the levels.
    'ghost-cars': dict(**{'Ghost_' + n + p: dict(root='Ghost_' + n, spots=['Puff_Spot_' + n], paint=dict(M_Weapons6_Sheet_White='Sheet' + p) if p else {}) for n in ('Buggy', 'Motorcycle', 'Monster') for p in ('', '_Roses', '_Picnic')},
                       Ghost_Puff=dict(shadow=0), Boo_Word=dict(root='Boo', only=['Boo_Word'], shadow=0), Boo_Ring=dict(root='Boo', only=['Boo_Ring'], shadow=0),
                       IroningBoard=dict(but=['Fold_2', 'Fold_3']), Fold_2=dict(root='IroningBoard', only=['Fold_2'], clips=0), Fold_3=dict(root='IroningBoard', only=['Fold_3'], clips=0)),
    # The next three show their part on the car themselves, so its pieces must not have the name from places.json: Cat, BabySeat and SawFish.
    'lightning-link': dict(Cat_Body=dict(root='Cat', but=['Balloon_'], spots=['Link_Spot_1', 'Link_Spot_2', 'Link_Spot_3', 'Link_Spot_4']), **{f'Cat_Balloon_{i}': dict(root='Cat', only=[f'Balloon_{i}']) for i in (1, 2, 3, 4)},
                           **{f'Bolt_{i}': dict(shadow=0) for i in (1, 2, 3, 4)}, Link_Paw=dict(but=['Paw_Balloon'], shadow=0), **{f'Paw_Balloon_{i}': dict(root='Link_Paw', only=[f'Paw_Balloon_{i}']) for i in (1, 2, 3, 4)}, Spark_Mouse=dict(shadow=0)),
    'roof-tower': dict(BabySeat_Shell=dict(root='BabySeat', only=['Seat_Shell', 'Sign_']), BabySeat_Empty=dict(root='BabySeat', only=['Seat_Shell', 'Sign_Spring'], clips=0), Baby_Mobile=dict(root='BabySeat', only=['Seat_Mobile', 'Mobile_Toys']), Baby_Milk=dict(root='BabySeat', only=['Seat_Milk'], clips=0), Baby_Crown=dict(root='BabySeat', only=['Seat_Crown'], clips=0),
                       **{'Baby_' + n: dict(root='BabySeat', only=['Baby_' + n], spots=['Shot_Spot_' + n]) for n in ('Riptide', 'BrainFreeze', 'Gusto', 'Livewire', 'BigPhony', 'Kicker')}, **{'Shot_' + n: dict(root='^Shot_' + n, shadow=0) for n in ('Riptide', 'BrainFreeze', 'Gusto', 'Livewire', 'BigPhony', 'Kicker')}),
    'tower-babies': dict(**{'Baby_' + n: dict(root=f'Baby_{n}_Rig', spots=['Shot_Spot_' + n]) for n in ('Glare', 'Gurgle')}, **{'Shot_' + n: dict(root='^Shot_' + n, shadow=0) for n in ('Glare', 'Gurgle')}),
    # The mini evolutions
    'joyride': dict(Joyride=dict(lod=1, spots=[f'net_{i}' for i in range(1, 7)])),
    'wobbly-tower': dict(WobblyTower=dict(lod=1)),
    'strike': dict(Lane=dict(but=['Lane_Arrows'], shadow=0, lod=1), Lane_Arrows=dict(root='Lane', only=['Lane_Arrows'], shadow=0, lod=1), Lane_End=dict(shadow=0, lod=1), StrikeBall=dict(lod=1), Pin=dict(lod=1), StrikeSign=dict(shadow=0, lod=1), CountBall={}),
    'grabby-water': dict(GrabbyWater=dict(lod=1, shadow=0), DizzyRing=dict(lod=1, shadow=0)),
    'synchronised-sharks': dict(SynchroShark=dict(lod=1), SynchroPool=dict(lod=1, shadow=0), ChumBucket_Flowers=dict(lod=1)),
    'sticky-ball': dict(StickyBall=dict(lod=1, spots=[f'stick_{i:02}' for i in range(1, 15)]), GumBurst=dict(lod=1, shadow=0), BlasterGum=dict(lod=1)),
    'angry-palm': dict(AngryPalm=dict(lod=1), MortarSprout=dict(lod=1)),
    'nest-egg': dict(NestEgg=dict(but=['NestEgg_Chute'], lod=1), NestEgg_Chute=dict(root='NestEgg', only=['NestEgg_Chute'], lod=1), Recruit=dict(lod=1), BroodNest=dict(lod=1)),
    'dizzy-board': dict(DizzyBoard=dict(lod=1), DizzyWind=dict(lod=1, shadow=0)),
    'frying-pan': dict(Pan=dict(lod=1), Butter=dict(lod=1), Sizzle=dict(lod=1, shadow=0)),
    'dinosaur-boots': dict(DinoBoots=dict(lod=1), RexBoots=dict(lod=1)),
    'wall-of-sound': dict(SpeakerTower_A=dict(lod=1), SpeakerTower_B=dict(lod=1)),
    'walkies': dict(Walkies=dict(lod=1, spots=['lead'] + [f'catch_{i}' for i in range(1, 9)]), Lead={}, LeadKnot=dict(lod=1)),
    'saw-wheels': dict(SawFish_Fish=dict(root='SawFish', but=['SawFish_Nose']), SawFish_Saw=dict(root='SawFish', only=['SawFish_Nose']), HalfBoards=dict(shadow=0)),
    # The mini evolutions. Sheets come off the pile one by one from the top, so those that can go are pieces of their own.
    'spare-sheets': dict(**{'Spare_' + n: dict(root='SpareGhost', paint=dict(M_SpareSheets_White='M_SpareSheets_' + n) if n != 'White' else {}) for n in ('White', 'Roses', 'Picnic')}, FlipFlops=dict(shadow=0),
                         Stack_Rest=dict(root='SheetStack', only=['Stack_1', 'Stack_2', 'Stack_3']), **{f'Stack_{i}': dict(root='SheetStack', only=[f'Stack_{i}']) for i in range(4, 10)}, Stack_Sign=dict(root='SheetStack', only=['Stack_Sign'])),
    'day-out': dict(**{'Day_' + n: dict(root=f'Day_{n}_Rig', lod=1, spots=['Day_Shot_' + n]) for n in ('Riptide', 'BrainFreeze', 'Gusto', 'Livewire', 'BigPhony', 'Kicker', 'Glare', 'Gurgle')}, Seat_Back={}),
    'static-cling': dict(Fluff_Body=dict(root='FluffCat', but=['FluffCat_Balloon_'], lod=1, spots=['Cling_Spot_1', 'Cling_Spot_2', 'Cling_Spot_3', 'Cling_Spot_4']), **{f'Fluff_Balloon_{i}': dict(root='FluffCat', only=[f'FluffCat_Balloon_{i}']) for i in (1, 2, 3, 4)},
                         **{f'ClingLine_{i}': dict(root=f'^ClingLine_{i}', shadow=0) for i in (1, 2, 3, 4)}, **{f'ClingPeg_{i}': dict(root='ClingPeg', only=['Peg_Mesh', 'Peg_LOD', f'Peg_Bow_{i}'], lod=1, spots=['Peg_Grip']) for i in (1, 2, 3, 4)}, OddSock={}),
    'its-catching': dict(Germ=dict(but=['Germ_Hat'], lod=1), **{f'Germ_Hat_{i}': dict(root='Germ', only=[f'Germ_Hat_{i}'], lod=1) for i in (1, 2, 3)}, Passenger=dict(lod=1)),
    'hall-of-mirrors': dict(**{f'MirrorAnt_{s}': dict(but=[f'MirrorAnt_{s}_Light'], lod=1, spots=[f'MirrorAnt_{s}_Beam']) for s in 'LR'}, **{f'MirrorLight_{s}': dict(root=f'MirrorAnt_{s}', only=[f'MirrorAnt_{s}_Light'], shadow=0) for s in 'LR'},
                            **{f'RainbowBeam_{i}': dict(shadow=0, lod=1) for i in range(1, 7)}, BounceFlash=dict(shadow=0, lod=1)),
    'surfer-mirror': dict(PocketMirror=dict(root='surfer', only=['Extra_PocketMirror'], shadow=0)),
    'finders-keepers': dict(Thief=dict(but=['Loot_', 'Thief_XP'], lod=1, spots=['cargo']), **{f'Loot_{n}': dict(root='Thief', only=[f'Loot_{n}'], lod=1) for n in ('Kip', 'Coco', 'Finn', 'Luna', 'Bo', 'June')}, Thief_XP=dict(root='Thief', only=['Thief_XP'], lod=1, shadow=0), Fury=dict(lod=1, shadow=0),
                            FryBox_Loot=dict(root='FryBox', only=['FryBox_Loot']), FryBox_Mask=dict(root='FryBox', only=['Guard_Disguise'])),
    'walkabout': dict(Walkabout=dict(lod=1, spots=['mouth'])),
    'loose-screws': dict(RoundSaw=dict(lod=1), SawHub=dict(spots=['Round_Spot'])),
    # The flamingo's small heads are pieces of their own, because the one whose long neck is out has to go.
    'gulp': dict(Gulp=dict(but=['Gulp_HitchArms', 'Gulp_Head_'], lod=1, spots=['Gulp_Spot_1', 'Gulp_Spot_2', 'Gulp_Spot_3']), **{f'Gulp_Head_{i}': dict(root='Gulp', only=[f'Gulp_Head_{i}'], lod=1) for i in (1, 2, 3)}, Gulp_HitchArms=dict(root='Gulp', only=['Gulp_HitchArms'], clips=0),
                 GulpNeck=dict(lod=1, spots=['GulpNeck_Beak', 'GulpNeck_Guest']), BurpBlast=dict(lod=1, shadow=0), BurpWord=dict(shadow=0)),
    'conga-line': dict(Bandleader=dict(root='Bandleader', lod=1), CongaDrum=dict(only=['CongaDrum_Mesh'], clips=0), CongaDrum_RoofArms=dict(root='CongaDrum', only=['CongaDrum_RoofArms'], clips=0), CongaDrum_BumperArms=dict(root='CongaDrum', only=['CongaDrum_BumperArms'], clips=0),
                       CongaPlume=dict(lod=1, shadow=0), CongaStage=dict(lod=1)),
    'juggling-act': dict(Juggler=dict(lod=1, spots=['Arm_Spot']), GrabArm=dict(lod=1, spots=['hold']), JuggledSurfers=dict(shadow=0, spots=['surfer_1', 'surfer_2', 'surfer_3'])),
    'gift-wrap': dict(GiftBundle=dict(lod=1, spots=['Chain_Spot'] + [f'seat_{i}' for i in range(1, 7)]), WrapDog=dict(lod=1), Kennel_Bow=dict(lod=1)),
    'bouncy-whale': dict(BouncyWhale=dict(only=['BouncyWhale_LOD1'], lod=1), BouncyWhale_Bubble=dict(root='BouncyWhale', only=['BouncyWhale_Bubble'], lod=1, shadow=0)),
    'bubble-wrap': dict(Wrap_Film=dict(root='BubbleWrap', only=['Wrap_Film'], shadow=0), **{f'Wrap_Bumps_{i}': dict(root='BubbleWrap', only=[f'Wrap_Bumps_{i}'], lod=1, shadow=0) for i in (1, 2, 3)},
                        Wrap_Print=dict(root='BubbleWrap', only=['Wrap_Tape', 'Wrap_Labels'], shadow=0), Wrap_Burst=dict(root='BubbleWrap', only=['Wrap_Burst'], lod=1, shadow=0)),
    # The aerial with a charm for each of the five effects, and what lies on the ground. bake_worn.py puts the socks, notes and spines on the surfers.
    'effect-charms': dict(Aerial=dict(root='Aerial_Rig', spots=[f'Hook_{i}' for i in range(1, 7)]), Aerial_Rod={}, **{'Charm_' + n: dict(root=f'Charm_{n}_Rig') for n in ('WetSocks', 'Grudge', 'ShowOff', 'Snacks', 'CactusHug')}, Pickup_HotDog=dict(root='Pickup_HotDog_Rig', lod=1), Score_6_5=dict(root='Score_6_5_Rig', shadow=0), Score_7=dict(root='Score_7_Rig', shadow=0),
                          Note_KickMe=dict(shadow=0), Spines=dict(shadow=0), WetFootprint=dict(root='Footprint', shadow=0), Drops=dict(shadow=0)),
}
PIECES.update(finds_pieces.PIECES)
# From export_enemies.py: what the enemies with a job of their own throw, build and leave behind, in the colours of each map. The nightcap fits every tower. only_clips: the others don't matter for this piece.
for on, file in (('', 'coast'), ('_Desert', 'desert'), ('_Dam', 'dam')):
    PIECES['melons-' + file] = {'Melon' + on: dict(root='melon_LOD0'), 'MelonSplat' + on: dict(root='MelonSplatRig'), 'MelonsFall' + on: dict(root='MelonsFallRig')}
    PIECES['hotel-' + file] = {'CastleHeap' + on: dict(root='hotel', only=['hotel_heap'], clips=0), 'CastleHalf' + on: dict(root='hotel', only=['hotel_half'], clips=0), 'CastleOpen' + on: dict(root='hotel', only=['hotel_open']),
                               'CastleRubble' + on: dict(root='hotel', only=['hotel_rubble'], only_clips='Hotel_Break')}
    PIECES['cutout-' + file] = {'SneakBoard' + on: dict(root='cutout-loose_LOD0')}
    PIECES['tent-' + file] = {'Tent' + on: dict(root='hitchhiker-tent_LOD0', clips=0)}
    PIECES['tire-' + file] = {'TireLoose' + on: dict(root='tire_loose_LOD0', clips=0)}
    PIECES['pops-' + file] = {f'BalloonPop{i}' + on: dict(root=f'balloon_pop_{i}_LOD0', clips=0, shadow=0) for i in range(1, 9)}
PIECES['sleep'] = dict(Nightcap=dict(root='nightcap'), Zzz=dict(root='zzz', lod=1, shadow=0))
LOOPS = re.compile(r'Cap_Sleep|Hotel_Open|Swim|March|Spin|Idle|Loop|Float|Strain|Fly|Wave$|Dance|Rest|Party|Groove|Wait|Hold|Hover|Read|Walk|Flutter|StadiumWave|Peek|Sniffle|Scrub|Guard|Aerial_Drive|WetSocks_Drip|Grudge_Flap|ShowOff_Swing|Snacks_Swing|HotDog_Bob|Urchin_Waddle|Urchin_Sleep|Urchin_Ride')
ONCE = {'Flippers_Wave', 'Walkabout_Rise', 'Walkabout_Gulp', 'Walkabout_Leave'}


def slug(s): return re.sub(r'[^A-Za-z0-9]+', '_', unicodedata.normalize('NFKD', s).encode('ascii', 'ignore').decode()).strip('_') or 'Piece'

# The merged weapons
PIECES.update({
    'sharknado': dict(Sharknado=dict(lod=1, spots=['catch_1', 'catch_2', 'catch_3']), SharkWasher=dict(lod=1, but=['SharkWasher_HitchArms']), SharkWasher_HitchArms=dict(root='SharkWasher', only=['SharkWasher_HitchArms'], clips=0)),
    'fire-tornado': dict(FireTornado=dict(lod=1), SauceDancer=dict(lod=1)),
    'kraken': dict(KrakenArm=dict(lod=1, spots=['seat_1', 'seat_2', 'seat_3']), KrakenKennel=dict(lod=1, but=['KrakenKennel_HitchArms']), KrakenKennel_HitchArms=dict(root='KrakenKennel', only=['KrakenKennel_HitchArms'], clips=0)),
    # Ghost army: the same pram six times, each with a blankie of its own. The babies are those of the roof tower.
    'ghost-army': dict(**{f'GhostPram_{i}': dict(root='GhostPram', only=['Pram_', 'GhostFace_', f'Blankie_{i}'], lod=1, spots=['seat']) for i in range(1, 7)}, Pacifier=dict(root='^Pacifier', lod=1), BooHoo=dict(lod=1, shadow=0), NightShift=dict(lod=1)),
    'grown-up': dict(GrownUp=dict(lod=1, spots=['shot', *(f'pram_{i}' for i in range(1, 7))])),
    'meteor-shower': dict(CocoMeteor=dict(lod=1), RexMortar=dict(lod=1, spots=['Meteor_Spawn'])),
    'nuclear-ducks': dict(BathDuck=dict(lod=1, only=['BathDuck_Mesh', 'BathDuck_LOD1']), BathDuck_Bubble=dict(root='BathDuck', only=['BathDuck_Bubble'], lod=1, shadow=0), FoamDuck=dict(lod=1), BathTub=dict(lod=1, spots=['Duck_Spawn'])),
    'dance-floor': dict(MegaBass=dict(lod=1), DiscoStar=dict(lod=1, but=['DiscoStar_Beams']), DiscoStar_Beams=dict(root='DiscoStar', only=['DiscoStar_Beams'], lod=1, shadow=0), DJBooth=dict(lod=1, but=['DJBooth_RoofArms']), DJBooth_RoofArms=dict(root='DJBooth', only=['DJBooth_RoofArms'], clips=0),
                        **{f'DanceTile_{i}': dict(root=f'Tile_{i}', shadow=0, lod=1) for i in range(1, 6)}, **{f'DanceShaft_{i}': dict(root=f'Shaft_{i}', shadow=0, lod=1) for i in range(1, 6)}),
    # The cat, her lightning wool, the red dot and the cat on the car, who aims it.
    'storm-grid': dict(StormCat=dict(lod=1), Wool_A=dict(root='Wool', only=['Wool_A'], shadow=0), Wool_B=dict(root='Wool', only=['Wool_B'], shadow=0), Wool_C=dict(root='Wool', only=['Wool_C'], shadow=0),
                       WoolBall=dict(lod=1, shadow=0), RedDot=dict(shadow=0), Laser_Line=dict(shadow=0), LaserCat=dict(lod=1)),
    'alien-abduction': dict(Mothership=dict(lod=1, only=['Mothership_Mesh', 'Mothership_LOD1'], spots=[f'catch_{i}' for i in range(1, 9)] + [f'bag_{i}' for i in range(1, 4)]), Mothership_Beam=dict(root='Mothership', only=['Mothership_Beam'], lod=1, shadow=0),
                            MumPhone=dict(lod=1, but=['MumPhone_HitchArms']), MumPhone_HitchArms=dict(root='MumPhone', only=['MumPhone_HitchArms'], clips=0)),
    # What Mum takes off the surfers
    'tough-coast': {f'Loose_{n.title()}': dict(root=f'loose_{n}', clips=0) for n in ('pot', 'noodle', 'mitt', 'wing', 'grate')},
})
# The surprises. The chest, what falls out of it and the sand stand on the same spot. The hats all bounce the same way.
PIECES['runaway-chest'] = dict(RunawayChest={}, Spill=dict(shadow=0), Sand=dict(shadow=0))
PIECES['dustin'] = dict(Dustin={})
PIECES['tank-hats'] = {'Hat_' + n: dict(root=f'Hat_{n}_Rig') for n in ('SunHat', 'IceCreamCone', 'MoonCheese', 'CowboyHat', 'Cactus', 'SharkFin', 'HardHat', 'ShowerCap', 'Crown')}
# The new cars' ghosts, in the same three patterns as the others
for n, file in dict(Lawnmower='lawnmower', BumperCar='bumper-car', SwanBoat='swan-boat', StretchLimo='stretch-limo', Dragster='dragster').items():
    PIECES[file + '-ghost'] = {'Ghost_' + n + p: dict(root='Ghost_' + n, spots=['Puff_Spot_' + n], paint=dict(M_Weapons6_Sheet_White='Sheet' + p) if p else {}) for p in ('', '_Roses', '_Picnic')}
# The two trucks' and the shopping cart's, all three in one file
PIECES['more-ghost-cars'] = {'Ghost_' + n + p: dict(root='Ghost_' + n, spots=['Puff_Spot_' + n], paint=dict(M_Weapons6_Sheet_White='Sheet' + p) if p else {}) for n in ('TowTruck', 'IceCreamTruck', 'ShoppingCart') for p in ('', '_Roses', '_Picnic')}
# The limo wears all three cloths at once, so they change places
PIECES['stretch-limo-ghost']['Ghost_StretchLimo_Roses']['paint'] = dict(M_Weapons6_Sheet_White='Sheet_Roses', M_Weapons6_Sheet_Roses='Sheet_Picnic', M_Weapons6_Sheet_Picnic='M_Weapons6_Sheet_White')
PIECES['stretch-limo-ghost']['Ghost_StretchLimo_Picnic']['paint'] = dict(M_Weapons6_Sheet_White='Sheet_Picnic', M_Weapons6_Sheet_Roses='M_Weapons6_Sheet_White', M_Weapons6_Sheet_Picnic='Sheet_Roses')
PIECES['red-carpet'] = dict(Carpet={}, CarpetBurrito={})
# Endless, the Popsicle reaction: the three flavours share their bones and the one clip, IcePopBits_Burst
PIECES['ice-pop'] = {'IcePopBits_' + n: dict(root='IcePopBits', only=['IcePopBits_' + n]) for n in ('Tropical', 'Melon', 'Lagoon')}
# Endless: the gold crown of a tower with two long paths. The game does the hovering itself, so the landing and the kicking legs are enough. The lighter ones stand still
# The roof tower's two youngest: Whistler's baby with his swimming ring, and Max Volume's, who throws nothing
PIECES['tower-baby-whistler'] = dict(Baby_Whistler=dict(root='Baby_Whistler_Rig', spots=['Shot_Spot_Whistler']), Shot_Whistler=dict(root='^Shot_Whistler', shadow=0))
PIECES['tower-baby-max'] = dict(Baby_Max=dict(root='Baby_Max_Rig', spots=['Shot_Spot_Max']))
# Whistler's baby brings the newer picture of the paint he shares with Glare's and Gurgle's: theirs, pixel by pixel, plus his quarter. So his file's picture wins
NEWER_PAINT = {'tower-baby-whistler': ['M_Babies_Paint']}
PIECES['gold-crown'] = dict(GoldCrown=dict(root='^GC_Crown', clips=['GC_Land', 'GC_Kick']), GoldCrown_NoLegs=dict(root='^GC_Crown', but=['GC_Leg'], clips=['GC_Land']), GoldCrown_Far=dict(root='^GC_Crown_LOD1', lod=1, clips=0, shadow=0), GoldCrown_Tiny=dict(root='^GC_Crown_LOD2', lod=2, clips=0, shadow=0))
for _distance in ('Far', 'Tiny'):
    _piece = 'GoldCrown_' + _distance
    PIECES['gold-crown'][_piece + 'NoLegs'] = dict(PIECES['gold-crown'][_piece], but=['GC_Leg'])
LOOPS = re.compile(LOOPS.pattern + r'|^GC_Kick$')
# Tank Topps's loose shirts. The ones on the enemies' skeletons are in bake_worn.py.
PIECES['shirt-roll'] = dict(Shirt_Roll=dict(root='X_Shirt_Roll'))
PIECES['team-shirts'] = dict(Shirt_Shrunk=dict(clips=0), Shirt_Boss=dict(clips=0))
# Clamantha's loose pieces, and Mr. Please, the loan shark, on his feet
PIECES['bank-loose'] = dict(Xp_Sack=dict(root='X_Sack', clips=0), Coupon=dict(root='X_Coupon', clips=0), Contract=dict(root='X_Contract', clips=0), Loan_Shark=dict(root='X_Shark', clips=['Shark_Walk', 'Shark_Bite']), Clam_Star=dict(root='CL_Star', clips=0))
# Sublet's loose pieces and his three flatmates, who share their bones and clips
PIECES['sublet-loose'] = dict(Sublet_Sign=dict(root='HC_Post'), Flowerpot=dict(root='P4_Pot_L'), Flowerpot_Broken=dict(root='P4_Pot_Broken'), Sublet_Mound=dict(root='M6_Mound'))
PIECES['flatmates'] = {'Flatmate_' + n: dict(root='Flatmate', only=['Flatmate_' + n]) for n in ('Teapot', 'Boot', 'Bucket')}
# Norbert's loose pieces. The buses play Drive, 4.8 m for each round
PIECES['norbert-loose'] = {n: {} for n in ('Sign_Ground', 'Sign_Ground_2', 'Sign_Ground_3', 'Guide_Umbrella', 'Bus', 'Bus_Double')}
# The six small surprises. One mesh each, in full: most of them stand there once
PIECES.update({'lunch-break': dict(LunchHorn={}), 'gull-heist': dict(Nest={}), 'mirage': dict(Mirage=dict(shadow=0)), 'mirage-dive': dict(DiveHeap=dict(root='DiveHeap_LOD0', shadow=0)),
               'safety-inspection': {n: dict(root=n + '_LOD0') for n in ('InspectionSign', 'HatCrate')},
               'plughole-burps': dict(**{n: dict(root=n + '_LOD0') for n in ('Piano', 'Fridge', 'TelephoneBox', 'LeftBoot', 'FishingRod', 'Sofa', 'WeedyChest')}, OldBathtub=dict(root='Bathtub_LOD0'), Burp_Shadow=dict(root='Shadow', shadow=0))})
# The small surprises of the five new maps, as their guides in art/small-surprises/new-maps say. Their GLB files lie next to the guides.
PIECES.update({'crater-mice': dict(CraterMouse={}, MouseBurrow=dict(root='MouseBurrow_LOD0', shadow=0)),
               'return-to-sender': dict(ReturnCow={}, ReturnSaucer=dict(root='ReturnSaucer_LOD0'), CowTarget=dict(root='CowTarget_LOD0', shadow=0)),
               'soup-to-go': dict(SoupSkier={}),
               'goose-control': dict(GooseMarshal={}, CardboardWings=dict(root='CardboardWings_LOD0', shadow=0)),
               'reserved': {'DeckRoll' + c: dict(root='DeckRoll' + c + '_LOD0') for c in ('Coral', 'Pool', 'Berry', 'Sun')},
               'abandon-pool': dict(PoolCaptain={}, PoolDuckling={}),
               'hot-buttered': dict(HotEar={}, ButterFlake=dict(root='ButterFlake_LOD0', shadow=0)),
               'boarding-denied': dict(CarryOnGate={}, **{'Jammed' + c: dict(root='Jammed' + c + '_LOD0') for c in ('Red', 'Blue', 'Gold')}),
               'mint-condition': dict(MintBox={}, MintPick=dict(root='MintPick_LOD0'), MintStrand=dict(root='MintStrand_LOD0', shadow=0)),
               'loose-change': dict(LiftSnag={})})
LOOPS = re.compile(LOOPS.pattern + r'|^Nest_Sway$|^Drive$|Chest_Sit|Chest_Run|Chest_Spilled|BooHoo$|NightShift|Coco_Fall|Headspin|Worm|Storm_Chase|Wool_Crackle|Dot_Jitter|WoolBall_Roll|LaserCat_')
ONCE.add('Kraken_WalkTheDog')

# Clips that lie in a file of their own, on the same skeleton. The lifeguard carries off the crowd carrier: art/big-enemy-moves/source/export.py writes both sides of it.
ALSO = {'lifeguard-muscle': ['carry-off-muscle']}


class Glb:
    def __init__(self, path):
        b = Path(path).read_bytes(); n = struct.unpack('<I', b[12:16])[0]
        self.j = json.loads(b[20:20 + n]); self.bin = b[28 + n:]; self.nodes = self.j['nodes']
        self.up = {c: i for i, x in enumerate(self.nodes) for c in x.get('children', [])}
        self.by = {x['name']: i for i, x in enumerate(self.nodes)}
        self.kept = {}

    def view(self, i):
        v = self.j['bufferViews'][i]; a = v.get('byteOffset', 0); return self.bin[a:a + v['byteLength']], v.get('byteStride')

    def get(self, i):
        if i in self.kept: return self.kept[i]
        a = self.j['accessors'][i]; raw, stride = self.view(a['bufferView']); t = np.dtype('<' + TYPES[a['componentType']]); w = WIDTH[a['type']]; o = a.get('byteOffset', 0)
        if stride and stride != t.itemsize * w: out = np.stack([np.frombuffer(raw, t, w, o + k * stride) for k in range(a['count'])])
        else: out = np.frombuffer(raw, t, a['count'] * w, o).reshape(a['count'], w)
        out = out / np.iinfo(t).max if a.get('normalized') else out
        self.kept[i] = out; return out

    def borrow(self, other):
        """The clips of another file with the same bones."""
        def mine(i): key = other, i; self.kept[key] = other.get(i); return key
        for a in other.j['animations']:
            chans = [dict(c, target=dict(c['target'], node=self.by[other.nodes[c['target']['node']]['name']])) for c in a['channels'] if other.nodes[c['target']['node']]['name'] in self.by]
            self.j['animations'].append(dict(name=a['name'], channels=chans, samplers=[dict(s, input=mine(s['input']), output=mine(s['output'])) for s in a['samplers']]))

    def below(self, i):
        out = [i]
        for c in self.nodes[i].get('children', []): out += self.below(c)
        return out


def quat(q):
    x, y, z, w = np.moveaxis(q, -1, 0)
    return np.stack([np.stack([1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)], -1), np.stack([2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)], -1),
                     np.stack([2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)], -1)], -2)


def to_quat(m):
    """Rotation matrix to x, y, z, w."""
    u, _, v = np.linalg.svd(m); r = u @ v
    if np.linalg.det(r) < 0: r = -r
    k = np.array([[r[0, 0] - r[1, 1] - r[2, 2], 0, 0, 0], [r[1, 0] + r[0, 1], r[1, 1] - r[0, 0] - r[2, 2], 0, 0], [r[2, 0] + r[0, 2], r[2, 1] + r[1, 2], r[2, 2] - r[0, 0] - r[1, 1], 0], [r[2, 1] - r[1, 2], r[0, 2] - r[2, 0], r[1, 0] - r[0, 1], r[0, 0] + r[1, 1] + r[2, 2]]]) / 3
    w, e = np.linalg.eigh(k); q = e[:, np.argmax(w)]; return q if q[3] >= 0 else -q


def sample(times, values, at, turn, step):
    times = times[:, 0]; k = np.clip(np.searchsorted(times, at + 1e-6, 'right') - 1, 0, len(times) - 1); n = np.minimum(k + 1, len(times) - 1)
    f = np.where(n > k, (at - times[k]) / np.maximum(times[n] - times[k], 1e-9), 0)[:, None].clip(0, 1); a, b = values[k], values[n]
    if step: return a
    if turn:
        b = np.where((a * b).sum(1, keepdims=True) < 0, -b, b); v = a + (b - a) * f; return v / np.linalg.norm(v, axis=1, keepdims=True)
    return a + (b - a) * f


class Clip:
    """Places of all nodes, relative to one of them, for every frame of one clip. Without a clip: at rest, one frame."""
    def __init__(self, g, anim, frame):
        self.g, self.frame, self.made, self.ch = g, frame, {}, {}
        if anim:
            for c in anim['channels']:
                if c['target']['path'] != 'weights': self.ch[c['target']['node'], c['target']['path']] = anim['samplers'][c['sampler']]
    def span(self, nodes):
        s = [self.g.get(v['input']) for (n, _), v in self.ch.items() if n in nodes]
        self.first = min((x.min() for x in s), default=0); last = max((x.max() for x in s), default=0)
        self.n = int(round((last - self.first) * FPS)) + 1; self.at = self.first + np.arange(self.n) / FPS
        return self.n
    def place(self, i):
        """In the space of the frame node. None stands for the scene."""
        if i == self.frame or i is None: return np.tile(np.eye(4), (self.n, 1, 1))
        if i in self.made: return self.made[i]
        x = self.g.nodes[i]; m = np.tile(np.eye(4), (self.n, 1, 1))
        if 'matrix' in x: m[:] = np.array(x['matrix']).reshape(4, 4).T
        else:
            val = {}
            for path, base in (('translation', [0, 0, 0]), ('rotation', [0, 0, 0, 1]), ('scale', [1, 1, 1])):
                s = self.ch.get((i, path)); val[path] = sample(self.g.get(s['input']), self.g.get(s['output']).astype(float), self.at, path == 'rotation', s.get('interpolation') == 'STEP') if s else np.tile(np.array(x.get(path, base), float), (self.n, 1))
            m[:, :3, :3] = quat(val['rotation']) * val['scale'][:, None, :]; m[:, :3, 3] = val['translation']
        self.made[i] = self.place(self.g.up.get(i)) @ m
        return self.made[i]


def bake(g, name, spec):
    root = spec.get('root', name); own = root.startswith('^'); top = g.by.get(root.lstrip('^'))
    if top is None: raise SystemExit(f'{name}: no node {root}. There are: {sorted(g.by)}')
    frame = g.up.get(top) if own else top
    inside = g.below(top); lod = spec.get('lod')
    meshes = [i for i in inside if 'mesh' in g.nodes[i]]
    if lod and any(f'_LOD{lod}' in g.nodes[i]['name'] for i in meshes): meshes = [i for i in meshes if f'_LOD{lod}' in g.nodes[i]['name']]
    else: meshes = [i for i in meshes if '_LOD' not in g.nodes[i]['name'] or '_LOD0' in g.nodes[i]['name']]
    if 'only' in spec: meshes = [i for i in meshes if g.nodes[i]['name'].startswith(tuple(spec['only']))]
    if 'but' in spec: meshes = [i for i in meshes if not g.nodes[i]['name'].startswith(tuple(spec['but']))]
    if not meshes: raise SystemExit(f'{name}: no meshes below {root}: {[g.nodes[i]["name"] for i in inside]}')
    spots = {s: g.by[s] for s in spec.get('spots', ())}

    # Everything a mesh depends on: its own object, or the bones that move it, and their parents
    def line(i):
        out = []
        while i is not None and i != frame: out.append(i); i = g.up.get(i)
        return out
    needs = set()
    for i in meshes:
        for k in (g.j['skins'][g.nodes[i]['skin']]['joints'] if 'skin' in g.nodes[i] else [i]): needs |= set(line(k))
    for i in spots.values(): needs |= set(line(i))
    anims = [] if spec.get('clips') == 0 else [a for a in g.j.get('animations', []) if (not spec.get('clips') or a['name'].split('|')[-1].strip() in spec['clips']) and any(c['target'].get('node') in needs and c['target']['path'] != 'weights' for c in a['channels']) and a['name'].startswith(spec.get('only_clips', ''))]
    anims.sort(key=lambda a: a['name'])
    clips = []
    for a in anims or [None]:
        c = Clip(g, a, frame); c.span(needs); clips.append((slug(a['name'].split('|')[-1].strip()) if a else 'Still', c))
    moving = {n for _, c in clips for (n, _) in c.ch}

    # Skinned meshes stand where the whole file is laid out for looking at it. Bring them back to their own origin, or Unreal would think they are metres away.
    stand = Clip(g, None, None); stand.span(set()); home = np.linalg.inv(stand.place(frame)[0]); away = np.linalg.inv(home)
    bones, prims = [], {}  # bones: (node, bind matrix)
    known = {}
    def bone(key, node, bind):
        if key not in known: known[key] = len(bones); bones.append((node, bind))
        return known[key]
    for i in meshes:
        x = g.nodes[i]; skin = g.j['skins'][x['skin']] if 'skin' in x else None
        still = skin is None and not (set(line(i)) & moving)
        rest = clips[0][1].place(i)[0] if skin is None else None
        for p in g.j['meshes'][x['mesh']]['primitives']:
            a = p['attributes']; v = g.get(a['POSITION']).astype(float); nrm = g.get(a['NORMAL']).astype(float); uv = g.get(a['TEXCOORD_0']).astype(float) if 'TEXCOORD_0' in a else np.zeros((len(v), 2))
            if skin:
                inv = g.get(skin['inverseBindMatrices']).reshape(-1, 4, 4).transpose(0, 2, 1); j, w = g.get(a['JOINTS_0']).astype(int), g.get(a['WEIGHTS_0']).astype(float)
                k = np.argsort(-w, 1)[:, :3]; j, w = np.take_along_axis(j, k, 1), np.take_along_axis(w, k, 1); w /= np.maximum(w.sum(1, keepdims=True), 1e-9)
                j = np.where(w > 1e-4, j, j[:, :1])
                gone = np.isin(j[:, 0], [q for q, n in enumerate(skin['joints']) if g.nodes[n]['name'] in spec.get('hide', ())])
                table = {q: bone((x['skin'], q), skin['joints'][q], inv[q] @ away) for q in np.unique(j)}
                j = np.vectorize(table.get)(j); v = v @ home[:3, :3].T + home[:3, 3]; nrm = nrm @ away[:3, :3]
            else:
                # Stands in its first pose in the file, so its size is right. A part that starts hidden keeps its own space.
                m = rest if still or abs(np.linalg.det(rest[:3, :3])) > 1e-5 else np.eye(4)
                v = v @ m[:3, :3].T + m[:3, 3]; nrm = nrm @ np.linalg.inv(m[:3, :3]); nrm /= np.maximum(np.linalg.norm(nrm, axis=1, keepdims=True), 1e-9)
                b = bone('still', None, np.eye(4)) if still else bone(('node', i), i, np.linalg.inv(m))
                j, w = np.full((len(v), 3), b), np.tile([1., 0, 0], (len(v), 1))
            mat = slug(g.j['materials'][p['material']]['name']) if 'material' in p else 'None'
            mat = spec.get('paint', {}).get(mat, mat)
            t = g.get(p['indices']).reshape(-1, 3).astype(int)
            if skin is None and np.linalg.det(m[:3, :3]) < 0: t = t[:, ::-1]
            if skin: t = t[~gone[t].all(1)]
            slot = prims.setdefault(mat, dict(at={}, tris=[], n=0))
            for key, val in dict(POSITION=v, NORMAL=nrm, TEXCOORD_0=uv, TEXCOORD_1=j[:, :2], TEXCOORD_2=w[:, :2], TEXCOORD_3=np.stack([j[:, 2], w[:, 2]], 1)).items(): slot['at'].setdefault(key, []).append(np.asarray(val, np.float32))
            slot['tris'].append(t + slot['n']); slot['n'] += len(v)
    rows, table, places = [], {}, {s: {} for s in spots}
    for label, c in clips:
        m = np.stack([(np.tile(np.eye(4), (c.n, 1, 1)) if n is None else c.place(n)) @ bind for n, bind in bones], 1)
        out = np.zeros((c.n, len(bones), 3, 4)); out[..., :3] = P3 @ m[..., :3, :3] @ P3; out[..., 3] = m[..., :3, 3] @ P3
        table[label] = [sum(len(r) for r in rows), c.n, FPS, bool(LOOPS.search(label)) and label not in ONCE and c.n > 1]; rows.append(out)
        for s, i in spots.items():
            f = c.place(i); r = P3 @ f[:, :3, :3] @ P3; t = f[:, :3, 3] @ P3 * 100
            places[s][label] = [round(float(v), 3) for k in range(c.n) for v in (*t[k], *to_quat(r[k]))]
    size = max(np.abs(np.concatenate(p['at']['POSITION'])).max() for p in prims.values())
    return prims, np.concatenate(rows), table, places, float(size)


# Slip and slide, Flamingo blender and Crab bombers. The ice is a tile and its rounded end, and in some tiles somebody is frozen in. The tutu and the kart follow the surfer's own clips.
PIECES.update({
    'slip-and-slide': dict(CoffinBob=dict(lod=1, spots=['seat_1', 'seat_2', 'seat_3']), IceRun=dict(only=['IceRun_Mesh', 'IceRun_LOD1'], lod=1, shadow=0), IceRun_Guest=dict(root='IceRun', only=['IceRun_Frozen'], lod=1, shadow=0), IceRun_End=dict(lod=1, shadow=0),
                           JudgeDesk=dict(lod=1, but=['JudgeDesk_HitchArms'], spots=['Lotion_Spot', 'Sneeze_Spot']), JudgeDesk_HitchArms=dict(root='JudgeDesk', only=['JudgeDesk_HitchArms'], clips=0)),
    'flamingo-blender': dict(SawBallerina=dict(lod=1), MusicBlender=dict(lod=1, but=['MusicBlender_HitchArms']), MusicBlender_HitchArms=dict(root='MusicBlender', only=['MusicBlender_HitchArms'], clips=0)),
    'crab-bombers': dict(CrabBomber=dict(lod=1, but=['CrabBomber_Tips'], spots=['load']), CrabBomber_Tips=dict(root='CrabBomber', only=['CrabBomber_Tips'], lod=1, shadow=0), CrabBomb=dict(lod=1),
                         CrabTower=dict(lod=1, but=['CrabTower_HitchArms']), CrabTower_HitchArms=dict(root='CrabTower', only=['CrabTower_HitchArms'], clips=0)),
    'smoothie': dict(SmoothieJug=dict(lod=1), SmoothieBlob=dict(lod=1, shadow=0), SmoothieSplash=dict(lod=1, shadow=0), SmoothiePuddle=dict(lod=1, shadow=0), SmoothieHat=dict(lod=1)),
    'surfer-ballet': dict(Tutu=dict(root='surfer', only=['Extra_Tutu'], lod=1, shadow=0)),
    'surfer-crab': dict(KartKit=dict(root='surfer', only=['Extra_KartKit'], lod=1)),
    # A kart for everybody who hasn't got the crowd's body, on a skeleton of its own, and the parts that make a racing car of a boss
    'enemy-karts': dict(**{'Kart_' + n.title().replace('-', ''): dict(root='KartRig_' + n, lod=1) for n in ('tower-breaker', 'car-hunter', 'kite-surfer', 'small-surfer', 'crowd-carrier')},
                        **{'BossKart_' + n: dict(root=f'BossKart_{n}_LOD1', lod=1, clips=0) for n in ('Wheel_FL', 'Wheel_FR', 'Wheel_RL', 'Wheel_RR', 'Wing')}),
})
LOOPS = re.compile(LOOPS.pattern + r'|Pirouette|Curtsy|_Blend$|Bob_Ride|Bomb_Fall|Bomb_Hang|Judges_Score|Surfer_Kart|Surfer_PitStop|^Kart')

# The three steady weapons. Each draws its part on the car itself, because the top turns to the closest surfer, so nothing here has a name from steady-weapons/places.json.
PIECES.update({
    'popcorn-cannon': dict(Popcorn_Cart=dict(clips=0), Popcorn_Cob={}, Movie_Cart=dict(clips=0), Movie_Cob={}, Kernel=dict(shadow=0), Pop_Burst=dict(lod=1, shadow=0), Movie_Tub={}),
    'squirt-gun': dict(Squirt_Stand=dict(clips=0), Squirt_Gun={}, Squirt_Fish={}, Squirt_Water=dict(shadow=0), Drill_Stand=dict(clips=0), Drill_Gun={}, Drill_Fish={}, Water_Jet=dict(shadow=0), Jet_Splash=dict(lod=1, shadow=0)),
    'flip-flop-launcher': dict(Shoe_Box=dict(clips=0), Centipede={}, Mates_Box=dict(clips=0), Mates_Centipede={}, **{f'FlipFlop_{i}': dict(clips=0) for i in (1, 2, 3, 4)}, Slap_Star=dict(shadow=0), Sole_Mates={}),
    # The two merges made of them. They use the popcorn, the water and the fish chief from above as well.
    'drive-in': dict(Drive_Cart=dict(clips=0), Drive_Crew={}, Corn_Flop_1=dict(clips=0), Corn_Flop_2=dict(clips=0), Drive_Screen={}),
    'fire-brigade': dict(Brigade_Engine=dict(clips=0), Brigade_Gun={}, Brigade_Flame={}, Fire_Jet=dict(shadow=0), Steam_Burst=dict(lod=1, shadow=0), Brigade_Bucket={}),
})
LOOPS = re.compile(LOOPS.pattern + r'|^(Movie)?Cob_Fire$|^(Gun|Drill|Fish|Chief)_Fire$|^(Fish|Chief)_Panic$|^(Jet|Fire)_Run$|^(Brigade|Spark)_Fire$|^Bucket_Fly$')

# What two bosses' moves show besides themselves. BossMoves.cpp repeats Fin_Run, Wake and Roll by itself.
PIECES.update({'shark-fin': dict(SharkFin={}), 'sand-bulge': dict(SandBulge=dict(shadow=0)), 'sand-wake': dict(SandWake=dict(shadow=0)), 'kings-wave': dict(KingsWave=dict(root='KW_Rig'))})
# Big Phony's handbags and Nana's false teeth. Each bag's _Stuff only shows during its _Burst clip.
PIECES['nanas-handbag'] = {
    **{b: dict(but=[b + '_Stuff'], lod=1) for b in ('HandbagBig', 'HandbagSmall', 'Purse')},
    **{b + '_Stuff': dict(root=b, only=[b + '_Stuff'], clips=[b + '_Burst'], lod=1, shadow=0) for b in ('HandbagBig', 'HandbagSmall', 'Purse')},
    'Teeth': dict(lod=1),
}
LOOPS = re.compile(LOOPS.pattern + r'|_Held$|_Tug$|^Teeth_Chatter$')

def exr(path, rgba):
    """A plain uncompressed half-float EXR."""
    h, w, _ = rgba.shape; half = rgba.astype('<f2')
    attr = lambda n, t, d: n.encode() + b'\0' + t.encode() + b'\0' + struct.pack('<i', len(d)) + d
    chans = b''.join(c.encode() + b'\0' + struct.pack('<iBBBBii', 1, 0, 0, 0, 0, 1, 1) for c in 'ABGR') + b'\0'
    box = struct.pack('<4i', 0, 0, w - 1, h - 1)
    head = struct.pack('<ii', 20000630, 2) + attr('channels', 'chlist', chans) + attr('compression', 'compression', b'\0') + attr('dataWindow', 'box2i', box) + attr('displayWindow', 'box2i', box) \
        + attr('lineOrder', 'lineOrder', b'\0') + attr('pixelAspectRatio', 'float', struct.pack('<f', 1)) + attr('screenWindowCenter', 'v2f', struct.pack('<2f', 0, 0)) + attr('screenWindowWidth', 'float', struct.pack('<f', 1)) + b'\0'
    size = w * 8; at = len(head) + 8 * h
    with open(path, 'wb') as f:
        f.write(head); f.write(b''.join(struct.pack('<Q', at + y * (size + 8)) for y in range(h)))
        for y in range(h): f.write(struct.pack('<ii', y, size) + half[y][:, [3, 2, 1, 0]].T.tobytes())


def pack(blocks, before, tall=8000):
    """Finds a place for the movements of every piece: its first row and its first bone. The same movements lie in the picture only once.
    A mesh knows its first bone. So every piece stays in the column it had before, or one new weapon would change hundreds of old meshes, and Unreal would import them all again."""
    known, where, had = {}, {}, before.get('pieces', {}); columns = [[x, w, 0] for x, w in before.get('columns', [])]  # first bone, width, rows in use
    for name, m in sorted(blocks.items(), key=lambda b: (b[0] not in had, -b[1].shape[1], -len(b[1]), b[0])):
        key = m.shape, hashlib.sha1(np.ascontiguousarray(m)).digest()
        if len(m) > tall: raise SystemExit(f'{name}: {len(m)} frames are too many for one picture')
        fits = [c for c in columns if c[1] >= m.shape[1] and c[2] + len(m) <= tall]; own = [c for c in fits if c[0] == had.get(name)]
        if key in known and (known[key][1] == had.get(name) or not own): where[name] = known[key]; continue
        if not fits: fits = [[sum(c[1] for c in columns), m.shape[1], 0]]; columns += fits
        c = (own or fits)[0]; where[name] = c[2], c[0]; known.setdefault(key, where[name]); c[2] += len(m)
    sheet = np.zeros((max(c[2] for c in columns), sum(c[1] for c in columns) * 3, 4))
    for name, m in blocks.items(): y, x = where[name]; sheet[y:y + len(m), x * 3:(x + m.shape[1]) * 3] = m.reshape(len(m), -1, 4)
    return where, sheet, dict(columns=[c[:2] for c in columns], pieces={n: x for n, (y, x) in sorted(where.items())})


def save(path, prims):
    views, acc, data, out, mats = [], [], b'', [], []
    def add(a, kind, target):
        nonlocal data
        raw = a.tobytes(); data += b'\0' * (-len(data) % 4); views.append(dict(buffer=0, byteOffset=len(data), byteLength=len(raw), target=target)); data += raw
        e = dict(bufferView=len(views) - 1, componentType=5126 if a.dtype == np.float32 else 5125, count=a.size if kind == 'SCALAR' else len(a), type=kind)
        if kind == 'VEC3': e.update(min=a.min(0).tolist(), max=a.max(0).tolist())
        acc.append(e); return len(acc) - 1
    for name, p in prims.items():
        at = {k: add(np.ascontiguousarray(np.concatenate(v), np.float32), 'VEC3' if v[0].shape[1] == 3 else 'VEC2', 34962) for k, v in p['at'].items()}
        mats.append(dict(name=name)); out.append(dict(attributes=at, indices=add(np.concatenate(p['tris']).astype(np.uint32).ravel(), 'SCALAR', 34963), material=len(mats) - 1))
    data += b'\0' * (-len(data) % 4); n = os.path.basename(path)[:-4]
    j = dict(asset=dict(version='2.0'), scene=0, scenes=[dict(nodes=[0])], nodes=[dict(mesh=0, name=n)], materials=mats, meshes=[dict(name=n, primitives=out)], accessors=acc, bufferViews=views, buffers=[dict(byteLength=len(data))])
    t = json.dumps(j, separators=(',', ':')).encode(); t += b' ' * (-len(t) % 4)
    Path(path).write_bytes(struct.pack('<4sII', b'glTF', 2, 28 + len(t) + len(data)) + struct.pack('<I4s', len(t), b'JSON') + t + struct.pack('<I4s', len(data), b'BIN\0') + data)


def materials(g, used, out, pictures, notes):
    """What Unreal needs to rebuild each material. Pictures that several files share are written once."""
    def picture(ref, keep):
        if not ref: return None
        img = g.j['images'][g.j['textures'][ref['index']]['source']]; raw = g.view(img['bufferView'])[0]; h = hashlib.sha1(raw).hexdigest()
        if h not in pictures:
            name = slug(img.get('name', 'picture')); name += '_' + h[:4] if name in pictures.values() else ''
            pictures[h] = name; Path(out, name + ('.jpg' if raw[:2] == b'\xff\xd8' else '.png')).write_bytes(raw)
        return pictures[h]
    for m in g.j.get('materials', []):
        name = slug(m['name'])
        if name not in used or name in notes: continue
        pbr = m.get('pbrMetallicRoughness', {}); d = dict(color=pbr.get('baseColorFactor', [1, 1, 1, 1]), rough=pbr.get('roughnessFactor', 1), metal=pbr.get('metallicFactor', 1), glow=max(m.get('emissiveFactor', [0])) * m.get('extensions', {}).get('KHR_materials_emissive_strength', {}).get('emissiveStrength', 1),
                                                          glow_color=m.get('emissiveFactor', [0, 0, 0]), see=m.get('alphaMode') == 'BLEND')
        for key, ref in (('base', pbr.get('baseColorTexture')), ('orm', pbr.get('metallicRoughnessTexture')), ('glow_map', m.get('emissiveTexture'))):
            if ref: d[key] = picture(ref, key)
        notes[name] = d


def bake_folder(src, out, before):
    kept = os.path.join(out, 'columns.json')
    os.makedirs(os.path.join(out, 'pictures')); os.makedirs(os.path.join(out, 'pieces'))
    pieces, frames, pictures, notes, shapes = {}, {}, {}, {}, {}
    # Neither Windows nor Unreal cares about capital letters, so BathTub and Bathtub would be one file, and the last one wins.
    names = [n for list_ in PIECES.values() for n in list_]; twice = sorted(n for n in set(names) if [x.lower() for x in names].count(n.lower()) > 1)
    if twice: raise SystemExit('two pieces with the same name: ' + ', '.join(twice))
    for file, list_ in PIECES.items():
        path = os.path.join(src, file + '.glb')
        if not os.path.exists(path): print('missing', file); continue
        g = Glb(path); used = set()
        for more in ALSO.get(file, ()):
            if os.path.exists(os.path.join(src, more + '.glb')): g.borrow(Glb(os.path.join(src, more + '.glb')))
            else: print('missing', more)
        for name, spec in list_.items():
            prims, m, clips, places, size = finds_pieces.bake_cut(bake, g, name, spec)
            shapes[name] = prims; used |= set(prims)
            pieces[name] = dict(mesh=f'/Game/Art/Props/{name}.{name}', shadow=bool(spec.get('shadow', 1)), first=next((c for c in clips if LOOPS.search(c) and c not in ONCE), next(iter(clips))), clips=clips, spots=places)
            frames[name] = m
            print(f'{name:18} {sum(sum(len(t) for t in p["tris"]) for p in prims.values()):6} triangles {m.shape[1]:3} bones {size:5.1f} m  {" ".join(f"{k}:{v[1]}{"~" if v[3] else ""}" for k, v in clips.items())}  {"/".join(prims)}')
        for n in NEWER_PAINT.get(file, ()): notes.pop(n, None)
        materials(g, used, os.path.join(out, 'pictures'), pictures, notes)
        if file == 'tower-baby-whistler' and 'M_Babies_Paint' in used:
            # The bright part of Glare's bulb still needs the same atlas for join_paints.
            for other in ('M_Babies_Glow', 'M_Babies_Hot'):
                if other in notes:
                    for key in ('base', 'orm'):
                        if key in notes['M_Babies_Paint']: notes[other][key] = notes['M_Babies_Paint'][key]
        # The same material with another picture, for the ghosts' other two sheets. The small ghosts' sheets are all in their file already.
        for spec in list_.values():
            for old, new in spec.get('paint', {}).items():
                if new in notes: continue
                notes[new] = dict(notes[old], base=new); shutil.copy(os.path.join(MAPS, new + '.png'), os.path.join(out, 'pictures'))
    where, sheet, columns = pack(frames, before)
    for name, prims in shapes.items():
        y, x = where[name]
        for c in pieces[name]['clips'].values(): c[0] += y
        for p in prims.values():
            for v in p['at']['TEXCOORD_1']: v += x
            for v in p['at']['TEXCOORD_3']: v[:, 0] += x
        save(os.path.join(out, 'pieces', name + '.glb'), prims)
    exr(os.path.join(out, 'props.exr'), sheet)
    with open(kept, 'w') as f: json.dump(columns, f, indent=0)
    with open(os.path.join(out, 'props.json'), 'w') as f: json.dump(dict(pieces=pieces), f, separators=(',', ':'))
    with open(os.path.join(out, 'materials.json'), 'w') as f: json.dump(notes, f, indent=1)
    join_paints.folder(out)
    print('props.exr', sheet.shape[1], 'x', sheet.shape[0], 'largest move', round(float(np.abs(sheet[..., 3]).max()), 1), 'm,', len(pictures), 'pictures')


def main(src, out):
    if not os.path.isdir(MAPS):
        raise SystemExit(f'Missing weapon maps: {MAPS}')
    out = Path(out).absolute()
    if out.is_symlink() or (out.exists() and not out.is_dir()):
        raise SystemExit('Expected a bake directory.')
    for inputs in (Path(src).resolve(), Path(MAPS).resolve()):
        if out.resolve() in (inputs, *inputs.parents):
            raise SystemExit('The bake folder cannot contain the inputs.')
    before = {}
    kept = out / 'columns.json'
    if kept.exists():
        with kept.open() as f: before = json.load(f)

    # Keep both renames on the same volume. Even the last join can fail, so finish it first.
    out.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=out.parent, prefix='.bake-') as stage:
        bake_folder(src, stage, before)
        if not out.exists():
            os.replace(stage, out)
            return
        # Windows cannot replace a nonempty directory in one call. Keep the backup
        # outside the temporary directory so even a failed rollback leaves it intact.
        backup = stage + '.old'
        os.replace(out, backup)
        try:
            os.replace(stage, out)
        except BaseException:
            os.replace(backup, out)
            raise
        shutil.rmtree(backup)


if __name__ == '__main__':
    main(*sys.argv[1:3])
