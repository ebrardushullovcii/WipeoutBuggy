# The two postcards of the finale

They write to each other. You: "Dear Kelvin, lovely lake. Great board. You're not getting it back." He: "Dear tank owner, delicious water. I'm keeping it."

| You win, second 39.6 | Second 41.8 |
|---|---|
| ![Greetings from what's left of the giant dam](renders/you-win.jpg) | ![The results](renders/you-win-results.jpg) |

| He wins, second 9 | Then the results |
|---|---|
| ![Wish you were here. K.](renders/he-wins.jpg) | ![The results](renders/he-wins-results.jpg) |

**Open `postcards.html`** to see all four with their movement. It needs no server.

## You win

1. **39.6, the camera click:** freeze the picture and show it 1728 × 972 inside `card-frame`, with `win-words` on top. The card jumps from 111% to 100% in a third of a second. The frozen picture, blurred and darker, fills the rest of the screen.
2. **41.8:** the front shrinks to the lower left, the back slides in from the right, then the rings and passengers pop up one after the other.

**In the game the picture is the real moment,** with whatever car is on the board. `renders/you-win.jpg` uses the [bursting dam's](../pieces/dam-burst) own picture, frame 31 of `DamBurst_Break`. Its lower right has only water, that's where the words are.

## He wins

`he-wins.png` is the finished card. `king-photo.jpg` is only the picture, `lose-words.png` only the writing. Don't drop the P.S. on the back: "Don't touch my plug" is the hint for the next try.

## The pieces, in `parts/`

All PNGs are see-through and twice the size on a 1920 × 1080 screen, with 10 px of empty space around the piece (20 in the file). `he-wins` is single size, the small ones are four times the size and have no empty space.

| File | Where, at 1920 × 1080 | |
|---|---|---|
| `card-frame` | Paper 1800 × 1044 at (60, 18), window 1728 × 972 at (96, 54) | For both cards |
| `win-words`, `lose-words` | Exactly over `card-frame` | |
| `back-win`, `back-lose` | Paper 1010 × 800 at (868, 56), turned by 1.4° | Everything printed, without results |
| `ring-on`, `empty-ring` | 68 × 78, from (44, 528) on the back, one every 76 px | One per ring in `last-ride.json`, in order |
| `stamp-kip` to `stamp-june`, `empty-lift` | 68 × 78, from (44, 668) on the back, one every 76 px | One per passenger. June is number 6 |

- **Front beside the results:** 46.2% size, turned by −4°, its middle at (454, 602).
- **The game writes** the rows from (528, 334) on the back, 440 wide, one every 62 px, and the total at (528, 612). Barlow Semi Condensed and Bowlby One, as in the [screens](../../screens). Turn the text with the card.
- **Buttons:** Endless tide, Garage and Main menu after a win. Try again, Change towers and Garage after a loss.
- `king.png`, `ring.png` and `lift-*.png` are only the pictures inside other pieces.

**Not decided:** how many garage points a ring or a lift is worth. The example uses 5 each (`EACH` in `postcards.html`), added to the usual 825.

**For the F1 menu:** a button for each of the four states, the number of rings and lifts, and a "take a postcard now" button that freezes any moment of the game in the frame.

## Make it again

```
python source/king.py 100 48     # the selfie. GPU=1 uses the graphics chip
python source/photo.py
python source/faces.py           # passengers, ring and Kelvin's stamp
sh source/export.sh              # all pieces. BROWSER is any Chromium without a window
sh source/shots.sh               # pictures of the four states
```

The handwriting is ours, `source/hand.js`, the same hand that painted the dam.

**Not done:** Unreal is not tested. All writing is in English and part of the pictures.
