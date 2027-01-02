# Playing with friends: what it costs and what works here

**Research by agents, 2 January 2027, asked for by the owner. Nothing in here is decided.** Prices and rules were read on that day, mostly in the official pages linked below. What is built so far is in [online-races.md](../online-races.md).

## In short

- **Races are the mode to play together.** Everybody drives their own car, a race lasts a few minutes, and there are only eight cars to agree about. A working version is in the game.
- **It can cost nothing, for two players or for ten thousand.** The players' own computers run the race. A service is only needed so that friends find each other and get through their routers, and both Steam and Epic give that away.
- **Steam for the Steam version, Epic Online Services for a PC and an iPhone in one race.** Both go behind the same small layer in our code, so neither is a one-way street.
- **Eight in a race is the natural number.** The grid has eight places, and eight run well. More would need wider starts on every course first.
- **Rented servers aren't worth it.** They would be the only monthly bill, and a friendly race doesn't need a judge.

## The ways, side by side

| Way | Cost for 1,000 and 10,000 players a month | Most together | PC with iPhone | What it needs first |
|---|---|---|---|---|
| **Same network at home** | 0 and 0 | 8 in our game | Yes | Nothing. On an iPhone, Apple's permission to search the network |
| **Steam** ([lobbies](https://partner.steamgames.com/doc/features/multiplayer/matchmaking), [networking](https://partner.steamgames.com/doc/features/multiplayer/networking)) | 0 and 0 | 250 in a lobby | Not without an arrangement with Valve | The game on Steam, with the 100 dollars that every game pays once |
| **Epic Online Services** ([overview](https://dev.epicgames.com/docs/epic-online-services), [questions](https://onlineservices.epicgames.com/en-US/faq)) | 0 and 0 | 64 in a lobby | Yes | An organization and a product in Epic's developer portal. Players need no Epic account |
| **Apple Game Center** ([docs](https://developer.apple.com/documentation/gamekit)) | 0 and 0 | 16 | No, only Apple devices | The app in App Store Connect |
| **Photon Realtime** ([prices](https://www.photonengine.com/realtime/pricing)) | About 8 dollars, then 95 and more | More than we need | Yes | An account, and somebody who watches the bill |
| **Rented game servers**, such as [Edgegap](https://edgegap.com/resources/pricing) | About 12 and 120 dollars | More than we need | Yes | A server build of the game, which we don't have |

The servers' numbers are an estimate: every player drives ten races of six minutes a month, eight to a race, at 0.00115 dollars for a processor minute and 0.10 dollars for a gigabyte. Photon counts how many play at the same moment, and I guessed up to 200 and up to 500 for that.

Two more things:

- **Steam's relays hide everybody's address** and encrypt everything, also for free. Valve says it can't promise that people without Steam may always use them.
- **Hathora,** which older articles recommend for servers, closed on 5 May 2026.

## Unreal's own multiplayer, and why we don't use it here

Unreal can copy everything that moves from a server to everybody. That works for games built around it from the first day. Our cars run on a driving model of our own, 120 steps a second, and the race has its own clock and rules. Moving all of that into Unreal's way means rebuilding the driving, which everybody likes as it is.

So every game sends its own car to all the others 30 times a second, and the others calculate on from there with the same driving model. A full race of eight people needs about 120 kbit/s upload from each.

The price is trust: each game is believed about its own car. See [cheating](#cheating).

## Each way to play

| Mode | With friends | Why |
|---|---|---|
| **Races** | **Yes, built** | Few things to agree about, short, and everybody knows the rules |
| **The same round side by side** | Cheap and good | Two people play the same round with the same dice, each in their own game. Only numbers travel: wave, lives, points, and maybe a small nuisance to send over. Needs what a race already has, a lobby and some news |
| **Road Trip for two** | Later, maybe | A leg that is a race could work like today's races. The other legs are rounds, with the question of the next row |
| **Tower Defense for two** | **Yes, built** | Its rules come out the same on both computers, so only what the players do travels. See [tower-defense-together.md](../tower-defense-together.md) |
| **Survival and normal rounds for two** | A big project | Hundreds of surfers, towers, pickups and dice would have to be the same in both games. Either one game decides everything and sends the crowd, or both calculate exactly the same. Both touch nearly every file |

My pick after races and Tower Defense is **the same round side by side**. It has most of the fun of playing together for a small part of the work.

## Without any live connection

- **Ghosts of friends.** The Race club records a ghost for time trials. Steam can [attach a file to a place in a leaderboard](https://partner.steamgames.com/doc/features/leaderboards), so a friend's ghost could come with their time. It's free, nobody waits for anybody, and nobody can ruin a race. The best next step once the game is on Steam.
- **Race of the day.** It's in the Race club: same course, car and dice for everybody. It needs no server, because it follows from the date. A leaderboard on Steam or Game Center makes it a contest.
- **A race as a code.** `FRaceSetup::ToText` writes a whole race as one line, such as `WB1-SaltRush-L-7-Any-42-Classic-Salty-Any-F`, which fits into any chat. What's missing is a place to paste it.
- **Two on one PC.** A split screen draws everything twice, and the game already works hard for one picture. With one, [Remote Play Together](https://partner.steamgames.com/doc/features/remoteplay) would come for free: only one person owns the game, and a friend plays along over the internet. Worth a try when the game has speed to spare.

## When somebody leaves

Nobody loses a race because of somebody else. If a player drops out, a Tank Chaser's brain drives their car home. If the host drops out, the next player takes over in the middle of the race. Steam's lobbies do the same: when the owner leaves, somebody else becomes it.

## Cheating

With friends and a code it's a small problem, and our version doesn't solve it. Somebody who changes their own game can drive too fast or never get hurt. Broken packets were tried: the other games don't crash and the race ends with the same result for everybody, but the cars jump around.

If strangers ever race for a place on a list, let the list check the times: none faster than possible, and a ghost to go with each. Epic's [anti-cheat](https://dev.epicgames.com/docs/game-services/anti-cheat) is there for games with more at stake.

## Privacy and age

- **The game sends a driver, a car and its upgrades.** No names, no chat, no voice. Apple's [guideline 1.2](https://developer.apple.com/app-store/review/guidelines/) asks for filters, reports and blocking as soon as players can show each other something they wrote. Keep it out as long as possible.
- **A direct connection shows the other games your internet address.** At home that doesn't matter. Over the internet the relays of Steam and Epic can hide it.
- **Names from Steam or Game Center** would make the lobby nicer. They then belong in the privacy text and in the answers for the stores.
- **Age laws for app stores** are new in some American states, with more coming in 2027. Look at them again right before the release. I only found them in secondary sources.

## What only the owner can do

| For | What | When |
|---|---|---|
| Epic | The organization and the product in the developer portal. Free | Any time. The code is written and waits for it, see [online-races.md](../online-races.md#over-the-internet) |
| Steam | The game's page, with the 100 dollars | When the game goes there anyway |
| Apple | The app in App Store Connect, and the request to search the home network | With the iPhone version |

The product's numbers and keys never go into this repo, because it's public.
