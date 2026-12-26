# Wipeout Buggy · The giant ice pop

For **Popsicle**, the wet + cold reaction of [endless mode](../../../docs/endless.md): a surfer freezes into a giant ice pop on a stick, others bump into him, and a second later it bursts over the ones beside him. Built with Blender in a cloud session.

His face, hands and feet still stick out. He has the frozen face from [`surfers/faces`](../../surfers/faces), waves for help and paddles with his flip-flops. Somebody already took a bite. The sea froze with him: a fish, a starfish and a lost flip-flop are in the ice, and the splash he stood in is solid. The stick is a winning one: WINNER! 1 FREE SURFER. On the back is a stick joke.

| In the game | From the building view |
|---|---|
| ![In the game](renders/in-the-game.jpg) | ![From above](renders/in-the-game-from-above.jpg) |

| Bursting | The six surfers, three flavours |
|---|---|
| ![Bursting](renders/bursting-in-the-game.jpg) | ![All six](renders/close-up-looks.jpg) |

| Front | Face | Back |
|---|---|---|
| ![Front](renders/close-up-front.jpg) | ![Face](renders/close-up-face.jpg) | ![Back](renders/close-up-back.jpg) |

| Bite | Feet | Burst | The winning stick |
|---|---|---|---|
| ![Bite](renders/close-up-bite.jpg) | ![Feet](renders/close-up-feet.jpg) | ![Burst](renders/close-up-burst.jpg) | ![Stick](renders/close-up-stick.jpg) |

Left: freezing. Right: somebody ran into him.

![Freezing and bumped](renders/close-up-bump.jpg)

## Pieces

One unit is one metre, Z is up and the front is −Y. In the GLB, up is +Y and forward is +Z. Both roots are on the ground, under the stick.

| File | Mesh | Size, x × y × z | Triangles, full / LOD1 / LOD2 | Skeleton |
|---|---|---|---:|---|
| `surfer-ice-pop.blend` | `Extra_IcePop_Tropical`, `_Melon`, `_Lagoon`: the pop that stands | 1.4 × 1.4 × 3.2 m | 3,854 / 1,386 / 500 | The surfers' own, 20 bones without the board. Everything hangs on `root` |
| `ice-pop.blend` | `IcePopBits_Tropical`, `_Melon`, `_Lagoon`: the pop that bursts | The same on frame 1. The pieces land up to about 5 m away | 4,180 / 1,754 / 752 | `IcePopBits`, 21 bones |

The lighter meshes are in the same files as `<mesh>_LOD1` and `_LOD2`. The surfer in `surfer-ice-pop.blend` is only there to look at. The three flavours are the same mesh with a different part of the picture. The scripts also write `.glb`, `-lod1.glb` and `-lod2.glb` files. They are not in Git.

## Clips

30 fps, in place.

| Clip | Frames | What |
|---|---:|---|
| `Surfer_IcePop_Freeze` | 1–15 | Shoots up out of the splash, too tall at first. Ends on frame 1 of the loop |
| `Surfer_IcePop` | loop 24, 25 keys | Shivers, waves, paddles |
| `Surfer_IcePop_Bump` | 1–25 | Rocks on the stick like a doorstop. Starts and ends on frame 1 of the loop |
| `IcePopBits_Burst` | 1–46 | Cracks and swells, bursts on **frame 5**, the stick turns over and lands with its message up, then everything shrinks away |

## In the game

- **Same trick as the beach ball of Pinball.** `Extra_IcePop_*` is a second suit: a mesh on the surfers' bones that is drawn with the same place, clip and frame as the surfer. `bake_reactions.py` finds `Extra_BeachBall` by name, so it needs the new names, and `surfer-ice-pop` in its list. The board is hidden, like in the other reactions.
- **Let the clip run.** While `FrozenUntil` is set, `ACrowd` stops the clip and tints the surfer blue. For Popsicle, use `Stop` without the frozen flag, or he won't shiver and his face won't stand out from the ice.
- **Face number 1** (frozen) from `surfers/faces`, without the blue tint.
- **Order:** `Freeze` → `Surfer_IcePop` → when somebody runs into him, `Bump` → burst. For a shorter stop, cut the loop.
- **The burst:** start `IcePopBits_Burst` at the same place, direction and size, and hide the suit in the same moment. Keep the surfer in `Surfer_IcePop` until frame 5, then knock him over with a wipeout. He hangs 0.69 m above the ground. `IceBurst` on frame 5 gives the splash, the ring and the sound.
- **Flavours:** one of three at random, but not the same as the nearest one.
- **Turn him towards the camera** by up to about 30° when he freezes. From behind you see no face.
- **Only for the six surfers' skeleton**, on all maps. Kite surfer, breaker and the other enemies don't fit in the hole. Until they have something of their own, use the ice block of the frost exhaust for them.
- **F1 menu:** the line "Set off a reaction on the surfers ahead" already covers it. Useful next to it: flavour, size of the pop, and how long it stands.

## Materials

One material, `M_IcePop`, with one 2048 colour map and one 2048 roughness/metal map in `source/maps/`. Nothing is see-through, so a whole crowd of them stays cheap.

## Checks

- Each GLB was imported again. Triangles, materials, weights, skeletons and every clip match the .blend.
- Freezing, the loop and the bump meet exactly. The feet stay clear of the stick in the whole loop.
- All six surfers were looked at in the pop. The hair of Coco and the hat of Bo go through the ice above the face, which looks like they froze that way.

### In the game since 26 December

`export_weapons.py` writes `surfer-ice-pop.glb`, and `bake_reactions.py` adds the three clips after all other reactions and bakes `Pop_Tropical`, `Pop_Melon` and `Pop_Lagoon`, each with a `_Far` version from `_LOD1`. They become `/Game/Art/Crowd/Pop_*` with the paint `MI_Pop`. The game uses `_Far` from 12 m, and only the near ones cast a shadow.

- **Clips:** `Freeze`, then the loop, and `Bump` once when somebody runs into him after freezing. The pop stands for 1 second, so the loop is short. F1 makes it longer.
- **Flavour:** one of three at random, but not the one of the nearest pop that still stands. The pieces have the pop's flavour.
- **He turns towards the camera** by up to 30° when he freezes.
- **F1, page Endless:** the real pop or the bar of ice, the flavour, how long it stands.
- **Not yet:** the frozen face and a size of its own. The three faces of [`surfers/faces`](../../surfers/faces) aren't in the game at all: they need a new node in the crowd's material, which every surfer and enemy uses, so they are a job of their own. The paint has the colour map only, because the crowd's material has no roughness map.

**Not done:** Nobody has seen it on a real graphics card, and there are no collision shapes. In the first frames of `Freeze` the surfer is squashed flat with the ice, so start the splash effect at the same time. When a big piece rolls over on the ground, a corner can go up to 0.2 m into it. The hands move a little inside their frost cuffs.

## Rebuild

Everything runs without a graphics card, with Blender as a Python module (`pip install bpy pillow numpy`, tested with 5.3.1). Run from this folder.

```sh
python source/paint.py                    # both maps
python source/surfers.py                  # surfer-ice-pop
python source/package.py                  # ice-pop
python source/verify.py ice-pop           # also surfer-ice-pop
python source/stage.py popsicle-all 100 28 work       # also bursting
python source/studio.py 1600              # close-ups. LOD=1 or 2 shows the lighter versions
python source/film.py 640 8               # work/ice-pop.mp4
python source/pictures.py                 # small JPGs for renders/
```

For the frozen faces in the pictures, run `art/surfers/faces/source/swap.py coast` first and copy its `work/coast-1.png` to `work/` here. The scripts read `super-weapons/`, `more-weapons/`, `surfers/`, `bosses/`, `hero-buggy/` and the coast map.
