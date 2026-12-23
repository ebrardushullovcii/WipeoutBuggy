# All ten drivers · Wipeout Buggy

![All ten drivers around the buggy](renders/all-drivers.png)

For the title and the driver screen, 1920 × 1080. From left to right: Sir Floats, Tina Torque, Big Tuna, Nana Nitro, Captain Crumbs on the roof, Kevin the Intern, Professor Puddle, Pinchy, Lucky Lou and DJ Coconut. Everyone stands in their Garage pose.

`group.py` reads the driver files and the buggy and never changes them. Move people in the `CAST` list at the top. The last two values are the turn in degrees and the height.

```sh
blender -b -P group.py -- 100 32 CPU    # percent, samples, CPU or GPU
```
