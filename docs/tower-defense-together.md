# Tower Defense for two

**Built by agents, 2 January 2027, after the owner asked for multiplayer to be taken as far as it goes.** Playing together against the surfers was the next step after [races](online-races.md). Nothing in here is decided by the owner yet.

Two people on two computers defend one island. Each has a driver and a car of their own, and both build from the same XP. Today it works between computers in the same home network, like the races. Over the internet it will use the same connection as the races, as soon as that one exists.

## Why this mode

| Mode | For two | Why |
|---|---|---|
| **Tower Defense** | **Built** | Its rules know nothing of Unreal, run in equal steps of 1/60 second and come out the same for the same orders. So two computers can play the same game and only send each other what the players do |
| **Survival** | Not now | Hundreds of surfers, pickups, towers and dice move freely in Unreal, in every picture a little differently. One computer would have to decide everything and send the crowd. That touches nearly every file |
| **The normal game** | Not now | The same as Survival, and more maps, weapons and bosses to go through |

Tower Defense also gains the most: two heads share one plan, one can build while the other drives, and there is time to talk.

## How it plays

- **Main menu, Tower Defense, With a friend.** One player opens the island they picked and begins at once. A code of four letters stands on the island until somebody comes. The friend types it, or picks the island from the list of everything open at home. They can come at any time, also in the middle of a wave.
- **One purse, one tank.** Everybody may build, upgrade, aim, merge and sell everything. Only your own last purchase can be taken back.
- **Two cars,** side by side at the start. Never the same driver twice. Each player drives their own and picks their own driver's talents. A prize is for both, and whoever is quicker picks it.
- **Either of them** sends the wave, stops the clock or makes it faster. A wave waits until nobody has a talent or prize on the table. While somebody drives, time runs at its usual speed.
- **You see each other:** the name over the car, where the friend points, and the tower in their hand.
- **The surfers are stronger,** with half again as much health. They lose that when one of the two leaves.
- **When somebody leaves,** the other one keeps the island and plays on. It doesn't matter who opened it, and somebody else can come in with the same code.
- **After the end** whoever opened the island picks the next one or the same again, and the friend comes along.
- **Nothing counts:** no stars, shells, jobs, souvenirs or book pages, and every tower is there from the start. A game of your own that waits to be continued stays as it is. Whether two should earn something together is the owner's choice.
- **Newer rules for two:** the rings on the road belong to whoever gets there first, either car clears junk, and a prize with a curse counts for both. Races between the waves are left out, because one would drive while the other one waits. Events, the journey, puzzles and drawn islands stay for playing alone.

**Alone nothing changes.** The same 2,496 games, played by robots before and after, came out the same to the last number.

## How strong the surfers are

Counted with four robots over all islands, each number is how many of 100 games were won. The first robot is a weak player, the last one a good one.

| | Easy | Medium | Hard | Storm |
|---|---|---|---|---|
| One car | 99, 100, 100 | 78, 99, 98 | 51, 97, 95 | 14, 83, 85 |
| Two cars, the same surfers | 100, 100, 100 | 98, 99, 100 | 96, 98, 99 | 64, 90, 98 |
| Two cars, 30% more health | 100, 100, 100 | 97, 98, 100 | 85, 93, 97 | 40, 82, 91 |
| Two cars, 60% more health | 100, 100, 100 | 96, 96, 96 | 69, 94, 92 | 17, 73, 88 |

So 50% more makes it about as hard as alone. A robot that plays both sides knows what the other hand is doing, so two people may find it a little harder. It's a line in F1.

## How it works

The computer that opened the island keeps the clock and never waits. It does what both players want at once and writes down at which step. The other computer plays the same game a little behind, 35 to 100 thousandths of a second, and does the same things at the same step.

- **Your own clicks show at once.** The second computer does them on the picture right away, and takes them back if the first one says no, such as when both spent the last XP.
- **Your own car answers at once too.** It is calculated ahead from where it really is, with what your hands have done since.
- **Once a second both compare** one number that stands for the whole game. If it differs, the whole game is sent again, about 2.4 KB. Different computers round a little differently, so this may happen, and nobody sees it.

| File | Job |
|---|---|
| `TideTogether` | The orders a player can give, and the whole game as bytes. Plain C++ |
| `TideFriends` | The way between the two computers: when what happens, coming in, leaving and taking over. Uses `IRaceLink` like the races |
| `TideWithFriend.cpp` | The page, the friend on the island, and the F1 page **Tower Defense with a friend** |
| `TideBoard.h` | `Do` is where everything goes through that a player does. **Something new a player can do needs an order there,** or the friend's game never hears of it |
| `FriendTest.cpp` | Two real games play together by themselves |

`Match::Seats` says how many play, `Structure::Seat` whose car it is. **A new field in `Match`, `Structure` or `Unit` has to go into `Snapshot` in `TideTogether.cpp` too.** `harness/tide/pair.cpp` finds it when one is missing and matters.

## How well it holds up

Two robots on two boards over a made-up network, 16 cases: at home, in the same city, across Europe and the Atlantic, bad Wi-Fi, 10% of all packets lost, nothing for four seconds, wrong bytes, slow computers, computers that round differently, coming in late, and either one leaving. Both always end up in the same game. A click is there for both after 63 ms at home, and after 342 ms on a terrible line. It takes up to 111 kbit/s one way and 25 the other.

## Trying it

- **By hand:** start the game on two computers in the same network, or twice on one.
- **The connection gets worse** with the lines in F1, **Race with friends**. They work for both modes.
- `harness/build/play tidefriends`: the 16 cases, about a minute and a half. `tidepair <repo>`: everything two people can do on two whole boards.
- `harness/tide/pair.cpp`: random orders by two players, and the whole game as bytes and back. The line to build it stands at its top.
- **Two real games:** start `/Game/Maps/Tide` twice, with `-TideFriend=host` and `-TideFriend=join`. More in `FriendTest.cpp`.

Tried in Unreal in the cloud, two real copies on one machine:

- **Three waves together.** They found each other by themselves in the list of islands at home, built five towers, and one of them drove. At the end both had the same wave, lives, XP, towers and wipeouts. The whole game was sent once, when the second player came in, and the two never came apart. It took about 10 kbit/s each way.
- **The one who opened it goes home** after a wave. The other one kept the towers and the XP and won the next wave alone.
- **Drawn from both sides,** from above and at the wheel.

## Not tried

- Two real computers, real Wi-Fi, and two real people.
- Windows, a Mac, an iPhone, and a controller.
- Over the internet. That waits for the game's product at Epic, as the races do.
- A whole game of 30 waves in Unreal. Without Unreal, robots have played whole games with two cars, and up to wave 23 over the made-up network.
- The version in the browser was changed so that it should still build, but it wasn't built.
