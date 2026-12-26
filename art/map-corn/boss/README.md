# The surf van's farm clothes

On the corn field the first boss comes back halfway. There the van wears a straw hat with cow ears, corn cobs on both exhaust pipes, and pulls a hay ride full of surfers. The wagon has no wheels: it rides on two surfboards.

![The van in its first, third and last damage step, from the front and from behind](renders/van.jpg)

- `van-corn.blend` holds only the new parts, on the van's own bones. The van itself stays in [art/bosses](../../bosses/README.md) and keeps all its moves.
- One mesh for each damage step, `SV_S0_Corn` to `SV_S3_Corn`. Seven passengers at first, fewer with every step.
- The parts have plain colours, about 100. The bake gives them the nearest colour from the van's own picture, so he stays at one paint and one draw call. Most are less than 5% off, the worst is 20%.
- With the van: 75,286 / 75,016 / 72,884 / 72,452 triangles.
- `source/build.py` builds the file with Blender's Python. `source/van_kit.py` has the parts, `source/look.py` makes the pictures.

Weak spots: the wagon hangs stiffly on the van's body, so in a tight turn it swings out like a long tail instead of following. It only looks: towers, weapons and the car hit the van, never the wagon.
