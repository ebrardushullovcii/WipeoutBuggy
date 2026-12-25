# Small at first, chaos at the end

What weapons do so that the first minutes of a round are calm, the end is wild, and the driver still sees the road and the bosses.

The owner, on 24 December 2026: at the start you should see every single shot and where it hits, as in Vampire Survivors, and by the end you destroy everything and can hardly tell who the enemies are. Six weapons at level 1 or 2 were too much, and too close to six finished ones, so the end couldn't shine. How that's done here, and the numbers, are agents' choices. **Nobody has tried it in the game yet.** Damage, reach and how often weapons shoot are the same as before.

![Six weapons and the shark pack at level 1, 3 and 5, then six weapons at level 1 on 23 December and now, and as mini evolutions, all from the running game](calm-view/levels.jpg)

*From the running game on a computer without a graphics card. The black road and sky are its fault.*

## What happens

1. **Every weapon starts small.** At level 1 the big ones look 55% as big as their `Size` in [weapon_levels.csv](../data/weapon_levels.csv), and at level 5 all of it. What comes and goes, like coconuts and boomerangs, shrinks less. Mini evolutions and merges keep their full size.
2. **And plain.** At level 1 a hit makes 12% of its show, at level 5 115%, and mini evolutions and merges 150%. That goes for splashes, foam, trails, sparks, beams and shaking. Little jokes that lie around afterwards, like coconut halves, come with level 3. The foam when a surfer falls over grows too, with the round instead of a weapon.
3. **The hit stays clear.** The ring that shows how far a hit goes keeps its width at every level. At first it's a fine line, later it's filled in.
4. **All weapons share one budget.** They may take 5% of the picture together at the start of a round, 12% in the middle and 60% at the end. If it's more, the biggest one gets see-through first, so small shots always stay clear. In front of the road ahead it's 10%, 20% and 55%. The limits grow a little with every wave. Endless mode counts as the end.
5. **Nothing hides a boss, or your car.** Whatever is between the camera and a boss nearly disappears, and in front of your car it gets see-through.
6. **When the round is over, the weapons leave the picture,** so nobody jumps around on the boss you've just beaten.
7. **They keep out of the way,** as before: ducks circle above the car and dive to attack, sharks swim beside it, the flamingo rises when it passes in front, seagulls circle higher, and the octopus keeps its waiting arms at the sides and behind.
8. **Dustin stays low.** When he's full on the roof, his belly never gets between the camera and the road 12 m ahead, he only gets wider.

"The road ahead" is a strip 6 m wide, from 6 to 40 m in front of the car, along the way it's turning into.

## Measured

Twenty seconds in the game itself for each line, in a crowd of 90, without pictures: Unreal adds up how much of the picture every model, disc and wave takes, see-through things only by as much as they hide.

Six weapons at once, the average of three different sets:

| | Picture before | Picture now | Road ahead before | Road ahead now |
|---|---:|---:|---:|---:|
| Level 1 | 17% | 4.9% | 23% | 3.9% |
| Level 2 | 28% | 7.1% | 28% | 4.6% |
| Level 3 | 33% | 13% | 31% | 9.7% |
| Level 5 | 63% | 46% | 59% | 32% |
| Mini evolutions | 86% | 48% | 76% | 39% |

So from level 1 to 5 the picture gets **9 times** as full. Before, it was 4 times.

Each weapon alone, share of the picture:

| | Level 1 before | Level 1 now | Level 3 now | Level 5 now | Mini evolution now |
|---|---:|---:|---:|---:|---:|
| Sunscreen slick | 15% | 4.7% | 10% | 34% | 34% |
| Frost exhaust | 12% | 3.8% | 12% | 25% | 39% |
| Disco ball | 10% | 3.1% | 8.4% | 34% | 8.9% |
| Loud speakers | 8.1% | 1.5% | 4.4% | 16% | 8.7% |
| Fire trail | 6.4% | 2.0% | 5.9% | 18% | 6.9% |
| Lightning link | 5.7% | 2.8% | 8.4% | 23% | 9.9% |
| Bubble blower | 4.8% | 1.0% | 2.5% | 8.4% | 11% |
| Shark pack | 4.0% | 1.4% | 6.3% | 27% | 9.2% |
| Giant octopus | 3.7% | 1.3% | 4.0% | 22% | 12% |
| Inflatable flamingo | 2.4% | 1.6% | 2.8% | 3.2% | 5.9% |
| Tornado drift | 2.1% | 0.8% | 4.4% | 8.7% | 9.8% |
| Seagull swarm | 1.9% | 1.1% | 4.7% | 12% | 12% |
| Meteor landing | 1.6% | 0.9% | 1.6% | 2.9% | 5.5% |
| Saw wheels | 1.4% | 1.0% | 2.2% | 3.0% | 5.1% |
| Rubber duck army | 1.2% | 0.5% | 1.6% | 4.4% | 10% |
| Laser headlights | 1.2% | 0.5% | 1.2% | 5.1% | 7.7% |
| Black hole drain | 1.2% | 0.6% | 0.2% | 8.2% | 9.9% |
| Popcorn cannon | 0.9% | 0.7% | 1.5% | 2.8% | 4.2% |
| Beach ball | 0.8% | 0.4% | 1.4% | 7.0% | 3.5% |
| Squirt gun | 0.8% | 0.7% | 1.1% | 3.0% | 4.1% |
| Crab crew | 0.7% | 0.4% | 2.0% | 10% | 1.6% |
| Flip-flop launcher | 0.7% | 0.6% | 1.7% | 4.3% | 5.2% |
| Harpoon chain | 0.6% | 0.4% | 1.0% | 3.4% | 7.9% |
| Roof tower | 0.4% | 0.4% | 0.7% | 3.2% | 2.0% |
| Personal wave | 0.3% | 0.2% | 1.2% | 3.0% | 15% |
| UFO | 0.3% | 0.1% | 1.2% | 3.4% | 5.3% |
| Ghost cars | 0.3% | 0.2% | 0.7% | 1.9% | 2.7% |
| Boomerang surfboard | 0.2% | 0.1% | 0.8% | 5.1% | 4.6% |
| Coconut mortar | 0.2% | 0.5% | 0.3% | 1.9% | 11% |
| Whale drop | 0.0% | 0.0% | 0.1% | 0.2% | 2.8% |

- Some mini evolutions take less room than level 5, like the crabs, the beach ball and the roof tower. They keep the size they were made with. If one should be bigger, raise its `Size` at level 5. Only the evolved beach ball also hits further then.
- **Damage is the same,** within luck. Old looks against new: 5066 and 5058 for the personal wave, 4676 and 4770 for the flamingo, at level 3 in 30 drives each. With the balance of 24 December, three sets of six weapons at level 1 in 14 drives each: 3384 and 3171, 3125 and 2909, 1570 and 1636. Single drives differ by 20% and more, so repeat them before you compare.
- At level 5 a few weapons take less of the picture than on 23 December, because things right in front of the camera, the car, a boss or the road fade. The disco ball's giant dancer was one of them.

## What gets hit is what you see hit

Weapons start small, but their reach stays as the balance needs it. So whatever looks smaller than it hits shows its real reach in a quiet way:

| Weapon | Hits that nothing of it touched, at level 1 | Now | How it shows |
|---|---:|---:|---|
| Personal wave | 21%, up to 1.3 m away | 4% | Two lower waves run along on either side, so the wave is as wide as its hits |
| Boomerang | 17%, up to 0.8 m away | 0% | A faint line on the ground runs along below it |
| Tornado | 13%, up to 0.9 m away | 0% | The same line around it |
| Flamingo | He flies 5 m up in front of the car and still hits people on the ground | | The same line on the ground below him, at every level |
| Shark | None, the splash is as wide as the bite | | A short ring where a small one bites |

"Up to" is where nine out of ten hits are closer. All other weapons were fine: at least 94% of their hits at level 1 touch something of them, and at level 3 at least 98%. The disco ball is left out, because its guests dance on where they are while the car drives away.

The line is `ViewReachMark` in [rules.csv](../data/rules.csv), from 0 to 1. With 0.2 its edge covers 40% of what's below it and its inside 8%.

Rings of towers and bosses wider than 12 m, like those of Bad Hair Day and Wacky Walter, are only a line too, so they don't hide the road.

## Strong colours in a big fight

Ten minutes of film from the last waves showed two things: everything turned pale, and arms that nobody could make out stood beside the car nearly all the time.

- **White only blinks.** Every hit turned a surfer white for a moment. With six finished weapons the next hit came before the white was gone, so with six merged ones a fifth of the crowd stayed white, and up to a third in thick crowds. Now a surfer keeps their own colours for 0.6 seconds after each flash, flashes half as white if the next hit follows right away, and everybody flashes less when more than ten do at once.
- **Ice only tints.** A frozen surfer gets half as much ice blue as before, and one who's only slow from the cold gets less than half. That they're frozen shows because they stand still.
- **Foam doesn't pile up.** Up to 12 splashes and puffs of foam in a second stay as big as they are. With more of them each one gets smaller. When many rings lie on top of each other, only their lines stay clear.
- **The water hands of the personal wave's mini evolution only come up to grab.** Then they are clear, solid water. They used to wait beside the car the whole time, and because they stood around it, the fading turned them into columns of dots.
- **The octopus lowers his arms** until somebody comes within 4 m of his reach. That goes for his mini evolution, who keeps two arms ready to juggle, and for his waiting arms before that. The two juggling arms aren't dotted any more either. An arm also gets thicker with its length only up to 9 m. At its full 18 m it was twice as thick, and a swat past the camera lay across the picture like a pink road. **Octopus arms get thicker with their length only up to** on the same F1 page sets it, and 18 is how it was.
- **What has faded disappears right in front of the camera.** It used to leave a curtain of dots there. Weapons that are still clear stay, however close they are.

![Four pictures of a fight with four merged weapons and two mini evolutions, above before and below now](calm-view/strong-colours.jpg)

The pictures are without light and shadow, so the colours are flatter than in the game.

| Last wave, 150 surfers, 20 seconds a drive | before | now |
|---|---|---|
| Six merged weapons: how much of the surfers' colours is hidden | 16% | 4% |
| Six merged weapons: surfers who look pale | 19% | 0% |
| Six merged weapons: how much of the picture weapons cover | 109% | 92% |
| Six mini evolutions: how much of the surfers' colours is hidden | 12% | 5% |
| Six mini evolutions: surfers who look pale | 13% | 7% |
| Six mini evolutions: how much of the picture weapons cover | 51% | 49% |

The picture can be covered more than once, so it can be more than 100%. A surfer counts as pale when less than two thirds of their own colour is left. Damage and reach are the same.

## Small, but not too small, and lights for the mini evolutions

A look at every weapon alone, with how much of the picture it takes, showed two weak spots. Crabs, ghost cars, UFOs, bubbles and others were so tiny at level 1 that nobody found them in a crowd, because the calm view shrank what was small already. And some mini evolutions showed less than level 5 did.

- **Nothing small shrinks below 70%.** Crabs, ghost cars, UFOs, boomerangs, coconuts, beach balls and the personal wave are at least 70% as big at level 1 as at level 5, seagulls 56%, and bubbles, popcorn and flip-flops 91%. They grow a bit with every level. It's `ViewSmallest` in [rules.csv](../data/rules.csv), and which weapons it's for is in `WeaponStage.h`. The whale isn't one of them, because he's small on purpose.
- **The conga line has a light show.** Every third dancer dances in a spot, and the spot is as wide as the kicks reach. Four coloured lights swing from the bandleader's stage.
- **The wall of sound has bars of light** in a circle as wide as the beat reaches. They jump up with every beat.
- **The sticky ball gets fatter** with every surfer on it, up to half as big again, and shows with a ring how far it bursts.
- **The roaming hole stands in a column of light,** and six jets of water twist up while it eats.

The lights are `ViewTrickLights`, 0 is none. They use the shapes that all effects share, and cast no shadow.

![A crab at level 1, the conga line from the seat and from above, and the wall of sound, above before and below now](calm-view/clear-and-lit.jpg)

![The roaming hole with its column of light, and with its water jets while it eats](calm-view/roaming-hole.jpg)

| Level 1, share of the picture | before | now |
|---|---:|---:|
| Crab crew | 0.09% | 0.19% |
| Ghost cars | 0.13% | 0.24% |
| UFO | 0.11% | 0.32% |
| Bubble blower | 0.22% | 0.38% |
| Beach ball | 0.31% | 0.41% |
| Seagull swarm | 0.36% | 0.94% |
| Personal wave, boomerang, coconuts | 0.10%, 0.20%, 0.42% | 0.13%, 0.20%, 0.36% |

**Damage is the same,** within luck. All nine together at level 1 made 6489 before and 6626 now, on average of 27 and 25 drives for each weapon. The four mini evolutions made 120,209 and 121,073, in 8 drives each.

## A big end, and lights that show who gets hit

Another look at all 30 weapons at levels 3 and 5 found the ones that stayed small to the end, and those that work so far away or so far behind that you never see it.

- **Ghost cars, the roof tower's shots and meteors grow more until level 5:** ghost cars by up to 60%, the shots by 50% and meteors by 40%. Flip-flops do it too, by 50%. At level 1 they're as small as before. It's `ViewBigEnd` in [rules.csv](../data/rules.csv), and which weapons it's for is in `WeaponStage.h`.
- **Whoever a ghost car scares sends a small light to the car,** blue or violet, up to five for each boo. Ghosts drive behind you, so that's how you see that they work, and how well. The merged ghost army does it, too.
- **UFOs stand on a green beam,** and so does the merged mothership while she sucks people up. A bubble that carries somebody has a thin one.
- **Meteors and the roof tower's shots pull a tail,** also in the merged meteor shower.
- **A blue column shows where the whale comes down,** until she lands.
- **The Kraken's arms, the mothership and the meteor shower are drawn solid beside the road.** They were full of dots there, because together they take so much of the picture. On the road, and with a boss behind them, they still fade.

The lights are `ViewHitBeams`, 0 is none. They're all light beams, one or two for each thing. All light beams of the game together are one draw order, and they cast no shadow.

![Ghost cars, UFOs, the whale and the roof tower at level 5, above before and below now](calm-view/big-end.jpg)

| Share of the picture | before | now |
|---|---:|---:|
| Ghost cars, level 5 | 1.32% | 2.71% |
| Ghost cars, mini evolution | 2.96% | 4.38% |

Beams don't count in this measurement, and for the others the difference is no bigger than luck.

**Damage is the same,** within luck. The six weapons at levels 1, 5 and as mini evolutions, and the four merges, made 341,875 together before and 350,374 now, in 80 drives before and 80 now. That's 2% more, and nothing that decides about hits has changed.

**Still modest:** the boomerang and coconuts at level 3. Bubbles and UFOs at level 1 are easy to see up close, but still hard to find in a crowd.

## No more clouds from the merged tornadoes

With six merged weapons, pale clouds covered up to half of the screen. They weren't smoke: only the first six Sharknadoes and the first four Fire tornadoes get their model. Every one after that was drawn as 26 balls, twice as high as it is wide, and with "More at once" and "Longer lasting" there are over a dozen of them.

- **The extra ones are thin jets now,** water for the Sharknado and fire for the Fire tornado. They wind up and open at the top, about half as high as the cloud was, and a spot on the ground shows how far they hit. You see through between the jets, and those right in front of the camera disappear.
- **They need less drawing:** 20 thin light beams and a spot instead of 26 balls with shadows.
- **The dust around their feet** stays away from the camera, where it was a big ball of dots.

![Before and now, seven seconds into the same drive with a Sharknado and three effects](calm-view/tornado-jets.jpg)

It's `ViewTwisters` in [rules.csv](../data/rules.csv), and 0 brings the clouds back. Only what you see changes. Damage is the same within luck, in 12 drives before and 12 now.

## Solid instead of dots

Whatever was in the way used to be drawn with a pattern of dots. Only an expensive smoothing (TSR) makes that look see-through, and on the Mac it costs a third of the time for each picture.

- **Weapons in the way, and dust, get smaller and stay solid.** Something that should only be half visible covers half as much of the picture, and below 30% it shrinks away. Damage and reach don't change, so a weapon in the way can hit a bit further than it looks.
- **Beaten surfers, animals, the bosses' things and the pieces of the finale shrink away** in the moment in which they used to dissolve.
- **Tornadoes from towers can be clear jets,** like the merged ones, but stronger, because they're smaller. It's off, because the owner chose the single spinning piece. That one is still made of dots, and close to the car it covers a quarter of the picture. The jets are on in the picture below.
- **Warning rings and the water around a shark's fin really are see-through now.** They can't shrink, because they show how far something hits.

![Before and now, eight seconds into the same drive, without any smoothing](calm-view/no-dots.jpg)

The switches are `ViewSolid` (weapons, dust and rings), `ViewShrinkAway` and `ViewTowerTwisters` (the jets) in [rules.csv](../data/rules.csv), and 0 is the old look. The first two are on. Damage is the same within luck: 1,097,321 in 21 drives before and 1,102,761 in 21 now.

**Still made of dots:** the single spinning piece, what's right in front of the camera, walls between the camera and the car, trees and the edges of waterfalls. That's in the materials.

## Try it

F1, page **Driver's view.**

- **Weapons while driving** switches between this, how it was on 23 December, and the first calm version.
- **All weapons on the car** puts everything on one level or on the mini evolutions, so you see the difference at once.
- **The limits below, as if the round were** tries out the start, the middle or the end without playing there first.
- **Line on the ground where something small hits further than it looks** makes that line clearer, or takes it away with 0.
- **Small ones like crabs, bubbles and coconuts are at level 1 at least so big** and **Lights around the mini evolutions** are for the two things above.
- **Ghost cars, meteors and the roof tower's shots grow so much more until level 5** and **Beams and tails that show whom small and far things hit** are for the big end and its lights.
- **Merged tornadoes without a model** makes their jets stronger or weaker, and 0 is the cloud from before. To see them, put a Sharknado and "More at once" on the car.
- **Weapons in the way get smaller and stay solid** and **Beaten surfers, animals and the finale shrink away** bring the dots back with 0. **Tornadoes from towers** turns their jets on and makes them stronger or weaker, and 0 is the single spinning piece. To see one, build a Giant Fan and upgrade it on its hurricane path.
- **Wide rings of towers and bosses are only a line** switches their old filled discs back on.
- **Surfers keep their own colours in a fight** switches all of the last part off and on. The lines below it set the white, the ice and the foam one by one, and **Octopus arms and water hands stay low until there's somebody to grab** is a switch of its own. So is **Faded weapons right in front of the camera disappear instead of leaving dots**.
- Below that: how much weapons take right now, the show and the size at each level, and all the limits.

The numbers start with `View` in [rules.csv](../data/rules.csv). Dustin's switch is on his own page.

## Film the two tornadoes of a tower

The car drives the same way close past three tornadoes, for 11 seconds. Once with the single spinning piece (`-TowerJets=0`) and once with the clear jets (`-TowerJets=1`):

```
UnrealEditor-Cmd Game/WipeoutBuggy.uproject /Game/Maps/Coast -game -windowed -ResX=1920 -ResY=1080 -benchmark -UseFixedTimeStep -FPS=60 -nosound -WeaponTest=BubbleBlower1 -Crowd=45 -Tough=3 -TowerTornadoes=3 -TowerJets=0 -Each=11 -Shots=0 -FilmCrf=15 -WeaponVideo=<folder>/piece.mp4 -FFmpeg=<ffmpeg>
```

Film it on a real graphics card and with the game's usual smoothing (TSR). Without it, the spinning piece is full of dots that nobody sees in the game. Both films start with the car dropping onto the road, so leave out the first two seconds. Side by side and with names:

```
ffmpeg -ss 2 -i piece.mp4 -ss 2 -i jets.mp4 -filter_complex "[0]crop=960:1080,drawtext=text='Spinning piece':x=30:y=120:fontsize=44:fontcolor=white:box=1:boxborderw=14:boxcolor=black@0.7[a];[1]crop=960:1080,drawtext=text='Clear jets':x=30:y=120:fontsize=44:fontcolor=white:box=1:boxborderw=14:boxcolor=black@0.7[b];[a][b]hstack" -crf 16 -pix_fmt yuv420p both.mp4
```

## For new weapons

Draw them with `Put()` and with `Fx()` like the others, and all of this happens by itself: `AArsenal` tells `FWeaponShow` whose turn it is. For your own effects, `FWeaponShow::Part(0.3f)` is 0.3 at level 1 and grows to 1, and `FWeaponShow::Extras()` is true from level 3 on. Something that bends, like an arm, counts as big as it is when it's stretched out, so it gets dotted even where it hides nothing. If it only shows up while it does something, draw it with `FWeaponShow::bSolid` set, and it never fades.

Measure it like this. It takes about 40 seconds, needs no pictures, and writes into `Game/Saved/WeaponTests/<tag>/numbers.txt`:

```
-WeaponTest=SharkPack1+SharkPack5+SharkPack6+SharkPack1~BeachBall1~UFO1 -Cover -ViewLate=0 -Each=20 -WeaponTag=mine -nullrhi -benchmark -UseFixedTimeStep -FPS=60
```

With `-Reach` in place of `-Cover` it also counts how many hits land where nothing of the weapon is seen, and how far away. If that's more than a few percent, call `MarkReach()` where you draw it.

6 is the mini evolution, and `~` puts several weapons on the car at once. `-ViewMode=1` measures how it was on 23 December, `-ViewMode=3` the new looks without any fading. `-ClearFight=0` measures fights as they were before surfers kept their colours, and `-Tough=100` gives the crowd as much health as late in a round, or most of them are gone after one hit. Aim for less than 2% of the picture at level 1.
