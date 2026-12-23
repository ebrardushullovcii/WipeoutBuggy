# Slip and slide: the design

Not modelled yet. This is the joke, the plan and what is already there. The first picture is the bottom third of `renders/first-ghost-army-storm-grid-slip-and-slide.jpg`.

## The joke

The vampire with the sunscreen and the snowman with the cold have one thing in common: neither can stand the sun. He pumps sunscreen on the road, the snowman sneezes on it, and it freezes into a bob run. The surfers race down it in coffins. The two sit on your car as the judges of the Winter Games and hold up score cards. The vampire always gives 13. The snowman's cards fly away whenever he sneezes.

## Numbers

`SlipAndSlide_1` in `data/weapon_levels.csv`: radius 5, so the run is 10 m wide. It lasts 8 seconds, slows by 0.6 and stops surfers for 1.4 seconds, every 0.8 seconds.

## Pieces

| Piece | Plan |
|---|---|
| Ice run | A tile of 2 m, 10 m wide, front and back edge match. The sides curl up like frozen waves of cream. Low enough that road and crowd stay visible: the walls in the first picture are too high, about 0.8 m is plenty. Clips to appear and to melt |
| Coffin bobsleigh | About 5 m long, runners, a number on the front, three seats on bones for surfers. A loop for the ride, a jump over the edge at the end, a crash |
| Surfers | Three to a coffin with `Surfer_DogRide` from `surfer-super.blend`. The others slide on their bellies with `Surfer_Slide` from `last-weapons/surfer-last.blend`, or turn pirouettes with `Surfer_Flamenco`. A clip of its own for the pirouette would be better |
| Car part | A judges' desk with both parents, WINTER GAMES on the front, score cards on bones. It takes the places of `Coffin` and `Snowman`. One clip while the run is there, one for the volley with a sneeze |
| Icon | The coffin with three screaming surfers, coming at you |

## What is already there

- `rough.py` builds the rough shapes (`IceRun`, `CoffinBob`, `JudgeDesk`), `scene_rough_slide.py` is the scene of the first picture. Run `rough.py` first, it writes `work/rough.blend`.
- `paint3.py` and `regions3.py` paint the shared atlas `Super3`. For this weapon it already has `ice` (with skate tracks), `lidwood` (coffin lid), `cold` (WINTER GAMES), the score cards `c13`, `c10`, `c99`, `c666`, `c1`, and the swatches `iceblue` and `cloth`. The paint of both parents is in there too.
- A weapon file starts with `ATLAS='Super3'` and then loads `pinball.py`, like `kraken.py` does with `Super2`. `borrow('last-weapons','sunscreen-slick.blend',['Count_Mesh'],'W6')` and `borrow('more-weapons','frost-exhaust.blend',['Snowman_Mesh'],'W5')` bring in the parents with their paint.
- `package.py`, `verify.py`, `mount.py`, `sets.py`, `strip.py`, `shot.py` and `icon.py` do the rest. The README says how.

## Watch out for

- In the first picture the ground shows through the run on slopes. Tilt every tile with the ground and give it a thick underside.
- The run lies behind the car, so the player mostly sees it when crossing the own track. The coffins should overtake the car, then it is always in the picture.
- Names that `shot.py` uses itself, such as `SP`, `PC` and `CAM`, must not be reused in a scene.
