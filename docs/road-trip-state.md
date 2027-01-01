# Road Trip: where it stands

Being worked on since the evening of 31 December, on `claude/project-thread-9mcjwf`. It isn't merged into `next`. Everything of 13.9 is in it.

On this branch the mode is in the menu for everybody (`Ready` in `data/modes.csv`). F1 has five pages for it.

## New since the pause

- **The freeze at the first chest is gone.** The web page asked for the unlocks before the game knew where its tables are. The list of cards then stayed empty for good: a chest without a card held the trip still, and stunts, souvenirs and rules were missing the whole time. Empty tables are read again now, and a chest with nothing in it gives a level's cards.
- **Sound like a round.** Every land plays its own map's music, weapons go quiet while cards or the pause are up, and the driver has the first and the last word.
- **Hits.** Driving into a crowd shakes the car, more for a whole row. A streak of hits is called out at 10, 25, 50, 100, 200, 400 and 800 and pays XP and some boost. Stars that come right after each other climb a scale. After the cards nothing hurts for 0.8 seconds, and whoever stood at the car stumbles back.
- **The crowd no longer trembles** at 60 pictures a second.
- **Bosses.** The surfer king is about half his old size and lasts at least 36 seconds, three times as long as the others (`Size` and `Lasts` in `data/trip_bosses.csv`). The camera looks up by up to 14 degrees at tall ones. After a minute a boss runs out of breath and loses his health within 50 seconds more (the king after 90 seconds), so weak weapons no longer mean a fight of five minutes. A boss who simply stands on the car counts like his big moves now: together they take about a third of the car within 14 seconds at most. Extra tornadoes draw at most three thin jets, so Sharknado doesn't wash out the picture.
- **Trees and houses** that hide the car turn see-through.
- **Keys.** All trip pages follow the player's own keys and buttons. On a gamepad the cards use the buttons that chests in a round use.

## How the car grows

- **Sets** (`data/trip_sets.csv`). Two, four and six cards that belong together wake up something more. Tabs under the cards say what a card would make of them. Every car counts as one of its own set.
- **The driver's special** (`data/trip_specials.csv`) has its own key, the one for the first thing from the trunk in a round. Time and ramming charge it.
- **Gold.** A weapon at its last level goes on for five more, each with a choice: harder, quicker, wider or one more at a time. All twelve test drives still had something to choose at the end. Without it everything was full after 11 to 16 minutes.
- **Weapons against bosses** (`data/trip_weapons.csv`). Weapons that roll up, wrap or lead people around did almost nothing to a boss once they had learned that trick: sharks fell from 12,242 to 36 damage a second. With a boss near, those fight the way they did before it. Whatever picks a target gives him half its shots and finds him up to 48 metres ahead.
- **The Dance floor** did 43 to 63% of all damage in 8 of 12 cars. It hits the crowd for 45% of that now, and the strongest weapon is a different one in most cars.
- **Between trips.** `data/trip_awards.csv` adds a goal for every route on every level, every car, every set and every super weapon, 130 with the others. Carrying six of a set wins its badge, and every trip can start with one card of that set. The garage shows the next three goals. `play builds .. career 4 10` drives four players who start from nothing and take every new route. With today's levels they won 48 of 56 trips, even the very first ones, and had bought out the shop after 10 to 12. With the numbers below they won 22 of 40, and after ten trips 57 to 87 goals and a good part of the shop were left.
- **Effects near the car** are calmer within 6 metres of it. Nobody has seen that in Unreal yet.

`play builds .. weigh 2` weighs every weapon alone, against a boss and in the crowd. `play builds .. all 2 1320` drives whole trips with different plans.

## How hard it is

Test drives without anything from the shop:

| Driver | Won | Lasted, half of them longer than | Out before 8:30 |
|---|---|---|---|
| average | 10 of 48 | 14 minutes | 16 of 48 |
| good | 12 of 48 | 17 minutes | 4 of 48 |

With so few trips a win rate can still be off by about 12 points. The king's longer fight came after these.

The computer needs about 42 seconds for a whole trip of 20 minutes with up to a thousand people, drawing not included. So the crowd's own code isn't what makes a late trip slow.

With all of that the average driver won 10 of 12 on the coast road on medium, against 5 of 12 before. That was before bosses got the health that fits the car. With the fitted health and the newest lands, he won all 8 of 8 trips in the last measurement: bosses take about 20 to 50 seconds and the king 54 to 98. Medium is too easy for him. Suggested numbers for `data/trip_levels.csv`, each measured over 8 trips on the coast road:

| Level | Crowd | Tough | Hits | Boss | Won |
| --- | --- | --- | --- | --- | --- |
| Medium | 1.15 | 1.7 | 1.5 | 1.5 | 4 of 8 without the shop, 7 of 8 with all of it |
| Hard | 1.25 | 2.4 | 2.1 | 2 | 6 of 8 with all of the shop |

A boss's health follows what the car does to him. Hits for a share of his health chased it up, in one trip from 200 million to 4 trillion. So his health now stays within three times the first fit, and a stunt takes at most 2.5% of it in one hit.

## Open

- What a late trip costs on a real graphics card.
- Phones get slow in the browser with a thousand people.
- Nobody has checked the balance against a real player.

## How to check it

`harness/build/play tripkeys ..` tests keys, cards, screens and hits. `play trips .. <random|player|good> <how many> <seconds>` plays whole trips, the last word is seconds of a trip. Rounds and races have to give exactly the same numbers as without the mode.
