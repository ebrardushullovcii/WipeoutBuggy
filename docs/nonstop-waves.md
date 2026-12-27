# Waves that come by themselves

The owner's wish from 23 December 2026: the waves start on their own, one after the other, and nobody has to press a button. Starting them yourself stays as a setting.

**Nobody has played it yet.** The game's own test robot played 12 whole rounds on all three maps with it, [without Unreal](harness.md). A first version compiled in Unreal 5.9.

## The rule

1. **Before wave 1 you get 20 seconds.** That's enough to look around and build the first tower. Building stops the clock.
2. **A wave counts as done** when everybody in it has landed and **at most 30% are left.**
3. **3 seconds later the next one comes.** Leaving the build view gives you at least three seconds on that countdown. Longer times stay as they were. A sign counts down and shows who comes, and from which roads. The last 3 seconds click.
4. **Whoever is left fights on** beside the new wave.
5. **Enter starts the next wave right away,** for everybody who finds even 3 seconds too long.

**Why wait until most of them are gone?** With a fixed clock, a wave you can't handle gets the next one on top, and then the round is lost minutes before it ends. Waiting for the very last surfer is the opposite: you chase one person across the island while nothing happens.

**The next wave also waits for a boss,** so two big fights never overlap. And the last wave is only won when everybody is beaten.

## What used to happen in the break

| Thing | Now |
|---|---|
| **Building, moving, selling** | Any time, as before. Building stops the world and the countdown |
| **Healing and repairs** | The break never healed anything in the game. The drive-thru, paid repairs and parking next to a tower work in the middle of a fight, so nothing is lost |
| **Next wave and its boss** | On the countdown's sign. The final boss is still shown from the start of the round |
| **"What got through"** | Two lines during the 3 seconds. They leave before the next wave's name drops in |
| **Chests on the map** | Planned per wave and stay as long as before. Touching one still pauses the game |
| **Merge offers** | Come out of chests, so nothing changes |
| **Shrines** | Can also be started in the short gap. The sandcastle's clock waits until surfers are back |
| **Storm tide and Redwater's flood** | Rise when the wave before them is done. New surfers wait at the shore until the water is up, 14 and 18 seconds later |
| **The dam's lake** | Falls for 14 seconds. Surfers on the newly opened road wait until it's down, the others come at once |
| **The dam's finale** | Starts as before. The king still has to be the last one standing |
| **Items** | A goat or grandpa goes home when the wave is done, and you get new ones when the next one starts |
| **Endless** | Swapping, selling and moving work any time, because the world stands still. Undo works until the next wave starts |
| **Saved rounds** | Saved when a wave is done and again right before the next one. The few surfers who are left aren't saved. Going on gives you the long 20 seconds, so you can find your way back in |
| **Music** | Goes down when a wave is done and comes back with the next one |
| **Robot players** | Play by the same rule. `-OwnWaves` makes them start each wave themselves, to compare with older runs |

**A small side effect:** surfers who are left over pay the XP of the wave that's on when they fall. That's a little more than their own.

## Change it

- **For players:** Settings, Comfort, "Next wave": by itself, or when I say so.
- **F1, page Round:** on or off, both times, the minimum after building, how many may be left, whether it waits for a boss, and starting the next wave right now.
- **The numbers:** `NonstopFirstSeconds`, `NonstopNextSeconds`, `NonstopAfterBuild` and `NonstopShareLeft` in [rules.csv](../data/rules.csv). The simulation reads the gap and share. Its option `nonstop: {rest: 10, left: 0.2}` tries 10 seconds and 20%, and `nonstop: false` waits for the last surfer.

## Try these first

1. **Do nothing** when a round starts. Wave 1 comes after 20 seconds.
2. **Build during the countdown.** Leave with less than a second on the clock. It should count down from three again. With ten seconds left it should still show ten.
3. **Leave a few surfers alive.** The next wave comes anyway, and the counter has both.
4. **The van in wave 8.** Wave 9 waits until it's gone.
5. **Storm tide, wave 11 on the coast:** is anybody in the water before it's up?
6. **Save and leave in the gap,** then continue.
7. **Is 3 seconds right?** It should feel like catching your breath, not like waiting.
