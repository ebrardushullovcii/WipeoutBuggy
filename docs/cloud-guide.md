# Working in the cloud, and handing work over

For every agent that works on this game in a cloud machine, and for those on the PC or the Mac who merge that work. The standing rules are in [AGENTS.md](../AGENTS.md).

## Who works where

| Where | Does |
|---|---|
| **PC**, agents in T3 Code | Unreal, C++, imports, packaging, test drives. They review and merge pull requests |
| **Mac**, agents in T3 Code | Blender, screens, sounds, simulations. A few Blender jobs at a time |
| **Cloud**, agents in Claude | Models, research, tables, simulations, C++ that gets compiled later on the PC |

- **Cloud work never uses the owner's PC or Mac.**
- **What exists gets finished first:** the races, the three maps, weapons and merges. New maps come after that. Details are in [decisions.md](decisions.md).
- **Agents on the PC and Mac can't see the cloud's files.** Everything they need goes into this repo or into a pull request.
- **Look on `next` and in the open pull requests first.** Somebody may already have made it.

## Handing work over

- **One pull request per topic,** on a branch of its own, against `next`. It's the one branch for everything since 24 December; `after`, `perf-all` and `together` are part of it and frozen. An agent on the PC merges it.
- **New code comes as new files.** Changes to files that are being worked on elsewhere come as a patch in the pull request, so nothing clashes. Say in the text which patch it is and what it hooks up.
- **Applying a patch on the PC** needs this, because of Windows line endings:

  ```
  git -c core.autocrlf=false apply --3way --ignore-whitespace <file>.patch
  ```

- **Everything you can see, hear or feel gets its F1 line** in the same pull request.
- **Say what was tried and what wasn't.** "Never compiled in Unreal" is useful, silence isn't.
- **Run the privacy check** before the first commit: `pip install zstandard`, then `export BLENDER_PYTHON=$(which python3)` and `git config core.hooksPath .githooks`. The repo is public, so no private paths, names or working notes.

## Models

**The quality bar** is the [Flamingo blender](../art/super-weapons-cloud/flamingo-blender) and the [Alien abduction](../art/super-weapons-cloud/alien-abduction). The owner judged both as good as the local work.

- **Only our own Blender work.** No image generators, no downloaded models, no real brands.
- **Funny, chunky and readable from far away.** One clear joke in the shape.
- **Faces:** natural mouths, with clear skin between nose and lips. Never a white or light band around a mouth, because it can look like an offensive caricature. That includes sunscreen, foam, teeth and small icons.
- **Size and axes:** one unit is one meter, Z is up, the front is −Y.
- **Lighter versions** for far away, like in the example folders. Suggested limits are in [big-crowds.md](research/big-crowds.md#limits-for-new-models).
- **Lettering:** the game's own font, `art/screens/fonts/BowlbyOne-Regular.ttf`.
- **Don't build around a certain range, speed or damage.** Those numbers still move.
- **Compare it side by side** with a finished model, same camera and light, until it holds up. Look closely at faces, eyes, hands and how clothes fit.
- **Export a GLB and import it again** as a check. Don't commit it.

**In the pull request**

- The finished `.blend`, under 100 MB and committed only once, with its source scripts and maps.
- JPG pictures under 400 KB: one in the game's setting next to a finished model, and close-ups on a plain background.
- The icon, if that kind of model has one. Weapons have eyes in their icons, effects don't.
- A README with size, pivots, clips and frames, what the game has to do, and the weak spots.
- **No changes to shared files:** `data`, `docs/game-plan.md`, `art/README.md`, `places.json`, `sounds.csv`. Write what they need into the pull request.

**Mini evolutions** live in `art/evolutions/<name>/`. They are about as big as the weapon at level 5 and have a new shape, not only a new color. Don't show the joke of the merge early. The icon is the old one in a purple ring: `python art/evolutions/tools/evolution_icon.py <old.png> <new.png>`.

**Merges** are a huge jump and may look crazy. You should still recognize the two things they come from. Good examples are the Speed Trap and the Flume of Doom in [art/merged-towers](../art/merged-towers).

**Fixing a finished model:** keep its names, sizes, attachment points and clips, so it can simply be swapped in. Show before and after.

## Blender in a cloud machine

Tested on 23 December 2026 with Python 3.13.

1. `pip install bpy==5.3.1`.
2. EEVEE and Workbench crash until you run `apt-get update` and `apt-get install libegl1 libgl1-mesa-dri mesa-vulkan-drivers libvulkan1`. After that they work, slowly.
3. Some scripts need `openvdb`. After importing `bpy`, add `site-packages/bpy/5.3/python/lib/python3.13/site-packages` to `sys.path`.
4. Use the `OPENIMAGEDENOISE` denoiser. `OPTIX` as denoiser and `METAL` as device raise errors. `OPTIX` as device is fine, Cycles then uses the processor.
5. Arial Black, Bahnschrift and Impact are missing, and may not be used: the game gets sold. Use the game's own font, or an open one from `art/lettering.py`.
6. Bake the textures and save the model in the same run. The UV layout can differ between computers.
7. **Render one picture at a time.** 1600 × 1000 takes 130 to 150 seconds on 4 cores, and the coast scene needs about 3.6 GB of memory.
8. Ready to reuse, in `art/super-weapons-cloud/alien-abduction/source`: `stage.py` puts a model on the coast, `studio.py` makes plain close-ups.

## Weapon code without Unreal

How to write a weapon is in [building-on-the-driving.md](building-on-the-driving.md#adding-a-weapon). The newer weapons are classes based on `FWeaponAct`. That code is on the branch `weapon-acts` until it reaches `main`. This is what cost time when it was written without a compiler:

- **`FWeaponAct` is a friend of `AArsenal`, your own class isn't.** Use the helpers and the public members of `Arms`.
- **`Fire()` returning false** means: ask again in 0.25 seconds.
- **`Put`, `Spot` and `ClipSeconds` accept pieces that don't exist.** Then `ClipSeconds` says 1 and `Spot` says zero. So compare every piece, clip and spot in your code with `props.json`. A wrong name shows nothing and says nothing.
- **A clip loops only if its name matches `LOOPS`** in `bake_props.py`. For the others use `FMath::Fmod(Clock(), ClipSeconds(...))`. Names can also match by accident, like `Half_Fly`.
- **Frame n of the art is at (n − 1) / 24 seconds.**
- **Axes:** Blender (x, y, z) in meters is (x, −y, z) × 100 in the game. The art faces +Y. On the car +Y is ahead and +X is left.
- **The part named in `places.json` draws itself.** To draw it yourself, bake it under another name. `WeaponCarPart.h` has the size, the pop-up and the wheels.
- **`Near()` ignores height.** Leave out who is far above or below, or you hit people under bridges.
- **`FTunePageMaker` with the name of an existing F1 page** adds lines to that page.
- **A new F1 page finds its group by itself:** from the game's tables if it's called like a tower, car, boss, weapon, map or race, or else from the words in its name and lines. `python3 harness/harness.py saves` prints which pages are in which group. If yours is in the wrong one or under "More", write `P.Group = ETuneGroup::Towers;` in the page.
- **Checking the syntax:** Claude's cloud threads have a small checker with stand-ins for Unreal's headers, in `weapon-code` in the project's shared folder. It finds typos and wrong arguments. It proves nothing about Unreal itself.
