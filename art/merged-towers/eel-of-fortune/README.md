# Eel of Fortune · Riptide and Livewire merged

> Spin the wheel! Every field is SHOCK, except one tiny TOASTER. Nobody has ever won the toaster.

[Livewire](../../lightning-tower) finally has his own TV show, with a pink sequin jacket and a microphone. [Riptide](../../water-cannon) is his glamorous assistant, Miss Fortune, and hates it. She drenches the audience, he pulls the wheel, and everybody who is wet gets the main prize.

The wheel's rim is a giant electric eel that bites its own tail. That closes the circuit. It also goes round with the wheel and gets terribly dizzy, while its 100% real hair waits at the top.

![Everybody who is wet gets the shock](renders/shock-on-the-coast.jpg)

| Riptide drenches the audience | The shock, from the road |
|---|---|
| ![The spin](renders/on-the-coast.jpg) | ![From the road](renders/shock-from-the-road.jpg) |

Same place, camera and light: the two finished towers, the finished Speed Trap, and the Eel of Fortune.

![The two towers, Speed Trap and Eel of Fortune](renders/compare.jpg)

| The eel | Dizzy | Shocked |
|---|---|---|
| ![The eel](renders/eel.jpg) | ![Dizzy](renders/eel-dizzy.jpg) | ![Shocked](renders/eel-shocked.jpg) |
| **Livewire** | **He pulls the wheel** | **Miss Fortune** |
| ![Livewire](renders/livewire.jpg) | ![Pulling](renders/livewire-pulls.jpg) | ![Riptide](renders/riptide.jpg) |
| **Almost!** | **Never been won** | **Knocked out** |
| ![Almost the toaster](renders/almost.jpg) | ![The prize](renders/prize.jpg) | ![Knocked out](renders/knocked-out.jpg) |

More pictures: [whole tower](renders/tower.jpg), [back](renders/back.jpg), [wheel](renders/wheel.jpg), [the shock](renders/shock.jpg), [sash](renders/riptide-sash.jpg), [sign](renders/sign.jpg), [ground](renders/ground.jpg). The sticker is [`icon.png`](icon.png).

## Files

`eel-of-fortune.blend` holds the skeleton `EelOfFortune` with 38 bones, the full mesh, two lighter versions, the lightning, three clips and nine collision shapes. Livewire's two maps aren't packed a second time. The file reads them from `lightning-tower/source`.

One unit is one metre, Z is up and the front is −Y. In the GLB, up is +Y and forward is +Z. `package.py` also writes the GLB files in a few seconds, so those aren't in Git.

| Mesh | Size, x × y × z | Full | LOD1 | LOD2 |
|---|---|---:|---:|---:|
| `EelOfFortune_Mesh` | 29.4 × 9.3 m, 36.6 m high | 167,925 | 75,325 | 22,666 |
| `EelOfFortune_Zap`, the lightning | 25 × 13 × 38 m | 3,800 | 3,800 | 3,800 |

The lighter versions are called `_LOD1` and `_LOD2` and use the same skeleton.

## Where it stands

- **On a pair of linked squares**, 8 × 8 m each and 18 m apart, middle to middle. Riptide stands on the square at x −9 and Livewire on the one at x +9. The applause sign reaches x −15.2, which is 2.2 m past Riptide's square.
- **Origin:** on the ground in the middle of the pair. That's the marker `TowerGroup_xx`, minus the 17 cm it floats above the ground. Turn it like the marker. If the road is on the marker's +Y side, turn it another 180°.
- **The buggy can drive through** under the sign. The opening is 8 m wide between the posts' feet and at least 7.15 m high in every clip. The toaster, the yellow sign and the mat stand in front of it and shouldn't stop a car.

## Collision

Use only the nine convex shapes `EelOfFortune_Col_*`: `Riptide`, `RiptideTop`, `Livewire`, `LivewireTop`, `Post_L`, `Post_R`, `Sign`, `Wheel` and `Head`. They don't move. If shots should hit the head while the wheel turns, attach `Head` to the bone `eel_head`.

## Clips

All clips run at 30 frames a second and stay in place. The other two start in the first pose of the idle.

| Clip | Frames | What happens |
|---|---:|---|
| `EelOfFortune_Idle` | 1–121, loops | Livewire talks to the audience, Riptide sighs, the eel looks at both |
| `EelOfFortune_Spin` | 1–181, once | See below. Ends in the first pose of the idle |
| `EelOfFortune_KnockedOut` | 1–61, once | The hair slips, the arms drop and the wheel rolls to a stop. Hold the last frame. Play it backwards to get up |

| Frame of the spin | Seconds | What happens |
|---:|---:|---|
| 10–17 | 0.30 | Livewire grabs the eel's fin and pulls. His arm gets as long as it needs to |
| 16–88 | 0.50 | Spirals in the eel's eyes. The hair stays at the top and gets its head back on every turn. The arrow lies down when the head comes by |
| 20–74 | 0.63 | Riptide sprays, from 16° on the outside to 40° towards the wheel. Whether that makes surfers wet is still open, see below |
| 90–112 | 2.97 | The arrow stands on TOASTER. Everybody holds their breath |
| 112–117 | 3.70 | It slips to SHOCK |
| 114–119 | 3.77 | The applause sign flips to SCREAM NOW, and back at frame 162–170 |
| **120–140** | **3.97** | **The shock. Damage and `HoldSeconds` start at frame 120 for everybody who is wet** |
| 118–150 | 3.90 | His bow tie spins |

The clip is 6 seconds long and `data` has one spin every 8 seconds, so 2 seconds of idle fit in between. Every other number in `data` can change without touching the model.

### The surfers

![Six moments of the shock](renders/surfer-jackpot.jpg)

`surfer-jackpot.blend` has one clip for the crowd's skeleton, `Surfer_Jackpot`, 1–61, once. It starts on the first frame of `Run`.

| Frame | What happens |
|---:|---|
| 3–18 | Up in the air like a star, with three hard jolts. The board dances over his head. That's the 0.6 seconds of `HoldSeconds` |
| 22–27 | Stiff |
| 27–45 | Dizzy |
| 50–61 | He cheers, because he has won. Hold the last frame |

`python source/surfers.py` makes it again, in Blender's own Python.

## What the game has to do

- **Water:** the game's own jet and puddles come out of `riptide_gun`. In the bone's resting place the opening is at (−9, −5.8, 12.0). The jet in the pictures is only there for the pictures.
- **Aiming her by code:** outside the spin, turn `riptide_turn` between −10° (outwards) and +60° (towards the wheel), and `riptide_gun` between 20° up and 12° down. In that range nothing touches the wheel. These are the angles of the bones themselves, not on top of a clip. The clips start and end with her half turned towards the wheel, at 30° and 9° down, so go back there before a clip starts.
- **Bulbs:** they have two materials, `M_Eel_Bulbs_A` and `M_Eel_Bulbs_B`. Swap which one glows, about twice a second in the idle and faster in the spin, and the light runs around the wheel. The clips can't do that.
- **Lightning:** the clip shows `EelOfFortune_Zap` only from frame 120 to 139 and scales it away otherwise, so hide it if no clip is playing. Add a short violet light in front of the wheel. A small bolt from the wheel to every wet surfer would show that it hits the whole map.
- **The surfers:** `Surfer_Jackpot` in `surfer-jackpot.blend`, see below. The pictures of the whole tower were made before it and show `Surfer_Zapped` and the X-ray bodies from [`last-weapons`](../../last-weapons).
- **Calm option:** the X-rays, the lightning and the bulbs all flash. Give them the same calm option the lightning weapon needs.
- **F1 test menu:** when the tower goes into the game, add "spin now", "make everybody wet", the speed of the bulbs and the calm option.

**Not decided:** `data/merged_towers.csv` has `Wet` on False for this tower, so its own water would only be for show and other towers have to make the surfers wet. My suggestion is True, because Riptide sprays the audience in every spin. Also open is what the car does with this tower. My suggestion is that racing past pulls the wheel again.

## Materials

Six materials. Three belong to the finished towers and use their maps, so load each only once: Riptide's enamel, `M_Livewire_Enamel` and `M_Livewire_Glow`. New are `M_Eel_Paint` and the two for the bulbs, which share one 4096 colour map and one 2048 roughness/metal map (green is roughness, blue is metal). Both are in `source/maps`.

## What was checked

- Every GLB was loaded again: triangles, materials, weights, skeleton and all three clips match the .blend, and the idle closes.
- Moving parts don't bump into each other. That was looked at on every single frame of all clips.
- The way through was measured on every sixth frame of all clips, on the whole surface.

## Weak spots

- **It's heavy:** 167,925 triangles, because both towers are in there nearly complete. My guess is that LOD1 is enough from about 50 m away.
- **It's very tall:** 36.6 m, compared with 21.9 m for Speed Trap. The wheel needs the height so that the head gets past Riptide and Livewire. The game camera may cut off the hair when the car is close.
- While Riptide sprays the far side of the audience, her barrel hides her face from straight ahead. The rest of the time she stands half turned and you see it.
- Livewire's sequins stretch for the half second in which his arm is long.
- LOD2 loses small things like the text at the bottom of the signs, and the stripe on Livewire's face gets jagged.
- Not tested in Unreal.

## Rebuild

With Blender as a Python module (`pip install bpy pillow numpy`, tested with 5.3.1). No graphics card needed. Run from `source`.

```sh
python paint.py                  # both maps
python package.py                # eel-of-fortune.blend and the GLB files
python verify.py                 # everything loaded again and compared
python clearance.py              # do moving parts touch, and how far can Riptide turn
python icon.py
python studio.py 1400            # large pictures of every part. LOD=1 or 2 shows the lighter versions
python stage.py spin 100 16      # on the coast map. Also shock, road, before and finished
python pictures.py               # small JPGs for renders/
python strip.py EelOfFortune_Spin "-8,3,92,0,0,17.5" 1 11 25 40 100 121      # any moments of a clip side by side
```

It reads the finished parts of `water-cannon` and `lightning-tower`, the crowd in `surfers`, the reactions in `last-weapons`, Speed Trap for the comparison and the font in `screens`.

Everything is our own work, made in Blender from code. No downloaded models, no generated images.
