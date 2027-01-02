# Tower Defense — Job 11: Every Word

- **Branch:** `tide-jobs/11-every-word-vm3`
- **Base commit:** `9ecd36d3fc97d6db4b5ae91fb151c026e141418d` (`origin/claude/project-thread-u5ix0m`)
- **Code edits tip:** `584dac43` (14 small commits across 11 allowed `Tide*.cpp` files)
- **Hands-off files (NOT edited; exact `file:line` proposals in Section 2):** `TideBoard.cpp`, `TideCard.cpp`, `TidePaint.cpp`, `TideShelf.cpp`, `MenuTide.cpp`, `GameModes.cpp`, `MenuScreens.cpp`, `TideLand.cpp`.

## 1. Applied changes in allowed `Tide*.cpp` files (Old vs New)

Every player-facing string across all `Tide*.cpp` files was extracted and checked against the game rules (`TideAttack.cpp`, `TideDefense.cpp`, `TideRiders.cpp`, `TideHeroes.cpp`, `TideRules.cpp`, `TideEvents.cpp`, `TideCareer.cpp`, `TideBook.cpp`, `TideClub.cpp`) and UI box dimensions (`TideCard.cpp`, `TideBook.cpp`, `TidePaint.cpp`, `TideShelf.cpp`, `TideSchool.cpp`).

| Commit | File & line | Category | Old text | New text | Why |
|---|---|---|---|---|---|
| `73a271b8` | `TideEvents.cpp:21` | Wrong name | `Wet surfers get twice as much from Livewire.` | `Wet surfers take twice as much from Lightning.` | `Livewire` is the internal art name; players know the tower as `Lightning`. |
| `534112aa` | `TideTowers.cpp:90` | Spelling | `Nosy neighbors` | `Nosy neighbours` | Matches British spelling used across Tide (`Good neighbours`, `neighbours`, `armour`, `favourite`, `plough`, `metres`). |
| `534112aa` | `TideCrew.cpp:1456` | Spelling | `A hero's own color on the ground` | `A hero's own colour on the ground` | Matches British spelling (`Coloured` in `TideSchool.cpp:21`, `armour` in `TideCrew.cpp:1461`, `metres` in `TideWorld.cpp:524`). |
| `534112aa` | `TideCrew.cpp:1459` | Spelling | `Shots in the color of their tower` | `Shots in the colour of their tower` | Same British spelling consistency. |
| `534112aa` | `TideMarks.cpp:286` | Spelling | `Towers in their own color` | `Towers in their own colour` | Same British spelling consistency. |
| `534112aa` | `TideMarks.cpp:289` | Spelling | `Colored stages under the towers` | `Coloured stages under the towers` | Matches `Coloured places help a tower` (`TideSchool.cpp:21`). |
| `c57ca9bd` | `TideBook.cpp:72` | Grammar | `Put a %s beside a %s` (prints `Put a Max Volume beside a Whirlpool`) | `Put %s beside %s` with `Named()` omitting `a ` for character-named towers (`>= Tide::Volume`) | Fixes `"a Max Volume"` while keeping `"Put a Water cannon beside a Freezer"`. |
| `c57ca9bd` | `TideBook.cpp:93` | Grammar / bug | `Listed(V.Tough) + (V.Armour > 0 ? ", and armour stops small hits" : "")` (prints `nothing, and armour stops small hits`) | Prints `armour stops small hits` when `V.Tough == 0 && V.Armour > 0` | Breaker, Cuckoo Klaus, and Surfer king have `Tough == 0` and `Armour > 0`, which previously printed `"Shrugs off: nothing, and armour stops small hits"`. |
| `0debd482` | `TideRules.cpp:18` | Factual / unclear | `The big ones and the bosses take 45% more.` | `Big ones and bosses have 45% more health.` | `"take 45% more"` reads like they take 45% more *damage* (a buff), whereas `.Large = 1.45f` increases their health. |
| `0debd482` | `TideRules.cpp:26` | Factual + caps | `One life. No selling, no backwash, no Clamantha.` | `One life. No selling, Backwash, prizes, crates or Clamantha.` | Capitalizes `Backwash` and lists the missing `Pure` bans (no prizes, no crates). |
| `0debd482` | `TideRules.cpp:36` | Naming / caps | `The backwash starts half full.` | `The Backwash starts half full.` | Matches `Backwash` capitalization everywhere else (`TideRules.cpp:51,66`, `TideCareer.cpp:32,97`, `TideSchool.cpp:22`, `TidePaint.cpp:883`). |
| `7a091027` | `TideCareer.cpp:35` | Factual mistake | `Win without your driver beating anybody` | `Win without running anybody over with the car` | `Task::Hands` checks `Book.Rammed == 0` (`TideHeroes.cpp:291`), which only counts car rams — the driver's tower shots/tricks do not fail the job. |
| `7a091027` | `TideCareer.cpp:91` | Naming | `Comes with the first step of both sides` | `Comes with the first step of both paths` | Matches `Starter kit` (`TideRules.cpp:59`: `"first step of both paths"`) and `TideSchool.cpp:18` (`"Pick one of two paths"`). |
| `315ad6a2` | `TideRiders.cpp:47` | Pronoun mismatch | `Now everything hurts him more` | `Now everything hurts it more` | Surf van is `"it"` / `"its"` in `Visitors[Van]` (`line 33`) and `Charge` (`line 48`). |
| `75c7877b` | `TideClub.cpp:115` | Factual mistake | `What you buy here stays in every game. Stars, jobs and medals bring shells.` | `Stays in every usual game. Stars, jobs, medals and daily wins bring shells.` | Workshop upgrades are disabled in Game of the day (`TideClub.cpp:42`), and winning a daily game also awards a shell (`TideClub.cpp:32`). |
| `28f4ee5a` | `TideEvents.cpp:27` | Confusing tip | `They are letting water out of the dam. Keep clear of the middle!` | `They are letting water out of the dam. The middle floods!` | `DamOpens` has `Daze = 0` (does not knock out towers), and the very next line says `"Keep them in the middle."` |
| `28f4ee5a` | `TideEvents.cpp:30` | Unclear jargon | `The road in the lee can wait.` | `Surfers into the wind crawl, so that road can wait.` | Replaces nautical jargon `"in the lee"` with plain English. |
| `1e287523` | `TideHeroes.cpp:10` | Awkward English | `Knocks down everyone on the island, hardest the strongest` | `Knocks down everyone on the island, hardest on the strongest` | Fixes missing preposition (`hardest on the strongest`). |
| `1e287523` | `TideHeroes.cpp:24` | Incomplete tip | `Everyone is slower and takes more damage for 7 seconds` | `Grounds flyers, slows everyone and makes hits hurt more` | `Encore` case 14 (`TideHeroes.cpp:369`) also grounds all flyers for 7s (`U->Low = 7`). |
| `e40a77da` | `TideTowers.cpp:22` | Direction clash | `Sends a surfer a long way back up the path.` | `Sends a surfer a long way back down the path.` | Matches `Guides[Signpost].Does` (`TideTowers.cpp:123`: `"back down the path"`). |
| `e40a77da` | `TideTowers.cpp:72` | Misleading text | `Every tower reaches farther and sees everything` | `Every tower reaches farther and sees hidden surfers` | Grants `Sight` (cardboard boxes), not `High` (flyers). |
| `e40a77da` | `TideTowers.cpp:77` | Missing rule + long | `Carries the first eight who reach the tank back to the start, every wave` (72 chars) | `Saves the first eight surfers at the tank each wave (no bosses)` (63 chars) | `Match::Rescue` (`TideRiders.cpp:511`) ignores bosses, and 72 chars wrapped past 2 lines in `TideBook.cpp`. |
| `e40a77da` | `TideTowers.cpp:105` | Vague text | `Pays double while the tank is in trouble` | `Pays double while the tank is under half` | Exact rule in `TideAttack.cpp:901` (`Life * 2 < Full`). |
| `e40a77da` | `TideTowers.cpp:105` | Missing cap | `Every wave one tower gets its next upgrade for free` | `Every wave one upgrade up to 700 XP is free` | Exact cap in `TideAttack.cpp:912` (`Cost <= 700`). |
| `57306bb6` | `TideRules.cpp:44` | Duplicate name | `Long arms` (Prize 0) | `Long reach` | Collided with Giant fan B5 upgrade `Long arms` (`TideTowers.cpp:47`). |
| `57306bb6` | `TideRules.cpp:47` | Too long (75 chars) | `Your driver's car hits twice as hard, and the boost fills up twice as fast.` | `Your car hits twice as hard, and boost fills twice as fast.` (59 chars) | Longest prize description; tighter and punchier. |
| `57306bb6` | `TideRules.cpp:60` | Duplicate name + clunky | `Piggy bank` / `After every wave you get 6% more of the XP you saved, up to 80.` | `Savings jar` / `After every wave you earn 6% on saved XP, up to 80 XP.` | Collided with `Twists[2]` special rule `Piggy bank` (`TideRules.cpp:16`); cleaner wording. |
| `57306bb6` | `TideRules.cpp:61` | Duplicate name | `Deep breath` (Prize 17) | `Second wind` | Collided with Max Volume A1 upgrade `Deep breath` (`TideTowers.cpp:79`). |
| `57306bb6` | `TideRules.cpp:62` | Too long (73 chars) | `Surfers with less than an eighth of their health give up at the next hit.` | `Surfers under an eighth of their health fold on the next hit.` (61 chars) | Tighter and funnier. |
| `e2e5e210` | `TideWaves.cpp:108` | Duplicate name | `Avalanche` (Slippery Slope wave 35) | `Snowslide` | Collided with Slippery Slope's own island event `Avalanche` (`TideEvents.cpp:23`). |
| `2cfb8eba` | `TideTowers.cpp:62` | Too long (71 -> 78 chars) | `Ability: flush everyone in reach back to the start, even a boss halfway` | `Ability: flush everyone in reach to the start, bosses halfway` (61 chars) | `TideCard::Short()` adds +7 chars (`"You set it off: "`), pushing 71 chars past 2 lines in the 238px card box. |
| `2cfb8eba` | `TideTowers.cpp:87` | Too long (65 -> 72 chars) | `Ability: a giant beanbag under the strongest. It is not a beanbag` | `Ability: a giant beanbag on the strongest. Not a beanbag` (56 chars) | Keeps the exact deadpan joke while saving 9 chars for the 238px card box. |
| `2cfb8eba` | `TideTowers.cpp:107` | Too long (64 -> 71 chars) | `Ability: take a third of the strongest surfer, a tenth of a boss` | `Ability: take a third of the strongest, a tenth of a boss` (57 chars) | Saves 7 chars for the 238px card box. |
| `584dac43` | `TideRiders.cpp:12` | Too long (101 chars) | `Armour takes a bite out of every hit, and he puts towers out of action. Use big hits, spines or fire.` | `Armour shrinks small hits, and he knocks towers out. Use big hits, spines or fire.` (82 chars) | Wrapped to 3 lines inside the 88px tall news bar (`TidePaint.cpp:817`, width 632px at 25pt Bold holds ~92 chars in 2 lines). |
| `584dac43` | `TideRiders.cpp:13` | Too long (108 chars) | `Flies over most things. Fans blow him down, lightning strikes him, and a lighthouse burns holes in his kite.` | `Flies over most towers. Fans blow him down; lightning and lighthouses hit him too.` (82 chars) | Longest surfer tip; wrapped to 3 lines in the 88px news bar (`TidePaint.cpp:817`). |
| `584dac43` | `TideRiders.cpp:59` | Too long (47 chars, unfitted) | `Hit her hard, or she eats her way to a new ring` | `Hit her hard before she eats a new ring` (39 chars) | `TideShelf.cpp:201` draws `Stunt::Answer` unfitted inside a 620px red box. |

## 2. Proposed changes in hands-off files (NOT edited — exact `file:line`)

These files are currently being edited by another thread (`TideBoard`, `TideCard`, `TidePaint`, `TideShelf`, `MenuTide`, `GameModes`, `MenuScreens`, `TideLand`), so nothing in them was modified.

| File & line | Category | Old text / code | Proposed new text / code | Why |
|---|---|---|---|---|
| `TideShelf.cpp:108` | Grammar bug (live!) | `TEXT("%s: %d waves, %d lives"), ..., Rule.Lives ? Rule.Lives : Tide::Grades[D.Level].Lives` | `const int Lives = Rule.Lives ? Rule.Lives : Tide::Grades[D.Level].Lives;` + `TEXT("%s: %d waves, %d %s"), ..., Lives, Lives == 1 ? TEXT("life") : TEXT("lives")` | Prints **`"1 lives"`** on Game of the day whenever the special rule is `No mercy` (`Rule.Lives = 1`). |
| `TidePaint.cpp:917` | Grammar bug (live!) | `TEXT("Wave %d     %s wipeouts     %d lives left")` | `TEXT("Wave %d     %s wipeout%s     %d %s left")` (singular when `Popped == 1` or `Life == 1`) | Prints **`"1 lives left"`** when winning with 1 life (and `"1 wipeouts"`). Line 929 right below already pluralizes `wipeout%s`. |
| `TidePaint.cpp:579` | Grammar guard | `TEXT("%d waves, %d lives")` | `TEXT("%d waves, %d %s")` using `Lives == 1 ? TEXT("life") : TEXT("lives")` | Same singular guard for difficulty buttons. |
| `TidePaint.cpp:721` | Grammar | `TEXT("%s XP were left to spend. Another tower or a big upgrade could have held them.")` | `TEXT("You still had %s XP to spend. Another tower or a big upgrade could have held them.")` | `"XP were"` reads awkwardly because XP is treated as a mass noun everywhere else (`"there is XP left"`). |
| `TideBoard.cpp:393` | Factual mistake | `FString(TEXT("In the crate: a third of the Backwash"))` | `FString::Printf(TEXT("In the crate: +%d to the Backwash"), int(E.Size))` | `E.Size` is `10 * More` (`15` with Car workshop `Crates`), and `SeaAt()` drops from `30` to `26` (Tank workshop) or `20` (`Spring tide`) or `16` (both) — so a crate is frequently 1/2 to nearly a full Backwash, not a third. |
| `TideCard.cpp:109` | Factual mistake | `TEXT("Never attacks. Build her early.")` (Clamantha) | `TEXT("Doesn't attack at first. Build her early.")` | Clamantha *does* attack as soon as Loan shark B1 (`Small print`) is bought (`Guides[Bank].Side[1]` even says `"Lends you XP and starts to bite"`). |
| `TideCard.cpp:317-318` | Text overlap bug | `P.Text(T.Needs() ? FString::Printf(TEXT("Level %d"),T.Level) : FString::Printf(TEXT("Level %d, the best there is"),T.Level), At+FVector2f(148,Down), ...)` followed unconditionally by `P.Bar(At+FVector2f(300,Down+7), {250,18}, ...)` | Only draw `P.Bar(...)` when `T.Needs() > 0`, or shorten max label to `TEXT("Level %d (max)")` | At max level 12 (`!T.Needs()`), `"Level 12, the best there is"` (~295px wide from `X+148` to `X+443`) draws right on top of the XP bar (`X+300` to `X+550`). |
| `TideCard.cpp:429` | Dead UI button | `const bool bAims = !bHero || T.Star >= 0;` (always true) | `const bool bAims = bHero || T.Merge >= 0 || (T.Type != Tide::Volume && (T.Type != Tide::Bank || T.B > 0));` | Currently shows `"Aims at the first"` on Max Volume and Clamantha A, even though neither tower shoots. |
| `TideCard.cpp:220` | Different name for one thing | `TEXT("%d%% more range")` | `TEXT("%d%% more reach")` | Every other string in Tide calls it **`reach`** (`Reach`, `Reaches farther`, `Reaches 8% farther`, `Every tower reaches 10% farther`); line 220 is the lone `"range"`. |
| `TideShelf.cpp:102` | Incomplete rule | `TEXT("The same for everybody, without souvenirs. Tomorrow there's another one.")` | `TEXT("The same for everybody, without souvenirs or the workshop. Tomorrow brings another.")` | Game of the day also disables Workshop upgrades (`TideClub.cpp:42`), not just souvenirs. |
| `TideBoard.cpp:785` | Capitalization | `TEXT("Fill the backwash meter")` | `TEXT("Fill the Backwash meter")` | Consistent capitalization with `Backwash` everywhere else. |
| `TideCard.cpp:112, 364, 392` & `TideBoard.cpp:656` | Naming + digit consistency | `"Later you pick a side"`, `"Only one side goes past 2"`, `"Only one side can go past two"` | `"Later you pick a path"`, `"Only one path goes past 2"` (in all three places) | `TideSchool.cpp:18`, `TideRules.cpp:59`, and `TideCareer.cpp:91` all call upgrade branches **`paths`**, and line 364 uses digit `2` while lines 392/656 spell out `two`. |
| `TideCard.cpp:50-55` | Card wrapping / inconsistency | `Short()` replaces leading `"Ability: "` with `"You set it off: "` (+7 chars) and misses mid-sentence `"Ability: "` on Max Volume A6 (`"85% harder. Ability: more than twice as hard for a while"`) | Replace `"Ability: "` with `"Press: "` or `"Power: "` (or keep `"Ability: "`), and handle mid-string `"Ability: "` too | Adding +7 chars pushes long tier-6 lines into 14pt shrinking / 3-line overflow in the 238px card box. |
| `TideShelf.cpp:201` | Unfitted text | `F.Text(UTF8_TO_TCHAR(S.Answer), {Mid, At.Y+52*Size}, EFont::ExtraBold, 24*Size, Cream, EAlign::Center);` | `Snug(F, UTF8_TO_TCHAR(S.Answer), {Mid, At.Y+52*Size}, Box.X - 36*Size, EFont::ExtraBold, 24*Size, Cream, EAlign::Center);` | Prevents any future boss stunt answer from clipping outside the 620px red warning box. |
| `TidePaint.cpp:668, 673`, `TideCard.cpp:200`, `TideBoard.cpp:780` | Dual term (design note) | Tab/title says **`Heroes`** (`"Hero up three levels"`), while gameplay text says **`driver`** (`"Who drives for you today?"`, `"Your driver can hit them too"`, `"Driver's car"`, `"They want your driver"`, `"change drivers"`). | Worth deciding whether to keep `"Heroes"` as the roster title and `"driver"` in play, or unify on `"Drivers"` across tabs and F1. | Flagged as a naming consistency note rather than unilaterally renaming the tab. |

## 3. Additional terminology notes (left intact by design)

- **`road` vs `path`:** Islands/events/tutorial generally say **`road`** (`TideIslands.cpp`, `TideEvents.cpp`, `TideCard.cpp:271`), while tower upgrade lines say **`path`** (`TideTowers.cpp`, `TideRiders.cpp`, `TideBoard.cpp`). Because `"path"` also means an upgrade branch (`TideSchool.cpp:18`, `TideRules.cpp:59`), standardizing surfer tracks on `"road"` and upgrade branches on `"path"` (or `"side"`) would remove the double meaning if the mode owner wants a broader sweep later.
- **Repeated job names across different islands** (`Not a drop` ×5, `No tide today` ×4, `Simple tastes` ×2, `Small is beautiful` ×2, `Boss bumper` ×2, `Glue factory` ×2 in `TideCareer.cpp`) — intentional thematic job titles per island, each with its own difficulty/count target.
- **Intentional cross-category names left untouched:** `Rush Hour` (island name used in save `ScoreKey` vs Norbert B6 ability), `Encore` (DJ Coconut trick vs King's Stage event), `High noon` (Cactus Crossing wave vs Lighthouse A6), `Royal flush` (King's Stage job vs Whirlpool B6), `Pool noodles` / `Pots and pans` (waves introducing those exact surfers), and `tire` / `tires` (matches the rest of the repo's CSVs).

## 4. How it was proven

```bash
S=Game/Source/WipeoutBuggy
g++ -std=c++20 -O3 -march=native -pthread -Werror=shadow -I$S harness/tide/towers.cpp $S/Tide{Defense,Towers,Rules,Attack,Riders,Heroes,Islands,Career,Waves,Events,Shape}.cpp -o /tmp/towers11 && /tmp/towers11
```

- Compiled cleanly with `-Werror=shadow` (zero warnings, zero errors).
- `/tmp/towers11` ended with **`all checks passed`**.
- `git diff --stat 9ecd36d3 HEAD` confirmed zero edits to any of the 8 hands-off files (`TideBoard`, `TideCard`, `TidePaint`, `TideShelf`, `MenuTide`, `GameModes`, `MenuScreens`, `TideLand`).
- Pre-commit and pre-push hooks passed with `problems: 0`.

## 5. What stays unproven

- `TideBook.cpp`, `TideClub.cpp`, `TideCrew.cpp`, and `TideMarks.cpp` are Unreal-dependent UI/visual files and are not compiled by the plain C++20 `towers.cpp` harness; their edits were syntax- and type-checked by hand (including matching ternary `FString` types and checking against `FTideBoard` member names for `-Wshadow`), not compiled with UBT/MSVC.
- Visual font fit, line wrapping, and kerning of shortened strings were verified against the pixel widths and font sizes in `TideCard.cpp`, `TideBook.cpp`, `TidePaint.cpp`, and `TideShelf.cpp`, not visually inspected in Unreal screenshots.
- No gameplay rules or balance numbers were changed by this branch, so 200-game win-rate runs were not needed.
