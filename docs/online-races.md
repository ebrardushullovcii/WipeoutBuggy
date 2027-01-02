# Races with friends

**Built by agents, 2 January 2027, after the owner asked for multiplayer to be taken as far as it goes.** Which service it will use over the internet is open, see [what it costs and what works here](research/multiplayer.md).

Two to eight people race together, with Tank Chasers on the places that are left. Today that works between computers in the same home network, and wherever one can reach the other by its address. The connection over the internet with Epic is written too, and waits for the game's keys from Epic, see [over the internet](#over-the-internet).

## How it plays

- **Main menu, Races, With friends.** One player opens a race and gets a code of four letters. The others type it, or pick the race from the list, which shows every open race at home.
- **In the lobby** everybody picks a driver and a car and says when they're ready. The host chooses the course, the rules, how many Tank Chasers come along, and whether everybody gets a fully upgraded car.
- **The countdown waits** until the course has loaded for everybody.
- **In the race** the names stand over the cars. There's no pause, but the menu still opens. Nobody can start over alone.
- **Afterwards** the table fills up while the others come in. Then the host starts the next one, or all go back to the lobby. The host stays until everybody is home, because their game drives the Tank Chasers. Whoever needs much longer than the first one is out of time, so nobody waits for them.
- **Who leaves** hands their car to a Tank Chaser's brain. If the host leaves, the next player takes over, in the lobby or in the middle of a race. The next one is the first of those who still drive, and nobody who waits in the lobby. Places stay taken until the race is over.
- **Thrown out or cut off:** the game goes back to the page for friends, which says why.
- **It pays garage points** like other races, but sets no records, brings no achievements and opens no maps.

## The files

| File | Job |
|---|---|
| `RaceLink.h` | The layer between the game and whatever carries the packets: open, join, send, listen, who's nearby. **A service is one new class here**, and `IRaceLink::Make()` picks it |
| `RaceHomeLink` | The one for the home network, with plain UDP. Ports 47870 to 47877 |
| `RaceEpicLink` | The one for the internet, with Epic Online Services. Only part of the game when its keys are there |
| `RaceNet` | The online race itself: people, clock, cars, news, who decides what, leaving and taking over |
| `RaceNetCar.cpp` | What goes into a packet about a car |
| `RaceWire.h` | Writing and reading packets. A reader never reads past the end |
| `RaceTape` | Takes news that are a moment old, and calculates on from there without the car jumping |
| `MenuTogether`, `RaceTogether.cpp` | The page with the lobby, and names and results in the race |
| `RaceNetPage.cpp` | The F1 page **Race with friends** |
| `TogetherTest` | The real game plays through all of it by itself, see [trying it](#trying-it) |

`FRaceSetup` from the Race club describes the race. The host sends it as its line of text, and a game that doesn't know everything in it leaves with a reason.

## Who decides what

Every game talks to every other one. Nobody waits for the host, and the host isn't faster than the others.

| What | Who decides |
|---|---|
| A car: where it is, its boost, its health | The game of whoever drives it |
| The Tank Chasers, and the cars of those who left | The host |
| A ram | The one who rams, because they aimed at what they saw |
| Everything else that hurts: balloons, bananas, waves, bridges | The one who gets hurt, because they steered around what they saw |
| The time at the finish | The one who finishes |
| When it starts, and who was last in Last One Swims | The host |

All clocks follow the host's. Packets with cars go out 30 times a second, and when one gets lost, the next one makes up for it. News such as a hit or a finish go along with every packet until the other side says it has them. Only the distance between two times goes over the line, so it makes no difference how long a computer has been on. A new host's clock counts from the first answer on, and until then everybody's own goes on.

**When you change the race,** ask this: does something happen that only one game can know? Dice, a hit, something picked up? Then the one who decides tells the others with a `Tell...` of `FRaceNet`, and `X.bAway` says that a car belongs to somebody else. Everything that follows from the clock and the course needs nothing.

## How well it works

Robots drove Salt Rush against each other over a made-up network, with the game's own C++. The numbers say how far a car stands from where it really is, for the players who look at it.

| Two players | There and back | Usually | 19 of 20 times under | Most |
|---|---|---|---|---|
| Same city | 34 ms | 2 cm | 5 cm | 58 cm |
| Same country | 67 ms | 3 cm | 10 cm | 90 cm |
| Across Europe | 116 ms | 7 cm | 22 cm | 1.0 m |
| Bad Wi-Fi, every 20th packet lost | 98 ms | 8 cm | 23 cm | 1.0 m |
| Across the Atlantic | 165 ms | 13 cm | 38 cm | 1.7 m |
| Terrible, every 10th packet lost | 240 ms | 29 cm | 85 cm | 3.1 m |

A car is about four metres long, so up to Europe nobody sees any of it. Across the Atlantic a bump may feel a little late. The biggest errors are rams: for a moment the other game doesn't know yet that its car was hit.

| More people, 50 ms one way | Usually | 19 of 20 times under | Rams that counted | Upload each |
|---|---|---|---|---|
| Eight people | 7 cm | 26 cm | 54 of 55 | 116 kbit/s |
| Four and four Tank Chasers, the host leaves | 7 cm | 28 cm | 53 of 54 | 127 kbit/s |
| Three and five Tank Chasers, one game crashes | 6 cm | 26 cm | 34 of 35 | 75 kbit/s |

In every one of these races all players saw the same order and the same times at the end. The other four courses gave numbers like these too, each driven once by two people and six Tank Chasers.

Unsteady hands make no difference: robots that steer like somebody on a keyboard, all the way or not at all, with a wrong tap now and then, gave the same numbers as the smooth ones. When one connection is cut for three seconds, the cars jump once when it's back, and the race still ends the same for both.

**In the real game** two copies on one computer went through the menus into the lobby and drove two whole races in a row, and three copies drove one. Every copy had the same order and the same times, to the hundredth. Every ram arrived. When one copy was killed right after the start, the other took over as host and a Tank Chaser drove the car on. All of this ran in the cloud, in the editor build, slower than real time. **Nobody has held a controller yet,** and it hasn't run on Windows, a Mac or a phone.

## Over the internet

Every race becomes a lobby at Epic with the same code of four letters. The packets go straight from player to player, or over Epic's relays where a router is in the way. Players need no account: the game signs in as an unknown device when somebody opens the page, and never before. Without the internet everything stays at home as before, and a race that is open at Epic shows up in the list at home too.

**To turn it on,** on the computer that builds the game:

1. In Epic's [developer portal](https://dev.epicgames.com/portal) the game needs a product. Under its settings, add a client with the ready-made policy for games where players connect to each other (**Peer2Peer**). The policy has to allow Connect, Lobbies and P2P.
2. Write the five values into `Game/Online/epic.txt`, each on a line of its own: `Product=`, `Sandbox=`, `Deployment=`, `Client=`, `Secret=`. Git ignores that folder. **They never go into this repo,** and not into a pull request or a screenshot either.
3. Add the plugin `EOSShared` to `Game/WipeoutBuggy.uproject` and build. It comes with Unreal. Without the file the game doesn't contain any of Epic's code.

A client's secret ends up inside every copy of a game that uses Epic, so it isn't a password. The policy decides what a player's game may do with it, so it must allow nothing more than the three above.

**What's tested:** the code compiles in Unreal 5.9. Against a stand-in for Epic's service, games in six processes found each other by code, met everybody, went on after the host left, let somebody new in through the new host, and stayed at home when offline. **Not tested:** Epic itself. That needs the keys, and then two computers in two different homes. The first thing to look at is whether the policy lets a device sign in, `LogRaceEpic` in the log says so.

## Trying it

- **Two people at home:** both start the game and choose **Races**, then **With friends**. Windows asks once whether the game may use the network, and both have to say yes.
- **Alone on one PC:** start the game twice. The F1 page **Race with friends** then makes the connection as bad as you like.
- **The real game by itself:** start it once with `-Together=host` and once more with `-Together=join`, both with `-TogetherPeople=2 -TogetherOut=<folder>` and a `-ProfileDir` of their own. It goes through the menus, races, takes pictures, and writes `together.txt`. `-TogetherRaces=2` races twice, `-TogetherPace=<folder>` lets a slow computer take its time, `-TogetherLeave=30` leaves after half a minute, and `-TogetherCut=30` stops dead.
- **In the harness:** `build/play net .. maps SaltRush players=4 rivals=4 delay=50 uneven=10 lost=0.01`. With `home` instead of the course it tries the real home network. `online_races.py` runs many and measures, and `online_film.py` makes a film from above.
- **Epic's stand-in:** `make epic EOS=<Unreal>/Engine/Source/ThirdParty/EOSSDK/SDK/Include`, then `build/play-epic net .. maps epic`. The headers come with Unreal and stay there.

## What's missing

- **The internet for real.** The game's product at Epic, which needs the owner, and a first try between two homes. Friends on Steam's list can come later, as one more class like `RaceEpicLink`.
- **Somebody without the internet can't join a race that is open at Epic,** even in the same home. When the host is offline too, it works. The game says so right away.
- **Your internet address** is visible to the others in a race when the connection is direct. Epic can send everything over its relays instead (`EOS_P2P_SetRelayControl`), which takes a little longer. With friends and a code I left it direct.
- **On an iPhone** the search at home needs Apple's permission for multicast, which has to be asked for. Typing an address works without it.
- **Other people's engines are silent.** Their cars make the Tank Chasers' sounds.
- **Cheating is possible** for somebody who changes their own game.
- **F1 changes to the driving** aren't told to the others. Their picture of your car is then corrected more often.
- **If one player loses only the host** and nobody else does, that game takes somebody else for the host. Both races go on, but no longer as one. I've never seen it happen in a test, and I haven't tried to provoke it.
