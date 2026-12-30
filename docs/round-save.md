# A round that waits

A round takes about 20 minutes. Until now, leaving it ended it. With this, the round is saved between waves, and the title offers "Continue".

It's hooked in on the branch `next`.

**How it was checked:** outside Unreal. The real code of the round, towers, building rules, merged towers, endless mode, loot, garage and menus ran with the real tables and the real ground of all three maps, on hand-written stand-ins for the engine, the crowd, the weapons in action and the drawing. Thirty random rounds on each map, full of towers in free places, on slopes and bases, merged, knocked out, sold and moved, came back the same after the game was closed and started again. All three maps go on with their own 15 waves.

The part about towers below was written after the first real build of `next`, so Unreal hasn't compiled that yet, and nobody has looked at it on a screen.

If the game closes during an ending, **Continue** starts that ending again with the winning loadout. Its checkpoint is part of the same profile write as the win. Finishing it clears the checkpoint and saves the bonus together. Starting a different round keeps the win and gives up the unfinished ending.

## If a save fails

- A completed round pays once, including when the window closes between the end of the fight and the next menu update. A practice round from a report never pays.
- The checkpoint on disk stays playable until the profile records the payout. While the profile write is blocked, a new round can update the in-memory checkpoint. Its file waits for the profile to catch up.
- If **Save and leave** fails, stay in the round, try again or leave anyway. The last option keeps the game trying while it remains open. A retry in a fight writes the last checkpoint from before the wave.
- An unexpected type in a known profile field sends the game to the next copy. Older profiles can omit fields. New fields stay intact. Damaged files are set aside before replacement. If no healthy copy exists, the game recovers the fields it can read.

## How it works

- **Saved:** map, difficulty, wave, tank, XP, the four picked towers, every tower with place, tiers, bar and health, weapons and effects with their levels, car and driver, garage levels from the start of the round, the car's health, position, motion, boost, jump and repair progress, chests, stars on the ground, a new roll already used in this wave, what was thrown out of the chests, a chest that is open with the same three signs, and the numbers for the end of the round. Endless rounds too.
- **Lucky Lou** remembers which chest sites you already visited in this defense. Saves from before this change keep the best count in the profile but have no list of sites to restore.
- **Chests come back exactly as they were:** on the same spot, for as long as they had left, and one in the air goes on falling. Those the wave still had to drop come too. A chest that floats on high water is kept where the ground is. Once a sign is in the car, a save no longer has that chest, even if the screen is still closing.
- **When:** as soon as a wave is cleared, whenever the world stops or goes on between waves (building, pausing, picking), and right before the next wave. The first save comes after wave 1. With [nonstop waves](nonstop-waves.md) a wave can be cleared while a few surfers are left. Continue keeps the remaining surfers and the countdown. Older versions ignore this extra list.
- **In the middle of a wave** nothing is saved. Whoever leaves there starts that wave again, and the question before leaving says so. This also means that quitting right before a loss replays the wave. Closing that hole would mean throwing away the round of everybody whose game crashes.
- **One round.** Every new defense asks first if another one waits. This includes going straight from a race win to the next map. “Keep saved round” returns to Continue. Only replacing the old round pays for its cleared waves.
- **Endless rewards.** The saved round remembers how many unlocks the win already gave out (`givenAtWin`). Continuing or replacing the round uses the same remaining allowance. Older saves without this field still load, with the previous default of zero.
- **Gone** when the round is won or lost, with "Start over", with a restart from F1 and with a fresh start. A copy of an old file that turns up again doesn't count, because the number of rounds that were paid doesn't fit any more. Ends of endless rounds are in that number too (`endlessPaid` in the profile), but not in the rounds played.
- **Points:** "Save and leave" pays nothing yet. The round pays once, when it ends or when another one takes its place.
- **The file** is `Round.json` beside `Profile.json`, with the same copies and the same care for broken files. Writing it happens a few times per wave, never while you fight.
- **The picture doesn't wait for the disk.** The round becomes text in the picture where it's saved, and a thread of its own writes the files (`SaveWriter.h`), one text at a time. **The profile goes the same way during a round:** challenges, stickers and what you find there. Both files are in one row, so they're written in the order they came in and neither gets ahead of the other. In the garage, at the end of a round and when leaving, the game waits for the profile too. Leaving the round, closing the game and a round that ends wait until it's written. A crash waits up to three seconds. If the game is gone in the middle of writing, the round from before or the new one comes back. The log says what each part took: `Round saved: 0.31 ms to look at it, 0.52 ms for the text …`, and the same for `Profile saved:`.
- **After an update** that no longer has the round's map, car or waves, the title lets you keep the save for a compatible version or give it up for any points it can recover. A tower whose square is gone gives its XP back. So do upgrades that aren't allowed any more. A tower whose kind is gone is lost, because nobody knows what it cost.

**For reports and pictures** the same format can also hold the middle of a wave, see [moments.md](moments.md). Those files never touch the player's own round.

## How towers come back

| What | How |
|---|---|
| On one of the map's squares | On the same square, found by its place first and by its number after that, because squares can be numbered anew |
| Anywhere else | Exactly where it stood, with its direction and the height of its base |
| Kicker's ramp and the lifeguard post | They look around before they decide how to stand. What stands around them may have changed since, so their direction and height are saved too |
| Merged towers | The two inside are saved, and which one was first, because that decides which way the merged one looks. Then they merge again. A wide base is measured again on the ground |
| Both paths past tier 2, in endless | Both, and which one the tower looks like. What F1 says about both paths doesn't matter for towers that stand already |
| Knocked out, health, savings, goal, free upgrade | As they were. In rounds from before towers had savings, the old bar becomes savings and a waiting free upgrade is still one of any size |
| Clamantha's vault, Whistler's rescue | The XP in it, and the wave from which he rescues again |
| What a merge cost and a coupon saved | Counts when the tower is sold |
| Firing order, aim and timing | A tower on a special square keeps its bonuses and remaining charge. A cannonball or snowball already in the air continues to its target |

**The finds** give what they have to give once per round: the duck, the castle, the leap, the fishing and the wheel. What was won and not handed out yet comes back, and so do the wheel's blessing and curse.

A map's own list of waves comes back too: the save has the name of the list, and the map says which one that is there.

**In endless** the reaction count and swap history come back. Undo still expires at the next wave. Free places where a tower was sold are not saved.

## The files

| File | What's in it |
|---|---|
| `Game/Source/WipeoutBuggy/RoundSave.h`, `RoundSave.cpp` | What's saved, when, and putting it back |
| `Game/Source/WipeoutBuggy/SaveWriter.h`, `SaveWriter.cpp` | Writes the files of the round and the profile beside the game |
| `Game/Source/WipeoutBuggy/MenuContinue.cpp` | "Continue", "New round", "Save and leave", and the F1 page "Saved round" |
| `docs/round-save/hooks.patch` | The lines in existing files. They're in `next`, so this is only for looking them up |

`#define WB_ROUND_SAVE 1` in `RoundGame.h` switches it all on.

**New things in a round** have to be added to `FRoundSave::Picture` and `FRoundSave::Load`, one line each. The F1 line "Save, load and compare" finds what `Picture` knows, and looks at the towers themselves: place, direction, base, tiers, look, and whether they're knocked out.

## What to test

`.\Test-Menus.ps1 -Tests continue,tour` goes through most of it by itself. `continue` also runs when you start it without `-Tests`. `python3 harness/harness.py saves` plays every save test twice, the second time with a slow disk, and closes the game at 40 moments of one save and at 60 moments of six saves in a row.

By hand, with F1, page "Saved round":

1. Start a round. "Something to save" jumps to wave 4 with four towers, weapons, a chest and some damage.
2. "Save, load and compare" should say "All of it came back". Look at the towers: same places, same shapes, one knocked out.
3. Pause, "Save and leave". The title says "Continue" with map and wave. Close the game, start it, press Enter: you're back before wave 4.
4. Start the wave, close the game in the middle of it, start it again: the wave begins from the start.
5. Leave once more and pick "New round". After the towers page it asks, and then the points of the old round are in the garage.
6. Lose a round. "Continue" is gone, also after starting the game again.
7. Win, stay for endless, clear a wave, leave, continue.
8. Open a chest between two waves and leave: the same three signs are there again.
9. "The same with a merged tower on a slope…" builds the towers that are hardest to bring back and says which ones found room. Once in a normal round and once in endless: remember which way they look, then "Save, load and compare".
10. With a merged tower on a slope, pause and "Start over". The game goes on, and the tower is gone.
11. Look at the title at 1280×720 and 1920×1080: five rows of planks, nothing under the "Honk" key, and the words on "Continue" fit.

| F1 line | What it does |
|---|---|
| Rounds can wait | On from the start. Off: leaving and closing pay right away, as before |
| Save now | Shows what's saved, what the last one took of the picture, and what the files took |
| The files are written beside the game | On from the start. Off: the picture waits for the files, as before. Counts for the round and the profile |
| Pretend the disk is slow | Rests that many seconds before every step of a save, up to 2. Play on, or leave, or close the game meanwhile. `-SlowSaves=0.5` does the same from the start |
| Something to save | Wave 4 with towers, weapons, a chest and damage |
| The same with a merged tower on a slope, a ramp, and long paths in endless | Builds them wherever there's room around the tank, and says what it built |
| Save, load and compare | Names everything that came back different |
| Save and leave, Continue | The same as in the menus |
| Throw the saved round away | Without points |
