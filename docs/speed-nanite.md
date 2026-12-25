# What Nanite draws, what it doesn't, and what could still switch

For `towers_35` and `merged_crowd`, the two heaviest moments on the coast. From an agent in the cloud, 25 December, on `next` at 2846e9c5. **Nothing was changed.** The cloud has no graphics card, so everything here is counted from the game and its models, and no time is.

Nanite is Unreal's way to draw solid models: it picks the triangles itself and needs hardly any drawing orders, no matter how many pieces there are.

## The short version

1. **The plants are the one switch worth making, and it's built already.** `OnePlants` (F1) is off, because nobody has looked at the coast's hill with it on a real graphics card. The plants need about 120 orders per picture in both scenes, more than a third of all that Nanite doesn't take.
2. **Joining the ground's materials gains next to nothing and changes how cars grip.** Not recommended.
3. **Everything else without Nanite has a reason to stay as it is.** It has holes, it's see-through, its points move, or Nanite was tried and looked worse.

## Drawn without Nanite

Orders per picture in the main pass, for moving things (motion), and for a shadow pass that draws everything afresh. With look 1 the shadows of still things are kept, so that last number doesn't come in every picture. Triangles are what the camera's versions of the models have, in thousands.

Coconuts and the thrown springboard are left out, 2 orders each. The water tank isn't in the sums either: it's drawn by Nanite on the PC. The cloud doesn't have those models and counts 48 orders for it. Sorted by what a switch could gain.

| What | `towers_35`: main / motion / shadow | `merged_crowd` | Triangles, thousands | Why not Nanite | Could it switch without a visible change? |
|---|---:|---:|---:|---|---|
| **Plants** | 48 / 48 / 24 | 46 / 46 / 24 | 101 and 12 | Ordinary models with lighter versions, moved by the wind | **Probably yes, and it's built:** `OnePlants`. On the Mac it took Redwater's plants from 70 orders to 0 and 1.5 ms off the picture. The far flowers that went missing are fixed, but were only checked in pictures without Nanite |
| Still tower parts with glass (`O6_Battery`, `S3_Neck`) | 19 / 0 / 19 | 0 / 0 / 2 | Up to 48 | See-through glass or water sits in the same model as solid parts | Only after cutting the glass out in Blender. The solid half could then also go into the tower's one mesh, which is simpler than Nanite |
| Towers as one mesh | 10 / 10 / 10 | 1 / 1 / 8 | 177 and 42 | Their paint moves every part by a picture of the pose | Nanite can move points, but it has to be told how far they may go, and arms and heads go far. Too far costs more, too little cuts parts off. An experiment, not a switch |
| Weapons | 4 / 3 / 0 | 49 / 49 / 2 | 3 and 76 | Holes for fading in front of the camera, points that move, some glass | No. Holes and moving points are what Nanite is slowest at |
| Surfers and bosses | 12 / 12 / 0 | 16 / 16 / 0 | 112 and 183 | Holes, and a picture of the pose moves every point | No, the same reason |
| The buggy | 11 / 3 / 11 | 12 / 12 / 11 | 29 and 44 here | Nanite was tried and had speckles up close | No. It has one paint and lighter versions now |
| Effects: waves, light, puffs, XP | 9 / 8 / 0 | 11 / 11 / 0 | 7 and 18 | See-through or with holes, new places in every picture | No |
| Gulls | 2 / 2 / 2 | 2 / 2 / 2 | 42 and 3 | Wings move | No, but see below |
| Sea and pools, sky, falls, glass | 5 / 4 / 0 | 2 / 1 / 0 | 91 and 83 | Unreal's water and see-through things can't be drawn by Nanite | No |

**Two things that aren't about Nanite, but showed up in the count:**

- **Resting gulls have 1,284 triangles each and flying ones 1,232.** 26 of them sit and 9 fly in `towers_35`, so the birds are about 7 in 100 of the triangles that Nanite doesn't take. A lighter version from about 40 m on would be hard to see. It's 2 orders either way, so it only helps the graphics card, and only a little.
- **In `towers_35` the towers' shadows could be the heaviest thing without Nanite:** 3 million triangles if every tower drew its nearest version. They don't always, and a tower that stands still isn't drawn again. The switch for lighter shadows is on "What costs speed" already.

## Materials that Nanite draws

Both scenes have the same 19: eleven soils and roads, seven other paints of `M_Painted`, and the leaves of the round trees.

| Materials | How they differ | Could they be one? |
|---|---|---|
| `MI_Ground_Grass`, `_Dirt`, `_Sand`, `_Mud`, and the roads' copies `_001` and `_002` (11) | **Not at all.** Every number is the same, and the colour comes from the model | The picture would be exactly the same. **But the grip wouldn't:** the car asks the material whether it drives on grass, sand, mud or dirt. It would need a second model just for driving on |
| `MI_Marine_enamel`, `MI_Salted_cedar`, `MI_Tuff_sun_bleached`, `MI_Rescue_enamel`, `MI_Signal`, `MI_Trade_clouds` (6) | Only by numbers: grain, bumps, how rough, glow, and up to where it's wet | Only if the model carried those numbers too. Cedar also tells the car that it's wood |
| `MI_Marine_enamel_Both` (1) | Drawn from both sides | No, that's a different shader |
| `MI_Canopy_wrapped_light` (1) | Leaves with holes | No |

**What it could gain:** next to nothing. The 17 one-sided paints already share one shader, so the graphics card doesn't change programs between them, only the numbers. All of Nanite's painting was 0.64 ms on the PC in the [table of parts](speed-numbers.md), and most of that is the pixels themselves, which stay. If the ground should get cheaper, `OneGround` is the better try: it reads two noise pictures instead of six in every pixel, and it's built and off too.

## For the PC

One run compares both built switches, off and on within the same run:

```
-SpeedTest=towers_35+merged_crowd -SpeedCompare=OnePlants+OneGround
```

Then one look with `OnePlants` on, from the coast's plaza at the hill behind it, above the four build spots: the far flowers must stay, and nothing may flicker while driving. If that's fine and it isn't slower, it can go on for everybody. Redwater and the dam have the most to gain, because they have more plants on the screen.

## How it was counted

`-SpeedMaterials` for the materials and triangles, `-ShadowReport` for the orders, both with a pretend graphics card that takes every order and draws nothing. The materials' numbers were read from the assets. The cloud's content is of 23 December and has none of the one-paint models except the car's.
