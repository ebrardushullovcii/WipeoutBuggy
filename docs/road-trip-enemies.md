# What you fight in Road Trip

A Road Trip is won after 20 minutes and six bosses. After that it goes on for as long as you last. This page says who comes when, what they do and where to change it.

**The one rule to learn: boost breaks through.** Lines of people holding hands and shock waves on the ground let a boosting car pass. Everything else you drive around.

## The way to the win

Every minute has a theme, such as Fruit day or Rush hour. It says who comes and which events happen. [trip_minutes.csv](../data/trip_minutes.csv) has them all:

- `From` and `To` are the minutes a theme fits into, for a trip of 20 minutes. A longer or shorter trip stretches them.
- `Mix` is who comes, with a weight. `Crowd` and `Rate` are how many, against the usual.
- `Events` are names and the second of the minute they start in.

The last six seconds of every minute are quiet. While a boss is here, only events that can share the stage with him happen.

How dangerous everything is follows one curve, `ARoadTrip::Heat`. It climbs quickly for five minutes, then more slowly until the win, and a little quicker again after it. "Time to win" in F1 stretches the curve, the themes and the bosses together.

## Who does what

| Who | What they do | What helps |
|---|---|---|
| Surfers holding hands | A line that stands across your way | Boost through, or go around |
| A ring | Closes in around the car | Find the gap |
| Geese (`CarHunter`) | Dive at the car, bite once and wheel away. In a stampede they run straight through | Leave their lane |
| Melon dads | Throw melons at where you're going to be | Leave the circles |
| Tire rollers | Send tires down a lane | Leave the lane |
| Bulls (`TowerBreaker`) | Aim, then charge in a straight line | Turn late |
| Kite surfers | Circle overhead and swoop down | Keep turning |
| Hitchhikers | Jump on and slow the car down | Drift, jump or boost to lose them |
| Worried moms | Hand out helmets, so everybody around them takes more | Get them first |
| Cardboard boxes (`Sneak`) | Look like boxes until you're close | Shoot boxes from far away |
| Thieves | Run off with a prize | Catch them |
| Elites | One of six twists: fast, giant, bursting, drumming, throwing or stomping | Each says what helps when it arrives |

Big and dangerous kinds have a limit on how many can be around, in `FTripFoes::Most`.

## Bosses

The first comes after three minutes and the last one, the king, when it's time to win. The others are spread evenly in between. Whoever lives in the land you're in comes first, otherwise somebody you haven't met.

[trip_bosses.csv](../data/trip_bosses.csv) lists their moves in order: Charge, Slam, Rain, Dive, Swoop, Wave, Summon, Drop and Arena. Every move shows on the ground before it hits. Between two moves a boss stays about 27 metres in front of the car and faces it, and when the car passes him he leaps ahead again, so the fight stays in view. At two thirds and at one third of their health they rest less and do more of everything. A boss can't be beaten faster than "A boss lasts at least" in F1, so strong cars still see the fight.

## Endless

After the win a new danger arrives every minute and stays: beach balls from the sky, geese that never stop, one more boss at a time, ground that blows up, big waves, and rings. Their order is different each time. After six minutes they come round again, more often.

Weapons can't remove most of these, and every hit hurts 15% more than a minute before. So a strong car lasts longer, but every trip ends.

## Trying it out

The F1 page **Road Trip enemies** sends any event, elite or boss, changes the theme, and jumps to the endless part. [harness.md](harness.md#road-trip) says how test drivers play whole trips without Unreal.
