# Wipeout Buggy screens

Open **`index.html`**. It links every screen and state and works without a server. Use the mouse, or arrow keys and Enter, or a gamepad. The dark strip at the bottom switches states and is not part of the game.

| Screen | File | States |
|---|---|---|
| Title | `title.html` | title, first start, quit question, credits |
| Before a round, garage | `prep.html` | map, locked map, driver, long text, car, towers, 3 of 4, garage, no points |
| Driving | `drive.html` | early wave, between waves, wave starts, 412 enemies, tank critical, boss, last boss, trick, new weapon, repairs, back from a pause |
| Pause | `pause.html` | tower defense, opened while building, start over, leave, gamepad lost, race, race again, leave race |
| Settings | `settings.html` | comfort, everything calm, driving, buttons, press a button, already taken, picture, keep this picture, sound, reset |
| Building | `build.html` | pick a square, placing, too little XP, buy or wait, bar almost full, bar empty, free upgrade, too little XP to upgrade, closed path, knocked out, tier 6 |
| Pick 1 of 3 | `loot.html` | early, super weapon hint, three effects, all slots full, super weapon |
| Race | `race.html` | countdown, racing, stylish hit, under attack, last metres, back from a pause, won, lost |
| End of a round | `result.html` | win, endless, tank burst, car wrecked |
| Component sheet | `kit.html` | every reusable piece |

- `renders/`: every state at 1920 × 1080, plus driving and the main building states at 1280 × 720 (`-720`). Names starting with `5-` are the 5-wave version.
- `unreal/`: the pieces from `kit.html` as transparent PNG at 2×. `gamepad-lit-*` are overlays the same size as `gamepad`, `button-spot-*` are the "Positions" symbols.
- `unreal/icons/`: all finished stickers at 512 px, with the names the screens use. `driver-…-worried` is for 30 health or less. `driver-…-small` is only the face, for everything below 150 px: Puddle, Tina, Lou, Sir Floats, Kevin, Brrnard, Scaredy Crow, Bella Forte, Captain Jetlag and Auntie Gravity have one.
- `img/icons/`: stickers at 256 px. The 512 px originals are in `../icons`, `../weapons-and-items/icons`, `../more-weapons/icons`, `../super-weapons/icons` and `../whale-drop/icons`. `python ../icons/source/to_screens.py` copies every finished one here. Never edit them here. The borrowed ones that are left are listed in `CREDITS.md`. `kit.html` shows all finished ones at 150 and 58 px, also in gray.
- **Weapon or effect?** Weapons have eyes, effects are things with a gag and never do. That is how the two rows of slots stay apart without reading.
- `js/towers.js`: all tower names, tier names, descriptions and placeholder meters. Prices and bar lengths are the real ones from the game's `data` folder. `js/mapdata.js`: real coast, roads, build squares and loot spots in metres. `js/racedata.js`: the real Salt Rush route.
- `CREDITS.md`: fonts, icons and licenses.

## The 5-wave version

The first full playtest is five waves on Sunbreak Cay with the buggy, Nana, two towers and basic surfers. Add `?waves=5` to `prep`, `drive`, `build` or `result`, or press "5-wave version" in the dark strip. It stays on while you click through.

It is the same set of screens with parts left out. Rule: **if there is only one choice, don't ask.**

| Screen | Difference |
|---|---|
| Before a round | One screen. No tabs, garage points, locked maps or tower picking. "You bring" shows the driver, car and both towers. Pick a difficulty, press Start |
| Wave sign | `/5` instead of `/15`. Read the total from the data, never write it into the widget |
| Bottom right | One plate with the personal wave and its level instead of 12 slots, because there is no loot |
| Level up | The personal wave levels up by itself in waves 3 and 4. It uses the "new weapon" moment with "HARDER WAVE!" and "SECOND WAVE!" |
| Last rush | The wave start sign drops once more in wave 5, 46 seconds in: "LAST RUSH!" |
| Building | Two tower cards, centered. Everything else is the same |
| Win | "Now try Hard" and "Play again" instead of the race and endless. Your time instead of garage points |
| Lost | "Try again" and "Change difficulty" |

Not in this version: loot screen, race, bosses, breakers, garage. The still backgrounds do show a few breakers, the game won't.

In both versions the sign between waves now also says which road opens next.

## The idea

Everything on screen is a sign, gauge or sticker that someone on the island painted and bolted up. It uses the language of the signs already in the game: enamel color, a cream line inside the edge, rivets, hazard stripes, ropes and worn paint.

- **The tank's health is the tank's face.** Its goggles look around, worry at 70% and cry at 35%.
- **Your car's health is a life ring** with 8 segments that disappear. **Boost is a surfboard.**
- **Color has one job each.** Mustard = you can press this, or act now. Red = damage and danger. Teal = effects, safe, done. Purple = XP and free things. Blue = water.
- **The rubber duck is the cursor.** It hops onto whatever is selected, so you never lose your place on a TV. Where it would cover text (loot signs, buy buttons, small tiles), a thick ring does the job alone.
- **Each corner of the driving HUD answers one question.** Top left: how many are left? Top middle: is the tank OK? Top right: where are they? Bottom left: am I OK? Bottom right: what do I have?

## Scaling

All sizes below are in pixels at 1920 × 1080. Anchor to the corners named here and let Unreal's DPI scale do the rest, by **shortest side**.

| Screen height | HUD scale (driving, race) | Menu scale (all others) |
|---:|---:|---:|
| 720 | 0.76 | 0.667 |
| 1080 | 1.0 | 1.0 |
| 1440 | 1.333 | 1.333 |
| 2160 | 2.0 | 2.0 |

Menus also shrink to fit when the screen is narrower than 16:9. Wider screens show more world and the corners move outward. Smallest text is 24 px, except the 22 px level badges. Keep 26 px or more for anything new. HUD margin from the screen edge is 26–30 px. **Keep clear for the car and road:** x 610–1350, from y 200 to the bottom, assuming the chase camera centers the car.

## Colors

| Name | Hex | Use |
|---|---|---|
| Ink | `#0E1B28` | Outer outlines, shadows, bar backgrounds, text on mustard and cream |
| Navy | `#1D3349` | Default plate |
| Navy light | `#2A4967` | Tiles inside plates, tier name strips |
| Cream | `#FBF0D0` | Text, inner line, sticker outline |
| Red | `#F24A22` | Danger, damage, weapon cards |
| Dark red | `#B92F10` | Middle of the life ring at 30 or less |
| Mustard | `#FDB92A` | Action, focus, highlights |
| Teal | `#0C8784` | Effects, positive, waiting |
| Orange | `#E08A2C` | Tank bar pipe |
| Water | `#2B86DC`, crest `#57B4F5`, foam `#CFF1FF` | Tank level |
| XP purple | `#A95CF2`, light `#C987FF` | XP, tower XP, free upgrades |
| Green | `#6CC24A` | Tick badge only |
| Off | `#3B4A58` | Anything you can't afford or use |
| Empty segment | `#22384C` | Lost life, empty boost |
| Roads 1–4 | `#F24A22`, `#35BDE0`, `#F9CF3B`, `#9B6BEB` | Minimap roads and road number badges |

Never rely on color alone. Danger also shakes, cries or gets a word. Locked things get a padlock, owned things get a tick.

## Type

| Role | Font | Size |
|---|---|---|
| Celebration titles | Bowlby One | 128–150 |
| Screen titles | Bowlby One | 92–112 |
| Trick and hit calls | Bowlby One | 68 |
| Panel titles | Bowlby One | 46–58 |
| Card titles, buttons | Bowlby One | 28–42 |
| Big numbers | Barlow Semi Condensed Black | 46–66 |
| Text | Barlow Semi Condensed Bold | 27–30, line height 1.18 |
| Labels | Barlow Semi Condensed ExtraBold, caps, +5% spacing | 24–26 |

Text directly on the world gets an ink outline: 4.5 px for numbers and labels, 7 px for calls, 12–13 px for celebration titles, plus a solid ink shadow 6 px below. In Unreal use the font outline with "Apply Outline to Drop Shadows" off. Celebration text has +3.5% letter spacing so outlines don't collide. Use tabular numbers so counters don't wobble.

## Plates (the enamel signs)

Import `unreal/plate-*.png` as a Box brush. The PNG is 424 × 424 at 2× with 52 px of empty space around the plate. Use a margin of 0.26 on each side, so corners never stretch.

- Corner radius 18, ink outline 4 outside, cream line 4 thick and 6 inside the edge with radius 12.
- Shadow: solid ink at 62%, 9 px straight down, no blur.
- Wear: `unreal/wear-tile.png`, 512 px, tiled on top at 80%. The plate PNGs already include it. For large panels build the plate in a material instead, so the wear tiles rather than stretches.
- Rivets (radius 8, 24 px from the corners) only on big information signs.
- Focus: 8 px mustard ring outside the outline, then 4 px ink, plus the duck centered on the top edge. Buttons grow to 104%.
- Hanging signs use `unreal/rope.png`, 9 px wide, running off the top of the screen.

## Logo and title

**Logo** (`img/logo.svg`, 2× PNG in `unreal/logo.png`). WIPEOUT in cream rides the water, its O is a life ring and the T is tipping over. BUGGY is mustard, and its two Gs are the tank's goggles with the tank's eyes and red brows. It has the same edge as the stickers: ink, cream, ink, with a solid ink shadow. `work/logo.py` draws it from Bowlby One.

- Keep clear space of half a G on all sides. Smallest width: 300 px on screen.
- It works on sky, sand, navy and mustard. Don't put it on busy crowds without darkening them.
- For animation the parts are separate in the SVG: `lg-water`, `lg-top`, `lg-ring`, `lg-low`, `lg-eye`, `lg-brow`. In `unreal/` you get `logo-noeyes.png` and `logo-pupil.png` (use it twice, centers at 48.6% and 67.5% of the width, 70.5% of the height).

**Title.** The picture is one 3D scene: Nana bursts through a wave, surfers fall off, the tank watches. `work/title.py` builds it from the models in this repo with camera, wave and poses. In Unreal, rebuild it as a real scene with the same camera, so the water, scarf and tank eyes can move. The prototype uses two layers instead, the background and the car (`img/bg/title.jpg`, `img/props/title-car.png`, both 2560 × 1440 based).

| Piece | Anchor | Size | Rules |
|---|---|---|---|
| Logo | top left 40, 20 | 806 wide | Falls in on ropes in 0.8 s. The pupils move 17 px towards the selected plank and blink every 3 to 6 s |
| Planks | left 58, top 452 | 386 wide, 82 high, 20 apart | Play is mustard and 112 high. Planks tilt −0.9° and +0.8° in turn and hang from short ropes |
| Under "Play" | in the plank | 26 px | Only when there is something to continue, such as "Next: race to Redwater" |
| Honk | bottom left | | H or Y. The car jumps higher and lands with a bigger splash. No other use, just fun |
| Version | bottom right 30, 24 | 26 px | |

- **The car in the game is a rendered animation,** a loop of 52 pictures at 30 a second: it lands, hops, ducks and jumps, with springs, turning wheels and water that stays where it was thrown. The top of the hop is the still picture, and the calm setting stops it there.
  - `work/title-alive.py` renders it from the same scene as `work/title.py`, and `work/title-alive-pack.py` packs it into four textures and a small JSON file. How it moves is in `work/title_motion.py`, and `TitleCar.cpp` has the same numbers, so change both.
  - **The finished textures aren't in Git.** The four `title-alive-*.png` and `title-alive.json` are in the draft release `workshop-files` as single files, with their checksums in `title-alive.sha256`. Put them into `art/screens/alive`, then run `Game/Tools/Import-Art.ps1 -Only screens`. Without them the title shows the still car.
  - The layers from back to front: `ground` hides the old car's shadow in the background, `back` has the shadow, the puddle and the water behind the car, then come `car` and `front`. The game moves only `car`.
- First start has no Garage plank, because there are no points yet. The 5-wave version never has one.
- **Play** makes the car charge at the camera, without its water, then water washes over the screen (0.76 s in total) and the map opens.
- B or Esc on the title asks before quitting. "Stay" is selected.
- **Credits** name the fonts and Unreal Engine. The line for borrowed icons is gone, because none are left.
- "Main menu" with Esc or B now also exists on the map screen and after a round.

**Questions** (`ask()` in `js/menu.js`) always look the same: 920 wide, centered, everything else at 62% ink. The safe answer is on the left, mustard, already selected, and is also what B or Esc does. The risky answer is red.

## Driving HUD

| Piece | Anchor | Size | Rules |
|---|---|---|---|
| Wave sign | top left 30, 28 | 428 × 134 | Red block with the wave, navy block with enemies left and a draining bar. Says CLEAR! between waves |
| Tank | top middle, y 18 | 610 × 132 | Face 190 wide, bar 440 × 64. Over 70 calm, 36–70 worried with sweat, 35 or less crying, red bar, cracks, red screen edge and "Tank is leaking!" |
| Minimap | top right 30, 28 | 350 × 290 | North up, whole island. Red circles are crowds, radius 4 + 1.5 × √count. Teal squares are towers, a red cross is a knocked-out one, a purple diamond is loot. Closed roads are faint. Redwater and the dam have pictures of their own, `minimap-redwater` and `minimap-dam`, drawn from the real ground by `Game/Tools/make_minimaps.py` |
| Life ring | bottom left 26, 26 | 208 | Segments lit = health ÷ 12.5, rounded up. The number is exact. At 30 or less the middle turns red, it shakes and the driver's worried face takes over. Drivers with a wide sticker show their `-small` one, which is only the face |
| XP and boost | right of the ring | star 80, board 356 × 74 | Board fills left to right and pulses when full |
| Slots | bottom right 28, 28 | about 520 × 190 | Weapons 72 px on top, effects 58 px below, gap 10, navy plate at 86%. Badge shows level, MAX at 5. A slot kicks when its weapon fires |
| Build prompt | above the ring | auto × 78 | Only when you can afford something |
| Edge arrows | see below | 150 | |
| Trick call | bottom left, 282 up, tilted −4° | 68 px text | Sits by the boost bar it fills, away from the car |
| New weapon | right 60, bottom 280 | 300 sticker | Slaps in, holds 1.5 s, flies into its slot |

**Edge arrows** (`unreal/edge-*.png`, tip points up, rotate only the tip). Angle is relative to the camera: 0 ahead, 90 right.

- Mustard: a crowd is coming. Red and pulsing: something is being hit, with a word such as "Hitting tower". Purple: loot, with seconds left. Teal: repairs, only when the car is at 30 or less.
- Center them on a frame 104 px from the sides and bottom and 300 px from the top. Then push them out of the way: at least 330 px from the center at the bottom so they never sit on the car, 430 px from the center at the top, and clear of the corner groups. `placeEdges()` in `js/ui.js` has the exact rules.
- Show 3 at most. Order: tank hit, tower hit, boss, crowd, loot. Merge arrows closer than 20°. Hide an arrow when its target is on screen or near the car, because there are no warnings about what's close. These limits are not built into the prototype.

**Wave start:** the sign drops at y 186, stays 2.6 s and is pulled back up. Steering stays active.

## Pause

**One stopped clock, two views.** Building already stops time, so the pause menu isn't a second kind of pause. "TIME OUT!" hangs at the top of both, and you can walk from one to the other. It isn't inside the building view, because the menu also has to work in a race, and it has no tabs, because building needs the whole screen.

Every key keeps one meaning, wherever you are:

| Key | While driving | In the menu | While building |
|---|---|---|---|
| Esc / Menu | Opens the menu | Back to where you came from | Esc closes the tower board first, then opens the menu. Menu opens it at once |
| B / Y | Opens building | Opens building | Back to driving |
| gamepad B | (drift) | Back to where you came from | Closes the board first, then back to driving |

- The first plank is always the way back: "Keep driving", "Keep building" or "Keep racing". It has the duck, so A or Enter plays on.
- Opened while building, the second plank is "Back to driving".
- Building has two buttons at the top right now: Menu and Back to driving.
- **After every pause the world stays frozen for 3, 2, 1** (0.6 s each) with the HUD already visible, so you can see the crowd before it moves. Can be turned off in the settings. The same after building.
- The game also pauses when the gamepad disconnects or the window loses focus.

| Piece | Anchor | Size | Rules |
|---|---|---|---|
| TIME OUT! | top middle, touching the edge | auto × 114 | Wave and surfers left. In a race: "Seven surfers are revving politely" |
| Planks | left 58, top 234 | 430 wide | First one 104 high, the rest 82. Long ropes to the top of the screen |
| Side sign | 548 from the left, 34 right, 186 top, 44 bottom | fills | See below |
| Behind it | | | The frozen game at 75% saturation with 50% ink on top. No HUD |

**Side sign, tower defense:** your 6 weapons and 6 effects. Select one to read what it does and which super weapon it leads to, with the recipe strip from the loot signs. It opens on the weapon closest to a super weapon. **5-wave version:** the controls and three tips, because there is only one weapon. **Race:** the track with what its marks mean, your item and how style points work.

**Start over, Leave** ask first and show what you lose and what you keep. Leaving counts as a lost round, so you keep the points for cleared waves.

## Settings

One page for the title and the pause menu. Back returns to where you came from. Everything is saved the moment you change it, so there is no Apply button.

| Piece | Anchor | Size | Rules |
|---|---|---|---|
| Tabs | top left 30, 26 | 74 high | Q and E, LB and RB |
| List | 96 from the left, 132 top, 34 bottom | 1020 wide, rows 72 high, 6 apart | At most 10 rows, so it never scrolls |
| Selected row | | | Mustard, with the duck beside it on the left, because on top it would cover text |
| Preview | right 30, top 132 | 744 wide, picture 684 × 386 | A small live view of what the selected row does, with its name and one sentence |

- **Left and right change the value**, up and down move. Holding repeats after 0.38 s, then every 0.095 s. A steps a choice. The arrows disappear at the end of a range. With the mouse: click the arrows, or drag the bar.
- **Reset** (R or X) only resets the open page and asks first.
- A new resolution must be confirmed within 10 s, otherwise the old one returns.

| Page | Rows |
|---|---|
| Comfort | Screen shake, level horizon, speed blur, flashing and pulsing, HUD size, your weapon effects, outline around surfers, danger color, game speed, countdown after a pause |
| Driving | Mouse and stick look speed, flip up and down, dead zone with a live stick, vibration, boost hold or press once, automatic gas, button symbols |
| Buttons | 10 actions with a key and a gamepad button each. The preview lights up the button on a drawing |
| Picture | Screen, resolution, frame limit, V-Sync, quality, render size, brightness, field of view, frames per second |
| Sound | Everything, music, effects, voices, softer booms, mono, sounds as words, background sound |

**What the comfort settings do**

- **Flashing and pulsing: Calm** stops everything that blinks, shakes or loops on the HUD and in menus: screen edge, low life ring, crying tank, full boost, arrows, map circles, plus signs, free ticket, rays. Colors and words stay. In the code: everything under `.calm` in `css/hud.css`.
- **HUD size** is 80 to 120%. It multiplies the HUD scale, but stops where the wave sign would come within 16 px of the tank: 123% at 1080p, 108% at 720p. Formula: half the screen width ÷ HUD scale ÷ 779.
- **Your weapon effects** fades only the player's own effects. Never enemies, arrows or loot.
- **Danger color** (red `#F24A22`, pink `#FF4FA8`, white) changes the red arrows, the crowds on the map and the screen edge. Red signs and weapon cards stay red. Red circles on the green map are the hardest thing to see with red-green color blindness.
- **Game speed** only exists in tower defense, not in races.

**Changing a button.** Press A or Enter on it, then press the new one. For 5 seconds every press belongs to the setting, so even B can be chosen. After that the old one stays. If the button is taken, the game offers to swap. Steering, Esc and Menu can't be changed. Menus always work with the D-pad, A and B.

**Gamepad symbols.** "Letters" is A, B, X, Y. "Positions" shows a diamond with the right button lit, which is correct on every gamepad and needs no brand's symbols.

**What works in the prototype:** HUD size, calm, danger color, countdown and button symbols change the other screens too. The rest only changes the preview. New button choices don't change the hints on other screens yet. In Unreal, read the hints from the input mapping.

## Building

1. Time stops, the camera lifts, and the HUD is replaced by your XP (top left), "TIME OUT!" (top middle) and Back to driving (top right).
2. Free squares pulse with a plus. Click a square and then a tower, or a tower and then a square. The square shows a see-through tower and its reach before you pay.
3. Each built tower has a tag: number, two rows of six pips for its paths, and a purple bar for its own XP. A full bar shows a hopping "FREE!" ticket.
4. Click a tower to open the board, 1126 × 1036, on the side away from the tower. The camera slides in over 0.5 s so the tower stays visible and changes shape as you upgrade.

**The board:** both paths with a picture of all six tiers. Mustard name = next, ticked = owned, dull = later, hazard tape = closed. Select any tier to read what it does, with meters that show what gets better. The bottom always asks one question: buy it now, or wait for free?

**The tower pictures:** all 108 tiers are rendered from the models with one camera and one light, and every tower keeps one scale, so a tower really grows from tile to tile. What a tier adds is bright with a cream edge. Everything it already had is a little muted.

| Piece | File in `unreal/` | Rules |
|---|---|---|
| Tier picture | `towers/<tower>-a1` to `-b6.png`, 512 × 512 | `a` is the left name in `js/towers.js`: flood, blizzard, hurricane, storm. The picture covers 28 × 28 m, for Kicker 32, Big Phony 29 and Whistler 28.5. All of one tower's pictures match, so never crop or scale one on its own |
| In a tile, 168 wide | the same | 190 × 190, centered, lower edge 5 px below the tile's picture, under the name strip. **No clipping:** tall towers rise up to 66 px above the tile |
| In the big preview, 226 × 226 | the same | 240 × 240, centered, lower edge 8 px below the frame, clipped by it |
| Tile background | `tower-tile-back.png`, 336 × 224 | The same sky and sand behind every tile, round the two upper corners by 14 |
| Tier 6 moment | `towers/<tower>-a6-full.png`, `-b6-full.png` | Plain picture without edge |
| Plain tower, for cards and lists | `towers/<tower>-0.png` | Trimmed, feet on the lower edge |

The names are `cannon`, `freezer`, `gusto` (giant fan), `livewire` (lightning tower), `decoy` (Big Phony), `ramp` (Kicker), `lighthouse` (Glare), `whirlpool` (Gurgle) and `lifeguard` (Whistler). For these five, `a` is Superstar, Stunt show, Searchlight, Spin cycle and Beach patrol. The duck doesn't sit on tiles, because it would cover the pictures. The ring is enough there. To make them again: `icons/source/towers.py`, then `towers_finish.py`.

- **Paying empties the tower's own XP bar.** So "Buy it now" shows that same bar with red stripes and what you lose, such as "−56". While it is selected, the bar keeps draining. The line under it says "Empties its own bar. You keep 120."
  - Bar empty: there is nothing to lose, so no bar. "You have 340. You keep 120."
  - Bar at 85% or more: the other card says "Only 7 to go. Let it fight!"
  - Too little XP: no warning, because you can't buy anyway.
  - When you pay, your XP counts down and the bar on the right runs down to 0 in the same 0.45 s.
- Choosing tier 3 warns that it makes this the main path and stops the other at tier 2.
- Too little XP: the button turns gray, says how much is missing, and shakes together with your XP when pressed.
- Knocked out: one red button with the repair price, a quarter of the build price. It also says that parking next to the tower for 3 seconds is free.
- Tower XP full: one big purple button, price crossed out. The free upgrade is kept until you choose a tier on either open path.
- Tier 6: full-screen moment, about 1.6 s until everything is in. Any button continues.

## Pick 1 of 3

Three signs, 462 × 556, 52 apart, hang from ropes at y 172 with the chest looking up from below. Red = weapon, teal = effect. The slot a pick will use glows while you look at it.

- "Leads to: …" shows the recipe. Gray is missing, "3/5" is the level a weapon will have after this pick, a tick is done.
- "Pick this for …!" with a pulsing mustard frame means this pick completes the super weapon.
- With all 12 slots full, only offer upgrades for things you own, and say so.

## Race

Position sign (330 × 226) turns mustard in first place. The track sign (640 × 236) is the real route with all 8 racers, bridges you can drop (red) and shortcuts (dotted). Hits add to style points at the top right with the last three listed. The held item sits in its striped box at the bottom right. Life ring and boost stay where they are while driving.

The sign with the race controls is `controls-sign.html`, and for Unreal `unreal/controls-sign.png`, 660 × 744 with the usual 52 px of empty space around it at double size. It shows the buttons the game came with. The game paints the sign itself now, in the same size and with the player's own keys (`SRaceScreens::Controls`). The picture import skips names with "race" in them, so its name has none.

## Controls

| Action | Keys | Gamepad (Xbox names) |
|---|---|---|
| Drive, steer | WASD | RT, LT, left stick |
| Boost | Shift | A |
| Drift | Space | B |
| Build / back to driving | B | Y / Y or B |
| Pause menu | Esc | Menu |
| Honk on the title | H | Y |
| Start the wave | Enter | View |
| Use race item | E | X |
| Move the duck | Mouse or arrows | D-pad or left stick |
| Choose / go back | Click or Enter / Esc | A / B |
| Pick loot | 1, 2, 3 | D-pad, then A |
| Previous / next tab | Q / E | LB / RB |

Prompts switch the moment the other device is used. Everything can be reached without a mouse. The prototypes don't drive. In the driving prototype Shift boosts, T fakes a trick and L opens loot.

## Motion

| What | Time | Curve |
|---|---:|---|
| Focus, duck hop | 0.16 s | overshoot (0.2, 1.6, 0.4, 1) |
| Sign drops in | 0.75 s | falls, overshoots 18 px, settles |
| Sign leaves | 0.40 s | ease |
| Title slam | 0.32–0.40 s | from 260% and −9° to 94%, 104%, 100% |
| Loot signs fly out of the chest | 0.50 s, 0.08 s apart | overshoot |
| Loot chosen | 0.78 s | sticker grows to 135%, then dives into its slot. The other signs fall in 0.56 s |
| XP star to counter | 0.62 s | ease in, counter bumps 125% for 0.16 s |
| XP spent, tower bar emptied | 0.45 s | counts down, bar runs to 0 |
| Bar you would lose, while "Buy it now" is selected | 1.5 s | holds, drains, holds, loops |
| Tank level | 0.35 s, cream trail 0.9 s | ease out (0.2, 0.8, 0.2, 1) |
| Tank critical | bar outline 0.7 s, screen edge 1 s | loop |
| Tower built or upgraded | 0.42–0.45 s | squash and stretch, 22–46 bits of confetti |
| Tier 6 | tower 0.12 s, sign 0.3 s, name 0.55 s, text 0.95 s | staggered starts |
| Super weapon | three stickers fly together 0.9 s, result pops 0.55 s, name at 1.15 s | |
| Logo drops in | 0.8 s | falls, overshoots 22 px, settles |
| Car idles on the title | 1.15 s | bounces 11 px, loops |
| Honk | 0.8 s | word slams in and stays. In the game the car jumps 0.66 m higher than usual, in the prototype 52 px |
| Can't afford | 0.38 s | shake 12 px |

HUD animation runs on game time while driving. In building and loot the world is paused, so run the UI on real time. The setting "Flashing and pulsing" turns off shaking, the pulsing screen edge and rotating rays.

## Numbers

- Points and prices are the game's: `garage_points.csv`, `garage_upgrades.csv`, `cars.csv` and the ×1.5 of Medium. A race pays 10 for finishing, 20 more for winning, 4 for each of at most 10 stylish hits, and 250 once for the first win, so 320 at most. The round examples follow the same rules: 825 for a first win on Medium, 246 and 270 for losing on waves 9 and 11. `python3 work/gamedata.py` reads them from the game's `data` folder into `js/gamedata.js`, so run it after a change there.
- Weapons have 5 levels, effects 3 and garage parts 10. Cars unlock with garage points, drivers through challenges.
- The tank's face changes at 70% and 35%, the same points where the 3D tank changes.
- Unlock challenges and the XP totals in the driving examples are placeholders. Tower prices and bars are real.
- Some tier names are more playful than in `data/tower_upgrades.csv`, for example "Long lance" for "Longer range".

## Limits of the prototype

- Backgrounds are still pictures. The 400-surfer scene and the changing cannon are composites of the real 3D models, and only the water cannon changes shape in the world view.
- The gamepad is tested in simulation only. `node play.js play` in `work/tools` plays through every screen, `node play.js audit` checks text size, clipped text and things off screen at 1080p and 720p.
- There is no sound.
- The level badge covers the lower right of a slot, so the point of an icon belongs in the upper left.

## Continue on another machine

`work/` holds the scripts and is ignored by git. `work/renders.sh` makes all pictures, or only some with `renders.sh build 5-`. `work/thumbs.py` makes the thumbnails (needs Pillow), `work/bg5.py` the building background of the 5-wave version. `work/tools/kit.js` exports the Unreal pieces. They need Node, `playwright-core` (`npm i` in `work/tools`) and a Chromium headless shell. They find the browser by themselves, or set `CHROME`. All images the prototypes need are already in `img`.
