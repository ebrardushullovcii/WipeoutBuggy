# Bug Zapper · Livewire and Big Phony merged

> Ooh, pretty light. *Bzzt.*

[Livewire](../../lightning-tower) brings the current and [Big Phony](../../decoy-tower) brings the crowd. Between them stands a lamp as big as a house, with a heart in it that beats. Every surfer who sees it has to come closer. Big Phony shows them how it's done: he is TOTALLY THE REAL ~~TANK~~ MOTH now, with plywood wings and two TV aerials. But he can't resist the light either. He reaches out, he touches it, and that's what sets it off. Wood doesn't conduct. Aerials do. He never learns, and Livewire waits for it every single time.

![His finger is on the lamp](renders/zap.jpg)

| Everybody wants a closer look | From the road |
|---|---|
| ![On the coast](renders/on-the-coast.jpg) | ![From the road](renders/from-the-road.jpg) |

Same place, camera and light: the two finished towers, and what they turn into.

![Livewire and Big Phony, and the Bug Zapper](renders/compare-with-livewire-and-big-phony.jpg)

| Just a little closer | Bzzt | Look what it did to me |
|---|---|---|
| ![Longing](renders/longing.jpg) | ![Zapped](renders/zapped.jpg) | ![Finger](renders/finger.jpg) |
| **Livewire, pest control** | **The lamp** | **Knocked out** |
| ![Livewire](renders/livewire.jpg) | ![Lamp](renders/lamp.jpg) | ![Knocked out](renders/knocked-out.jpg) |

| The handbag is ready | And off it goes |
|---|---|
| ![Ready](renders/bag-waits.jpg) | ![Thrown](renders/bag.jpg) |

More pictures: [whole tower](renders/tower.jpg), [back](renders/back.jpg), [the moth](renders/moth.jpg), [his sign](renders/moth-sign.jpg), [the swatter](renders/swatter.jpg), [lost and fried](renders/lost-and-fried.jpg), [the chart](renders/chart.jpg), [its back](renders/thank-you.jpg), [the way through](renders/below.jpg), [the bag leaves](renders/bag-flies.jpg), [the flashes](renders/zap-close.jpg). The sticker is [`icon.png`](icon.png).

## What is new here

The plan has the pretty light that pulls everyone in and zaps them, and the handbag that pops out of the lamp. Everything else is my idea, so it can all be changed:

- Big Phony dressed as a moth, and the attack that starts because he touches the lamp
- Livewire as pest control, with a cap and a giant fly swatter
- the lamp with the beating heart, and a lid on a hinge that the bag comes out of
- the chart at the entrance that gets smaller line by line, so you have to come closer. On the back: BZZT! THANK YOU FOR YOUR VISIT
- LOST + FRIED, the drawer with all the flip-flops, and ZAPPED TODAY: LOTS
- the sign when the tower is knocked out: LIGHTS OUT. WE ARE JUST AS SAD AS YOU
- surfers who flap their arms and fly the last few metres into the light

## Files

| File | What it holds |
|---|---|
| `bug-zapper.blend` | Skeleton `BugZapper` with 57 bones, the full meshes, two lighter versions and eleven collision shapes |
| `surfer-light.blend` | Three clips for the crowd, shown on Kip. His paint is a small copy, so use only the clips |

One unit is one metre, Z is up and the front is −Y. In the GLB, up is +Y and forward is +Z. `package.py` and `surfers.py` also write the GLB files in a few seconds, so those aren't in Git.

| Mesh | What | Full | LOD1 | LOD2 |
|---|---|---:|---:|---:|
| `BugZapper_Mesh` | The tower | 132,393 | 60,534 | 17,319 |
| `BugZapper_Halo` | The see-through light in the lamp | 240 | 200 | 56 |
| `BugZapper_Zap` | The flashes, only in the attack | 13,112 | 6,480 | 1,690 |

The lighter versions are called `_LOD1` and `_LOD2` and use the same skeleton.

![Full, lighter and lightest](renders/distance.jpg)

## Where it stands

- **On a pair of linked squares,** 8 × 8 m each and 18 m apart, middle to middle. Livewire stands on the square at x −9. Big Phony stands at x +9.7, a bit further out, so the lamp has room. Both are 8% bigger than on their own.
- **Origin:** on the ground in the middle of the pair. That's the marker `TowerGroup_xx`, minus the 17 cm it floats above the ground. Turn it like the marker, and another 180° if the road is on the marker's +Y side.
- **Size:** 24 m high. On the ground it reaches from x −17 to +14. High up, the swatter reaches x −17.3 and the wing +19.3, for a moment −18.9 and +20.1. A neighbour on the next square has room, unless its own widest parts are up there too.
- **Front to back:** the lamp reaches 5.5 m to the front and the wings 8.5 m to the back, for a moment 9.2 m in the attack and 12.5 m while he is knocked out.
- **The chart** stands outside the square, at x −17 to −13. It has no collision.
- **The buggy can drive through:** between the four legs the opening is 9.2 m wide. It's 5.4 m high, and 4.68 m in the corners. The monster truck with its tallest weapons needs 4.05 m.

## Collision

Use only the eleven convex shapes `BugZapper_Col_*`: `Base`, `Neck`, `Head`, `Phony`, `Frame`, `Lamp`, `Roof` and `Leg1` to `Leg4`. Wings, aerials, arms, swatter, cable, drawer and signs have none.

## Clips

All clips run at 30 frames a second and stay in place.

| Clip | Frames | What happens |
|---|---:|---|
| `BugZapper_Idle` | 1–121, loops | The heart beats, Big Phony waves everybody over and nearly touches the lamp |
| `BugZapper_Attack` | 1–166, once | See below. Starts and ends in the first pose of the idle |
| `BugZapper_BagUp` | 1–25, once | The lid flips open and the handbag comes up. From the idle to `BagWait` |
| `BugZapper_BagWait` | 1–121, loops | The idle, with the handbag looking out of the lamp |
| `BugZapper_BagThrow` | 1–61, once | Down, up, and away. From `BagWait` to the idle |
| `BugZapper_KnockedOut` | 1–61, once | The light flickers and goes out, his second opera death of the day, and the sign falls at frame 28. Hold the last frame. Play it backwards to get up |

| Frame of the attack | Seconds | What happens |
|---:|---:|---|
| 1–30 | 0.00 | The heart beats faster. Livewire has seen where this is going |
| 33 | 1.07 | Big Phony touches the lamp |
| **36** | **1.17** | **Bzzt. Damage starts here** |
| 36–78 | 1.17 | Flashes. Livewire helps with the swatter |
| 80–125 | 2.63 | Smoke. He looks at his finger |
| 136 | 4.50 | He looks at the light again. Ooh |

**What the game has to do:**

- **Pull the surfers in** before frame 36. The clip leaves the timing to you: start `BugZapper_Attack` 1.17 seconds before the damage of `Every`.
- **The flashes** in `BugZapper_Zap` are two frozen sets that take turns every three frames, and reach the ground 9 to 14 m from the lamp. They work as they are, but real lightning from the lamp to each surfer who is hit will look better. The clips scale them away, so hide the mesh if no clip is playing.
- **A light in the lamp.** The pictures have a violet lamp in front of it, and the game needs its own at the bone `heart`: weak and in time with the heart, and very bright from frame 36 to 78.
- **The switch from set to set** is a jump in the clip. If the import smooths it, turn off smoothing for the bones `zap_a`, `zap_b`, `spark_a`, `spark_b`, `light_a` and `light_b`.

**The handbag:**

1. When it's ready, play `BugZapper_BagUp` and put `HandbagBig` from [road-items](../../road-items) on the bone `bag`, without turning or scaling. Its ground point belongs on the bone. It fits inside the lamp with the lid closed.
2. Loop `BugZapper_BagWait` until there's a crowd worth it.
3. Play `BugZapper_BagThrow` and **let go at frame 14 (0.43 s).** The bag comes straight up out of the roof, 21 m above the ground, so it can fly in any direction. The tower doesn't have to turn.
4. **If the attack comes while the bag is waiting,** keep the bones `lid`, `lift` and `spring` from `BagWait` on top of it. The attack doesn't move them.
5. The bag should glow, and its last burst goes *bzzt* within 6 m. Neither is modelled here.

**F1 menu:** lines to zap now, to throw a bag now, to knock it out, and for how bright the light is.

## What the surfers do

![Walking, flying, bzzt, and on his back](renders/surfers.jpg)

Three new clips on the crowd skeleton of 21 bones. All six looks can play them.

| Clip | Frames | What happens |
|---|---:|---|
| `Surfer_LightWalk` | 1–25, loops | Arms out, chin up, towards the light. He goes 1.4 m in one loop, so play it 2.3 times as fast for 4 m a second |
| `Surfer_LightFly` | 1–13, loops | Close to the lamp he believes he has wings. The root is the middle of his body, and the game moves him |
| `Surfer_LightZap` | 1–61, once | Bzzt until frame 28, then he tips over backwards. On the ground from frame 41 |

- In the air, use only frames 1–28 of `Surfer_LightZap`. After that he can fall with one of the wipeouts.
- The screaming face from [the new faces](../../surfers/faces/README.md) (number 2) would fit the *bzzt*, and the dizzy one (number 3) the end. I haven't tried them.

## Materials

Four materials belong to the finished towers and use their maps, so load each only once: `M_Livewire_Enamel`, `M_Livewire_Glow`, `M_Phony_Paint` and `M_Phony_Glow`. The new ones are `M_BugZapper_Paint` and `M_BugZapper_Glow` on one 4096 colour map and one 2048 roughness/metal map (green is roughness, blue is metal), and the see-through `M_BugZapper_Halo` without a map. The new maps are in `source/maps`.

## What was checked

- Every GLB was loaded again: triangles, materials, weights, skeleton and all nine clips match the .blend. The loops close, and every clip starts and ends where the next one begins.
- The way through was measured on every sixth frame of all six clips, on the whole surface.

**Not done and weak spots:**

- Unreal is not tested.
- The flashes are solid zigzags. From close by you see that they are bent rods.
- The heart is a glowing shape without shadows, so from close by it looks flat.
- In the attack, the flashes hide part of both faces from some sides.
- From the front left, the lamp covers one of the two wings.
- With 146 thousand triangles it's one of the biggest towers. Use the lighter versions early.
- Even when the light is out, sparks still jump in Livewire's hair and teeth. They belong to his finished parts.
- Only Kip was looked at up close in the surfer clips. There are no clips for the big enemies.

## Rebuild

With Blender as a Python module (`pip install bpy pillow numpy`, tested with 5.3.1). No graphics card needed. Run from `source`.

```sh
python paint.py                  # both maps
python package.py                # bug-zapper.blend and its GLB files
python surfers.py                # surfer-light.blend and .glb
python verify.py                 # everything loaded again and compared
python icon.py
python studio.py 1500            # large pictures of every part. LOD=1 or 2 shows the lighter versions
python stage.py zap 100 28       # on the coast map. Also light, road, bag and before
python pictures.py               # small JPGs for renders/
python strip.py BugZapper_Attack "-6,5,68,0,0,11.5" 1 30 33 46 85 106 128 150      # any moments of a clip side by side
```

It reads the finished parts of `lightning-tower` and `decoy-tower`, the mesh tools of `lifeguard-tower`, the crowd in `surfers`, the handbag in `road-items` and the font in `screens`.

Everything is our own work, made in Blender from code. No downloaded models, no generated images.
