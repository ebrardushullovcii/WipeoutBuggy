# Final Boarding Call with its finished look, imported in the cloud

**Two parts that belong together: one commit to take, and the imported files to unpack.** Nothing has to be imported on the PC. Don't merge the whole branch, the files in this folder have no place in `next`.

- **Built on:** the airport's commit `f694a23669`, which has to be in first, because the race uses its plants. It goes onto `after` at `47eac1e3` without a clash
- **Engine:** 5.9.0, changelist 61469031. The branch name is `UE5`, because it's Epic's Linux container

## Put it in

1. **Take the commit** "Final Boarding Call's finished look": `git cherry-pick 54445e9414`. It has the look, how it's built, pictures, the new F1 page and the small changes to shared files.
2. **If shared files clash,** take everything else from the commit and use `git -c core.autocrlf=false apply --3way --ignore-whitespace from-cloud/final-boarding-call/finished-look.patch` for these. It only holds code, tools and docs.
3. **Delete these folders in `Game/Content`,** if they are there from the plain race: `Art/Race/Tracks/FinalBoardingCall`, `Art/Race/Materials/FinalBoardingCall`, `Art/Race/Plants/FinalBoardingCall`, `Art/Parts/race_FinalBoardingCall` and `Art/Parts/plants-FinalBoardingCall`. The pieces have new names.
4. **Unpack `final-boarding-call.tar` in `Game`.** It has 299 files: these first three folders and `Content/Maps/FinalBoardingCall.umap`. `new-files.txt` lists every file with its checksum.
5. **For the card in the menu,** import its picture with the stage `screens`. It's `art/race-airport/renders/1-start.jpg`.
6. **Compile.** `BoardingLook.cpp` is new.

**No other import stage has to run.** What the level borrows from the rest of the game is in `shared-files.txt`. `check_package.py` says "Everything finds its pieces", run on the list of files from the owner's PC of 24 December.

## What changes outside the race's own folder

| File | Why |
| --- | --- |
| `export_race.py` | One line, the same as in `export_art.py`: the kind of ground comes from the layer `Kind`, if there is one |
| `build_race.py` | Two lines. A race can name the tag of its invisible solid shapes (`solid_tag`), and moving parts can be without shadow (`no_shadow`). Other races come out as before |
| `build_race.py`, `build_content.py` | The same change as in Black Run's finished look (`make_light`): a race with its own sky colours gets its own sky. Without it the sky stays the coast's |
| `races/FinalBoardingCall.json` | The look, plants, sun, sky and haze |
| `BoardingLook.cpp`, new | F1 page "Final Boarding Call, the look" |
| `how-to-run.md` | One line for the F1 page |

## Checked in the cloud

- **Same race:** the driving surface, all 20 solid things, 1.28 million triangles of ground with their grip, 449 markers, the route, and the places of the plane and the containers are the same as in the plain race. `art/race-airport/look/check.py` compares two exports
- **Seen in Unreal** with a software graphics card: sky, trees, signs and paint are where they belong. Its colours aren't reliable, and it draws the road from Unreal's rough stand-in of about 256 triangles per piece, so the edges of tiles and belts are jagged there. A real graphics card draws the full road
- **18 races against 7 rivals** in Unreal on these files. Only the sky was put in after that:

| Player | Races | Your time | Your places |
| --- | ---: | --- | --- |
| careful | 6 | 2:19 to 2:32 | 1, 1, 2, 2, 1, 1 |
| average | 6 | 2:20 to 2:38 | 1, 2, 1, 1, 1, 1 |
| good | 6 | 2:10 to 2:25 | 1, 1, 1, 1, 1, 1 |

- **Of 144 cars** two got stuck, at 1,263 m and 1,795 m, and 6 times a car fell or left the road. All were put back.

**Not checked:** colours, light and frame rate in Unreal, the new F1 page by hand, and Visual Studio. The pictures in the [README of the race](../../art/race-airport/README.md) are from Blender.

## Worth a look, and not from the finished look

**You win too easily.** Even a careful robot came first in 4 of 6 races, in Down the Drain in none. The rivals may need to be faster here.

## Please measure on the PC

1. **Frame rate** at the start, at the carousel, and on the runway while the plane rolls, next to another race in the same session.
2. **The same with each switch** of the new F1 page off. Begin with the shadows of the buildings, then the trees.
3. **The plane** casts no shadow here, because it moves. The F1 page can switch it on, to see what it costs.
