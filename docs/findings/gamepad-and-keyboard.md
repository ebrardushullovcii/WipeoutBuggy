# The game with a gamepad, and with keyboard only

A read of every page and moment a new player meets, for four questions: can you reach and leave everything, do the hints fit what you hold, can anything get stuck, and does one press do two things.

It was read in the code on `next` at `2f4adddc`, and three repairs were tried in the Linux harness. The harness has no real keyboard or gamepad and paints no menus, so **nothing here was played with a gamepad in hand.** What only that can show is the list at the end.

File names are in `Game/Source/WipeoutBuggy/`.

## In short

- **Every page can be reached and left with a gamepad alone and with the keyboard alone.** Nothing certain was found that locks anybody in.
- **Three small things were certain and are repaired**, each with a test that fails without it: pull requests 522, 523 and 524.
- **The rest is written down below**: nine smaller things, none of them stops a first hour.
- **Two things need a decision or a new look**, not code from here.

## How it is built

Knowing this makes the rest short.

- **One place sorts every key.** `RoundController.cpp:105` in a round and `RaceController.cpp:110` in a race. While a menu is open, every key goes to the menu and the car never hears of it. So a press that closes a menu can't also boost or throw.
- **Something is always selected.** Every button is a "spot", and the duck sits on one of them. If its spot goes away, it moves to the first one (`SignKit.cpp:611`). The stick, the D-pad, the arrows and W A S D all step to the nearest spot in that direction.
- **The hints follow the last thing that was used.** Any key or button press sets it (`RoundController.cpp:109`), a stick pushed past 40% counts as a gamepad, and a moved mouse in a menu counts as the keyboard. The hints redraw at once.
- **Held keys are let go when a page opens.** `MenuScreens.cpp:157`, and the car forgets its keys on pause, building and chests.
- **Chests wait 0.95 seconds** before a card can be picked, "so a pressed boost button can't do it by accident" (`LootScreen.cpp:15`).

## Repaired

| Pull request | What happened | Where |
|---|---|---|
| 522 | In a round, H shows the controls. The round kept H for that even when the player had given H to boost or anything else, so that action did nothing in a round. | `RoundController.cpp:169` |
| 523 | The result opens by itself. A stick still held over from driving, or a steering key the keyboard repeats, walked the duck off "Try again" at once. The same in a race. And B, which is drifting, led from the result to the main menu half a second before any button was drawn. | `RoundController.cpp:245`, `RaceController.cpp:163`, `MenuScreens.cpp:169` and `:208` |
| 524 | "Your gamepad is gone! Plug it back in and press any button." Only A and B did anything. | `MenuScreens.cpp:173`, `MenuResults.cpp:35` |

## Page by page

**1** is reach and leave, **2** is hints, **3** is getting stuck, **4** is one press doing two things. "Fine" means read and nothing found.

| Page or moment | 1 | 2 | 3 | 4 |
|---|---|---|---|---|
| Title, and meeting a new driver | Fine. B or Esc asks before quitting. | Fine | Fine | Fine |
| Map, difficulty, driver and car, towers, garage | Fine. LB and RB or Q and E switch pages, B goes one back, Menu moves on. | Fine | Fine | Fine. Enter on something already picked moves on, which is meant. |
| Driving in a round | Fine | Fine, but see "No button for the controls" | See "A second gamepad" and "Triggers" | Repaired: 522 |
| Building and upgrading | Fine. Right stick moves the map, triggers zoom, LB and RB walk the cards. | Fine | Fine | Space doesn't confirm here, see below |
| Chests | Fine | Fine | Fine | Fine, it waits 0.95 seconds |
| Pause | Fine | Fine | Repaired: 524 | Fine |
| Save and leave, Continue | Fine | Fine | Fine | Fine |
| Result | Fine | Fine | Fine | Repaired: 523. See also "A fresh press on the result". |
| Race, its pause and its result | Fine | Fine | See "A race says nothing when the gamepad goes" | Repaired: 523 for the stick |
| Settings, every page | Fine. Left and right change a line, A opens its list, X or R resets. | Fine. The page for buttons shows both devices. | Fine. Changing a button gives up after 5 seconds, and Esc stops it. | Fine |
| All upgrades | Fine | Fine | Fine | Fine |

## Written down, not repaired

In the order a player would notice them.

1. **No button for the controls on a gamepad.** In a round only H shows and hides them (`RoundController.cpp:169`). In free driving the Menu button does it too (`BuggyPawn.cpp:250`). A gamepad player who let the controls fade can't bring them back in a round. It needs a decision on which button, since all are taken. **Done on 25 December:** the pause page has a line "Controls" that opens the page with every button, for all devices.

2. **A fresh press on the result.** The result's buttons are there 2.1 seconds after a lost round. Somebody who still taps drift or boost then starts the next round with Space, Enter or A, or goes to the main menu with B, without having seen the result (`MenuScreens.cpp:172` and `:208`). Pull request 523 only covers the half second before the buttons are drawn. A wait like the chest's would cover more, but how long is a matter of feel. **Done on 25 December:** the result waits 0.95 seconds after it opens, like a chest. F1 has a line for it on the page First hour.

3. **A second gamepad pauses the game too.** When any gamepad is unplugged, the game pauses if the player is using one (`RoundController.cpp:71`, `RaceController.cpp:40`). It doesn't ask which one went. Nothing happens when one is plugged in.

4. **A race says nothing when the gamepad goes.** A round shows "Your gamepad is gone!". A race only pauses (`RaceController.cpp:40` calls `Stop(true)`, which shows the normal pause).

5. **Triggers have no dead zone.** The setting "Stick dead zone" is used for the sticks only (`BuggyPawn.cpp:220`). A trigger that rests at a few percent gives a little gas or brake all the time. Whether Unreal's own dead zone catches this is a question for the PC.

6. **Space confirms in some places only.** In menus, chests and the race's settings, Space picks like Enter. While building (`RoundScreens.cpp:2234`) and in the race's pause and result (`RaceScreens.cpp:572`) only Enter and A do. Space is drifting, so this may be on purpose while building.

7. **Every second quick click in a race's menus.** Unreal sends the second of two quick clicks as a double click. A round counts it (`RoundController.cpp:107`), a race doesn't (`RaceController.cpp:112`). The race's settings page does count it by itself (`RaceSettings.cpp:110`), so only the pause and the result are left, where a second click is rare.

8. **The mouse wins on a wobbly desk.** In a menu, a mouse that moves more than 1.5 pixels switches the hints to the keyboard and shows the pointer (`RoundController.cpp:237`). With a gamepad in hand and a mouse on the same sofa, the hints may flicker. It was not seen, only read.

9. **Three keys are keyboard only.** F1, F2 and F3 have no button on a gamepad. That is fine for F1 and F2. F3, "something is wrong, annoying or great", is the one friends are asked to use.

Also read and left alone: the dam's ending reads the keys by itself and not through the one place above (`FinaleEnd.cpp:159` to `:183`, `:381`). Nothing wrong was found, but it was not tried.

## For a new look, not built here

- **A button for the controls on a gamepad** (number 1), and where its hint goes.
- **F3 on a gamepad** (number 9), if friends who play with one should be able to report. A line in the pause menu would do it without a button.

## What only a real gamepad on the PC can show

For the lead agent, about ten minutes with one gamepad, and two if there are two.

1. **Unplug it in a round**, plug it back in, and press X. With pull request 524 the round goes on. Does the gamepad work at once, or does it need a second press?
2. **Unplug it in a race.** Does the pause come, and does the race go on after plugging in and pressing A?
3. **Hold the stick to one side when a round is lost**, and keep holding. With pull request 523 the duck stays on "Try again". Then do the same with D held on the keyboard.
4. **Let go of everything and watch the car** on flat ground for ten seconds, with the dead zone at its usual 16%. Does it creep or steer? Then the same with a trigger held very lightly.
5. **Switch between gamepad and keyboard while driving** and in a menu. Do the hints change on the first press, and does the mouse pointer come and go?
6. **Keep boost held while a chest opens**, and after picking a card. Does the car boost again without a new press? The code means it to: after a chest, what is still held counts right away (`RoundController.cpp:199`).
7. **Close the pause with A**, which is also boost. The car must not boost from that press.
8. **Two gamepads:** does the second one do anything in the menus or the car? Unplug the second one while playing with the first.
9. **Change a button in the settings with the gamepad**, to one that is taken, and swap. Then reset the page with X.
10. **Play one building turn with the gamepad only:** place a tower, upgrade it, and move the map with the right stick and the triggers.
