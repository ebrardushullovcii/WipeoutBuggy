# Landing without bouncing

A car that stands or drives slowly settles after one landing. With speed, down a hill or off a ramp, a jump is as high, long and lively as it always was.

## Where the bounces came from

1. **The new car's soft dampers.** The `Damping` column in [cars.csv](../data/cars.csv) gives a car without upgrades about half the damping of an upgraded one, and speed never mattered. After a fall on the spot the springs threw a new buggy up again, and then once more.
2. **The end of the springs' travel.** What stops the body from hitting the ground there pushed it up again too.
3. **The hop for cars on their roof.** A car that is slow and has no wheel on the ground for half a second counts as lying on its roof or side, and gets a push upward. A car at the top of such a bounce looks the same, so its bounce got higher.

## What stops them

- **For 1.2 seconds after a landing, slow cars have firm dampers** (`FBuggySim::CalmLanding`). They count in full below 14 km/h along the ground, fade out evenly up to 43 km/h, and don't count at all above that. The end of the travel doesn't push up either then. Cars whose own dampers are firmer keep them.
- **A car that is the right way up and moving up or down isn't lying around** (`ABuggyPawn::InBounce`), so it gets no hop. A car on its roof or side still does, and so does one that hangs on an edge or rubs against something. The same goes for the rivals in races.

The first hop is as high as before. Whatever throws the car up, a weapon, an item or a find, works as it did, and so does everything that counts the fall or the time in the air. On the moon nothing changes, because bouncing is what the moon is for.

## Trying it

The lines are in the F1 menu on the page about driving. "Lands without bouncing up again when it's slow" at 0 % together with "No hop for a car that is upright and in a bounce" switched off is the way it was.

The harness test `calm_landings` lets the lightest car, the first one and the heaviest hop on a flat floor, down a hill and up a ramp at five speeds, both ways, and prints a table.
