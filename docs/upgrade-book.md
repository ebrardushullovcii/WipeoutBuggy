# All upgrades on one page

The owner couldn't figure out all the upgrades and asked for one place that shows them (24 December 2026). How the page looks and works is agents' choice.

![Weapon merges, with the fire tornado picked](upgrade-book/merges.jpg)

It opens from the main menu, from the pause menu and from F1. In a round, the game waits while it's open.

| Tab | What it shows |
|---|---|
| Weapon merges | Weapon + weapon + effect = merged weapon, and what you need for it |
| Tower merges | Tower + tower = merged tower. The tab appears by itself once `merged_towers.csv` has one with `Ready` on `True` |
| Weapons | What each level brings, the new trick at level 5, and what the weapon merges into |
| Effects | The numbers of each level, the merges it opens, and the weapons it teaches a new trick |
| Towers | Both upgrade paths with their pictures and prices |
| Cars | Every car with its weapon, trick and strengths, and all levels of the four garage parts |

- **In a round** it marks what you have: a teal plate, "3/5" on a weapon that still needs levels, and a check on what's done. Merges you've started come first, and the page opens on the closest one.
- **Nothing is hidden or shown as a question mark,** because not knowing was the problem. A lock marks towers and cars that aren't unlocked yet, and a sticker marks merges you've made once.
- **Every name, number and text comes from the tables** in `data`, so the page follows the balance by itself. It only shows what has `Ready` on `True`.

## The files

| File | What's in it |
|---|---|
| `Game/Source/WipeoutBuggy/MenuBook.cpp` | The page, its F1 page "All upgrades" and its test |
| `docs/upgrade-book/hooks.patch` | The lines in existing files |

Without the patch, `MenuBook.cpp` compiles to nothing. `#define WB_UPGRADE_BOOK 1` in `MenuScreens.h` switches it on.

The main menu had no room for one more plank. **Credits** is a small button at the bottom left now, beside "Honk".

## Put it in

1. `git -c core.autocrlf=false apply --3way --ignore-whitespace docs/upgrade-book/hooks.patch`. It fits `next` at `afd90ce`.
2. Build.
3. `.\Import-Art.ps1 -Only screens`, once. It brings the pictures of the merged towers, if they aren't in yet.
4. `.\Test-Menus.ps1 -Tests book,tour,mouse`. `book` turns every tab, from the title and in a round, and takes a picture of each.
