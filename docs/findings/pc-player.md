# A Windows player’s first evening

Agent review and repairs, 30 December 2026. The display and input choices here are engineering decisions. Hardware results still need the Windows package.

## What ran on the Mac

The Unreal 5.9 editor build succeeded. All runs were silent and offscreen, with temporary saves.

- **98 of 98 menu checks passed.** The mouse walk through display choice, preview and rollback passed 22 of 22 at each of 1920×1080, 3440×1440 and 3840×2160. Save and load passed 10 and 2 at 1280×720, including a simulated full disk, retry and reopening the same accented profile. F1 passed 20 of 20 and reached all 104 pages with 3,159 lines.
- **Salt Rush completed 25 of 25 capture steps** at 1280×800 with keyboard and pad hints, HUD at 120%, Calm on and shake off. Screenshots caught the game HUD showing through Settings. After hiding it, the second run showed the controls and preview clear of each other, with the race resuming and finishing.
- **36 targeted harness checks passed**, including save retries during a preview, a spare pad, held keys, focus loss during loading, blocked saves and race blur. The tools suite passed 94 checks and skipped two requiring PowerShell.
- Offscreen mode exercises the UI and its timer. It does not change a real monitor's mode. The harness supplies simulated inputs and clock readings. Windows DPI, device notifications, sound and native sleep still need hardware.

## Check controls before playing

From the repository root, with the candidate in the normal Windows package folder, run `python Game/Tools/pc_check.py controls`. This uses two new temporary profiles, no window, no sound and no input from the physical gamepad. The first run starts clean. The second uses the two changed keys and shake value from the 13.7 save-tour example. The command identifies the example in its output.

For the release check, use `python Game/Tools/pc_check.py controls --legacy-exe "path to 13.7/WipeoutBuggy.exe"`. This generates an actual 13.7 test save in a third temporary folder and uses a copy of its settings. If the builder already has a disposable stock or save-tour file, use `--legacy-settings "path to test/Settings.json"` instead. Never use the player's personal save. Add `--exe "path to candidate/WipeoutBuggy.exe"` for a different package location.

Each run checks the loaded layout, keyboard and Xbox-style acceleration, steering, boost and release, single-step page changes, one mouse setting change, building and upgrading, backing out, individual throws, pause and resume. Repeated key-down events accompany the taps. A wrong action count, a missing or incomplete result, or a failed exit fails the command. These inputs enter through Unreal's player controller. USB, Bluetooth and duplicate reports from an adapter need the physical check below.

### Two minutes with one controller

1. **20 s** — In Buttons, check that the symbols match your pad. Press right once and make sure the selection moves one place.
2. **25 s** — In a round, accelerate, steer, boost and release. Check that the buggy stops steering and boosting.
3. **25 s** — Open Build, place one tower and press one shoulder button once. Check that exactly one tier lights up and one price comes off.
4. **30 s** — Pause, swap Boost with another face button and try the new button. Choose Reset all buttons and try the original.
5. **20 s** — Disconnect the pad while driving. Check that the game pauses. Reconnect and resume once.

## Five checks on the package

From the repository root, use the package in `Game/Packaged/Windows`. To run the actual friends’ copy, append `--exe "path to the extracted WipeoutBuggy.exe"` to each command. Close any other copy first. These are hands-on checks. The launcher opens a real window and uses sound. It never switches screens, network, headphones or power by itself.

| Command | What to do and what to expect |
|---|---|
| `python Game/Tools/pc_check.py start` | On a low-memory laptop, start offline. Check the quality under Picture, change one volume and quit. It opens a second time. Check the volume and quality again. Try Low and Fast in a busy round. Note stutter, missing textures or a driver error. |
| `python Game/Tools/pc_check.py display` | On 60 and 240 Hz, try the matching cap with V-Sync off, then on, then No limit. Try 16:10, ultrawide and 4K at 150% with another monitor attached. Move a window across, check the corner buttons, free look and menu cursor, then try borderless and full screen. Leave a change unanswered for ten seconds. Accept another, preview a third and Alt+F4. It restarts once. Expect the accepted picture. |
| `python Game/Tools/pc_check.py input` | Try a round and Salt Rush. Hold gas, switch away with Alt+Tab or the Windows key, release and return. Repeat with sleep. Expect a pause until you resume and no gas afterward with automatic gas off. Plug in two pads, disconnect the idle one and then the active one. Simulate a flat battery by powering it down. Try keyboard fallback, reconnect and try a non-Xbox pad in XInput mode. Disconnect Xbox and virtual pads, then try a DualShock 4, DualSense, Switch Pro and older USB pad one at a time. Check the symbols, one action per press, diagonal directions, steering, camera, both triggers at rest and at full travel, focus changes and reconnects. Test a mouse side button and a keyboard swap on another layout, then reset Buttons. Try Calm, shake at zero and level horizon while boosting. |
| `python Game/Tools/pc_check.py audio` | Mute music and effects one at a time, including over the last 300 m of Salt Rush. Check engine and voice separately. Move focus away, switch the default Windows output and disconnect headphones. Expect the chosen levels after returning. |
| `python Game/Tools/pc_check.py blocked` | Change a setting. Expect a visible save warning and continued play. It uses a file where the save folder would go. This exercises a real write failure without changing permissions or filling the drive. |

Every command uses a fresh temporary engine folder, a profile named `Åsa Müller` and its own report destination. Input and audio start with Redwater unlocked so Salt Rush can be selected. The test deletes its own files when done. The name exercises path handling. Also try a real Windows account with accented letters. A full volume and protected folders can fail earlier, inside Windows or Unreal. Only use a disposable volume or VM for those tests.

## What the code does

| Area | Finding and action |
|---|---|
| First launch and low VRAM | The [first-start benchmark](../other-computers.md) already considers processor, GPU, pixels, graphics memory and shader support. Ultra requires at least 5,500 MB. Weaker machines get Fast, with render size down to 50%. If the measurement was interrupted, the next launch tries Fast at 75%. Low through Ultra request 500, 800, 1,400 and 2,000 MB for texture streaming, capped by VRAM. Fast starts from High. This is only the streaming pool. No new thresholds without measurements on small cards. |
| Refresh rate and shape | Physics uses 120 Hz steps, independent of the display. No limit is the default. Added 240 to 30, 60, 120 and 144, and enabled the existing FPS counter in races. A cap cannot promise that rate. Normal driving uses Unreal’s vertical field of view on wide displays. Building uses a separate camera. Race settings now shrink with their hit targets on narrower laptops. At 16:10 the preview previously covered 162 design pixels of the left panel. Windows now requests native pixels on scaled displays. |
| Display recovery | Unreal’s ApplySettings wrote the trial to its ini before the ten-second question. Now a trial only requests the viewport change. Save retries still write confirmed values. Reject, timeout or leaving restores the previous picture. Picture reset uses the same question if it changes mode or size. Other picture controls no longer resize the window. Settings read the current window on entry. Borderless shows desktop size, and picking a different resolution selects full screen. A missing fullscreen size from another monitor no longer becomes an option solely because it was in Unreal’s ini. For recovery, run `WipeoutBuggy.exe -windowed -ResX=1280 -ResY=720` from the game folder and choose a working mode in Picture. |
| Interrupted play | Both controllers already paused on loss of focus and after loading in the background. They now drop cached driving inputs, mouse look and drags, ignore background keys and detect Windows sleep by comparing uptime with awake time. Closing a menu normally still preserves intentionally held driving keys. Free look uses game-only capture. Menus release the mouse. |
| Pads and keys | Windows uses XInput. An idle pad disconnect no longer pauses the active driver when Unreal supplies distinct device IDs. A lost active pad pauses with a message. Button positions can replace face-button letters. Windows keys are by letter for WASD. Arrows work by default. Buttons supports swaps and page reset. Race camera is now listed and cannot take race item keys. System and reserved keys cannot displace gas or pause. The race reset prompt explains that round bindings reset too. |
| Audio | Separate master, music, effects, engine, driver and background settings already exist. Corrected audible floors on loops, title startup level and the final race drum layer following effects. Windows default-output changes are handled by Unreal’s audio mixer. |
| Comfort | Calm now steadies race signs and removes race motion blur, speed lines, nearby speed specks, white surfer hit flashes and Big Phony’s camera flashes. Keep the horizon level also prevents extra race lean. Shake remains separate. Red, pink and white danger colors help on the round map and edges. Race starts have numbers and GO as well as lights. HUD size runs from 80 to 120%, subject to fit. |
| Exit, disk and offline | The title confirms exit. Alt+F4 uses ordinary engine shutdown. The game drains the save writer and keeps recoverable copies. Continue uses checkpoints, not an exact mid-fight snapshot. Failed writes retry and Save and leave offers Stay, Retry or Leave anyway. Warnings now mention permissions and free space. Settings no longer says it saved after a failure. The friends’ profile is under local app data. Gameplay needs no login. F3 creates a local report for manual sharing. The ZIP guide covers missing runtimes, driver errors and startup recovery. |

## Still open

- The [Buttons page](../how-to-run.md#controls) now covers keyboard, mouse, both steering sticks, menu navigation, race items and restart. It keeps version 1 of Settings.json. Older versions can read their original keyboard and gamepad fields. Extra assignments live under `shortcuts`, which those versions preserve. If an older race would need a reassigned key, the older build gets the defaults for that device.
- Run `-MenuTest=buttons` and then `-MenuTest=buttonsload` on Coast with the same disposable `-ProfileDir`. The second launch checks the saved controls, resets them, then tries a mouse build shortcut and a new tower key in a round. In the harness, `settings_button_compatibility` checks a legacy file and `RaceControls` covers controller decoding and conflicts.
- Windows hardware verification is still needed for DirectInput. Standard layouts vary on older pads. The fallback handles one player and does not provide vibration. A monitor picker remains open. The keyboard picture is QWERTY.
- No whole-menu text zoom or complete color-vision palette. Calm reduces flashes. It does **not** ensure photosensitivity safety across all weapons, scenery and transitions.
- [F1 → PC comfort](../how-to-run.md#the-f1-menu) exercises interruption, visibility, volume and frame settings immediately. The save test `picture_confirmation`, mechanics test `RaceControls` and risk tests `any_button_after_the_gamepad_was_gone` and `window_away_before_the_level` exercise the decisions without Windows hardware.
