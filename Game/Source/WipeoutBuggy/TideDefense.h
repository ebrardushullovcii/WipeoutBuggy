#pragma once

// Everything a match knows lives here. It uses no world time, level, pawn, profile or driving tables.
// The overhead board and the balance player call the same operations in 1920 by 1080 design pixels.
#include "TideIslands.h"
#include "TideBag.h"
#include "TideEvents.h"
#include "TideRace.h"
#include "TideQuirks.h"
#include "TideWeek.h"
#include "TideExtras.h"
#include <vector>

namespace Tide
{
	enum Kind { Cannon, Ice, Fan, Zap, Decoy, Whirlpool, Ramp, Light, Guard, Volume, Urchin, Crab, Shirt, Signpost, Bank, Kinds };
	enum Rider { Surfer, Kid, Heavy, Kite, Rubber, Leader, Mum, Carrier, Noodles, Pans, Sneak, Twins, Balloon, Roller, Lullaby, Builder, Melon, Comber, Chain, Hunter, Hitcher,
		Castle, Egg, // Left behind by others, never part of a wave.
		Van, Captain, Shark, Giant, Thermidor, Brenda, Baggage, Klaus, Gouda, King, Riders };
	// What a hit is made of. Riders are weak or tough against some of it.
	enum Harm { Water = 1, Cold = 2, Wind = 4, Shock = 8, Blow = 16, Spine = 32, Heat = 64 };
	enum Trait { Armoured = 1, Flies = 2, Hides = 4, Large = 8, Chief = 16, Stays = 32 };
	enum class Aim { First, Last, Strong, Close };
	/** How wide a rider is drawn, in design pixels. A crowd keeps its distances by it too. */
	inline float Width(int Type) { return Type >= Van ? 140.f : Type == Heavy || Type == Carrier || Type == Pans ? 86.f : Type == Kid ? 56.f : Type == Egg ? 44.f : 74.f; }
	enum class Phase { Ready, Running, Won, Lost };
	struct Kit
	{
		const char *Name, *Art, *Left, *Right, *Hint;
		int Cost;
		float Reach, Interval, Hit;
		int Harm = 0;
		bool Air = false;
		Aim First = Aim::First;
	};
	// One step on an upgrade path. With a cooldown it is an ability the player sets off.
	struct Rung { const char *Name, *Line; float Cool = 0; };
	struct Recipe
	{
		int A, B;
		const char *Name, *Art, *Line;
		float Every, Radius, Hit, Hold, Push, Slow; // Radius 0 means the whole road in reach.
	};
	struct Visitor
	{
		const char *Name, *Art;
		float Health, Pace;
		int Bounty, Leak, Traits, Weak, Tough;
		float Armour;
		const char* Tip;
		bool Is(int What) const { return (Traits & What) != 0; }
	};
	// Everything a buy button needs.
	struct Offer { const char *Title = "", *Name = "", *Line = ""; int Tier = 0, Price = 0; bool Locked = false; };
	constexpr int Merges = 14, TankLife = 20, Steps = 6, SideSteps = 2, MergeNeeds = 3, MergeCost = 250;
	constexpr float Anywhere = 3000, Shoreline = 130;
	extern const Kit Kits[Kinds+1]; // The last one stands for whichever hero is on the island.
	extern const Rung Rungs[Kinds][2][Steps];
	extern const int StepCost[Steps];
	extern const Recipe Recipes[Merges];
	// What a player reads before buying: one plain sentence for the tower and for each side, and the signs from today's rounds. Six stands for XP and five for helping other towers.
	enum Sign { ForCrowds, ForStrong, ForSlow, ForFlyers, ForFar, ForHelp, ForXp, NoSign = -1 };
	struct Guide { const char* Does; const char* Side[2]; int Sign[2], Also[2]; };
	extern const Guide Guides[Kinds];
	/** What the tower on a special square gets more of, one share for each sign: damage to ordinary riders, damage to bosses and the big ones, how much it slows, damage to flyers, range, nothing, XP. */
	constexpr float Bonus[] = { .25f, .35f, .25f, .5f, .25f, 0, .4f };
	/** The order in which a new player meets the towers. */
	extern const int Arrives[Kinds];
	// One hero per game: a driver without a car. Gets better by itself, wave after wave.
	struct Hero
	{
		const char *Name, *Art, *Line;
		int Cost;
		float Reach, Interval, Hit;
		int Harm;
		bool Air;
		Rung First, Second;
	};
	constexpr int Heroes = 9, TopLevel = 12, FirstTrick = 4, SecondTrick = 8;
	extern const Hero Cast[Heroes];
	// Special rules for a whole game, chosen next to the difficulty. The first is no rule at all.
	struct Twist
	{
		const char *Name, *Line;
		float Pay = 1, Large = 1, Pace = 1;
		int Lives = 0, Most = 0;
		int Purse[Levels] = { 0, 0, 0, 0 }; // All the XP there is, when it isn't zero.
		unsigned Banned = 0;             // One bit for each kind of tower.
		bool Nonstop = false, Boxes = false, Dip = false, Parade = false, Pure = false;
		/** For islands a player drew: the XP at the start when it isn't the level's own, the highest step a tower gets to, and nobody merges. */
		int Coins = -1, Roof = Steps;
		bool Apart = false;
	};
	constexpr int Twisted = 13;
	/** The one after the last is what a player has set for an island of their own. */
	extern const Twist (&Twists)[Twisted+1];
	Twist& DrawnRule();
	// Small things from earlier trips. Each comes with enough stars and then helps in every game.
	enum class Gift { Clover, Duck, Socks, HotDog, Trophy, Stopwatch, Fish, Tire, Hourglass, Sandcastle, FlipFlop, Ring };
	struct Souvenir { const char *Name, *Art, *Line; int Stars; };
	constexpr int Souvenirs = 12;
	extern const Souvenir Shelf[Souvenirs];
	// After every fifth wave the player picks one of three, for the rest of the game.
	enum class Prize { Arms, Overtime, Heavy, Bumper, Tips, Lives, Frost, Sea, Crates, Bosses, Glue, Sale, Domino, Lonely, Neighbours, Starter, Piggy, Breath, Straw, Ice, Pit, Applause, Echo, Wanted };
	struct Reward { const char *Name, *Art, *Line; };
	constexpr int Prizes = 24, PrizeEvery = 5;
	/** When all prizes are taken, a bargain brings XP instead. Then Three says Prizes. */
	constexpr int BagOfXp = 1500;
	/** How close towers stand to count as neighbours, and how near the driver's car helps. */
	constexpr float NextDoor = 175, PitReach = 210;
	extern const Reward Rewards[Prizes];
	/** One bit for each souvenir that many stars have earned. */
	unsigned Earned(int Stars);
	/** The same game for everybody on one day. Day counts from any fixed date. */
	struct Dare { int Map, Level, Play; unsigned Seed; };
	Dare Daily(int Day);
	extern const Visitor Visitors[Riders];
	// One weapon. A merged tower has two, and each keeps its own upgrades.
	struct Arm
	{
		int Type = -1, A = 0, B = 0;
		float Wait = 0, Ramp = 0, Rush = 0;
		int Shots = 0;
		unsigned Focus = 0;
		int Top() const { return A > B ? A : B; }
		int Lead() const { return A >= B ? 0 : 1; }
	};
	/** How good a tower with these upgrades is, from 0 to 10: against crowds, the strong and flyers, measured by harness/tide/towers.cpp, and its reach. */
	enum Bar { BarCrowds, BarStrong, BarFlyers, BarReach, BarCount };
	float Rate(const Arm& W, int What);
	/** What Clamantha pays after a wave. */
	int Rent(int Step);
	struct Structure : Arm
	{
		Point Pos;
		int Paid = 0, Merge = -1, Roof = Steps;
		bool bLegend = false;
		Arm Mate;
		Aim Prefer = Aim::First;
		unsigned Id = 0;
		// Special counts down to a merge's own trick, Ready to the ability, Asleep until the tower works again.
		/** In a suitcase, or the driver has somebody on the roof. */
		bool bPacked = false;
		int Riding = 0;
		float Kick = 0, Special = 0, Ready = 0, Asleep = 0, Hurry = 0, Loud = 0, Stored = 0;
		int Kills = 0, Caught = 0;
		// A hero: which of Cast, whose tricks (Kevin borrows them), level and how far to the next.
		int Star = -1, Role = -1, Level = 0, Learned = 0;
		/** Whose driver this is, when two play together: 0 or 1. */
		int Seat = 0;
		/** The corners still to come on the way there. */
		std::vector<Point> Turns;
		// A hero drives: where to, which way the car points (radians on the board) and how fast it goes.
		Point Goto;
		float Heading = 3.14159f, Pace = 0;
		bool bDrives = false;
		/** The player is at the wheel: gas and brake, left and right from -1 to 1, and the boost with what is left of it. Course is where the car slides to while its nose already points elsewhere. */
		bool bWheel = false, bBoost = false;
		float Gas = 0, Turn = 0, Fuel = 1, Course = 3.14159f, Bump = 0;
		/** How many surfers the player has just run over one after the other, and until when the next one still counts. */
		int Row = 0;
		float RowFor = 0;
		float Again = 0; // Counts down to the second ability, like Ready to the first.
		/** Hero talent choices at levels 3, 6 and 9 (-1 unchosen, 0 or 1), plus per-talent timer. */
		int Talent[3] = { -1, -1, -1 };
		float TalentClock = 0, TalentCool = 0;
		bool HasAnyTalent() const { return Talent[0] >= 0 || Talent[1] >= 0 || Talent[2] >= 0; }
		int Needs() const { return Level >= TopLevel ? 0 : 60 * Level; }
		double Dealt = 0;
		// What neighbours give it. Match::Support fills these in.
		float Fast = 1, Strong = 1, Far = 1, Cheap = 1;
		/** Close to a bank that gives a discount. */
		bool bTip = false;
		bool Sight = false, High = false, Steady = false;
		/** One bit for each kind of special square under it, and XP from it that isn't a whole one yet. */
		unsigned Under = 0;
		/** The step each button buys its way up to by itself, or 0. */
		int Goal[2] = { 0, 0 };
		float Spare = 0;
		bool On(int Sign) const { return (Under >> Sign & 1) != 0; }
		bool Has(int What) const { return Type == What || (Merge >= 0 && Mate.Type == What); }
		float Reach() const;
		float Reach(const Arm& W) const;
		int Price(int Path) const { return Next(Path).Price; }
		Offer Next(int Path) const;
	};
	struct Unit
	{
		Point Pos;
		int Type = 0;
		/** Which of the island's roads. */
		int Way = 0;
		/** How far beside the middle of the road. */
		float Lane = 0;
		bool Washed = false;
		/** Has already chosen a way where the road forks (Quirk::Fork). */
		bool bTurned = false;
		/** Has been near a tower. Until then the first waves hurry, so that nobody waits long for the first wipeout. */
		bool bMet = false;
		/** On the island. Until then nothing reaches them, and nothing brings them back behind that line. */
		bool Ashore = false;
		/** Still in the swim ring they came with: most of every hit bounces off, until it slips off a little way up the road. */
		bool Floats = false;
		/** The furthest they have been, and their own small difference in pace, so that a group stretches out. */
		float Far = 0, Own = 1;
		/** Seconds lost here to whatever slows, holds or pushes. New ground makes up for it. */
		float Stuck = 0;
		/** 1 while fresh. Whoever is kept in one place gets stubborn and walks on, and can be held again further along. */
		float Mood() const { return Stuck < 3 ? 1.f : Stuck > 8 ? 0.f : (8-Stuck) / 5; }
		float Along = 0, Health = 1, Max = 1, Wet = 0, Slow = 0, Held = 0, Hot = 0, Flash = 0, Age = 0, Trick = 0;
		unsigned Id = 0, Pair = 0, Burner = 0;
		float Armour = 0, SlowBy = 0, Burn = 0, Weak = 0, WeakBy = 0, Shown = 0, Low = 0, Tired = 0, Spur = 1, Tilt = 0;
		// Down is a twin waiting for the other, Under a dive, Soft a moment in which everything hurts more, Side a borrowed shirt.
		/** On Gnorman's hook: goes nowhere and does nothing. */
		bool bHooked = false;
		float Down = 0, Under = 0, Soft = 0, Side = 0, SideHit = 0, Beat = 0, Lost = 0;
		int Stage = 0, Ring = 0, Purse = 0, Throws = 0;
		/** Seconds until the hero's car can hit this one again. */
		float Hit = 0;
		int Iced = 0, Boxed = 0, Worn = 0, Team = 0; // Iced 1 takes double damage, 2 also bursts. Team is what the shirt can do: 1 pompoms, 2 hand-me-downs, 4 trophies.
		unsigned Struck = 0;
		float SideFull = 0;
		bool Linked = false;
		/** What a boss is about to do (one of Move), seconds until it happens and how long that takes in all. Mark is the place on the board where it lands, MarkWide how far around it. */
		int Plan = 0;
		float Wind = 0, WindFull = 1, MarkWide = 0, MarkAlong = 0;
		Point Mark;
		/** What is still missing until the move breaks off, and how much that was at first. Hits of the driver count five times. */
		float Grit = 0, GritFull = 1;
		int Did = 0;
		/** How far somebody has left the road, and seconds on the driver's car. */
		Point Stray;
		float Rides = 0, Shakes = 0;
		/** The driver whose car somebody rides on. */
		int Host = 0;
		/** The boss of the week: which tier he is, or 0 for everybody else. */
		int Titan = 0;
		bool Is(int What) const { return Visitors[Type].Is(What); }
		bool Boss() const { return Is(Chief); }
		bool Away() const { return !Ashore || Health <= 0 || Down > 0 || Under > 0 || Side > 0 || Rides > 0; }
		bool Unseen() const { return (Boxed || Is(Hides)) && Shown <= 0; }
		bool Aloft() const { return Is(Flies) && Low <= 0; }
	};
	// Whatever lies or moves on the road. Pace above zero runs up the road, against the riders.
	enum class Item { Urchin, Sister, Snowman, Tornado, Cloud, Bus, Wave, Fridge, Butter, Swell }; // the last two are the bosses' own
	/** What bosses do. Each winds up first, and breaks off when it takes a lot of hits in that time. */
	enum Move { NoMove, Doors, Barge, Swoop, Dive, Smash, Snip, Pour, Flap, Packing, Strike, Midnight, Hop, Inhale, Plunge, Moves };
	struct Stunt { const char *Name, *Answer; float Seconds, Wide; };
	extern const Stunt Stunts[Moves];
	struct Thing
	{
		Item What;
		Point Pos;
		int Way = 0;
		float Along = 0, Life = 1, Total = 1, Size = 30, Hit = 0, Pace = 0, Beat = 0;
		int Uses = 1, Rank = 0;
		unsigned Owner = 0, Id = 0;
	};
	struct Late { int Type; float Along; int Way; };
	/** A crate that falls from the sky. The driver opens it by driving there. */
	enum class Treat { Coins, Hurry, Sea, Count };
	struct Parcel { Point Pos; Treat What; float Age = 0, Left = 45; bool Landed() const { return Age >= .95f; } };
	enum class Cue { Shot, Pop, Leak, Horn, Build, Merge, Pay, Blast, Doze, Save, Ram, Parcel, Opened, Warn, Broke, Land, Freed, Board, Hook, Splash, Cheered };
	/** A hero's car: pixels a second at full speed, and how far from its middle it hits people. */
	constexpr float DriveFast = 420, WheelFast = 330, WheelBoost = 540, DriveWide = 50, DriveHurts = 90;
	struct Effect { Cue What; Point From, To; int Type; float Life, Total; float Size = 0; /* the board has played it */ bool bHeard = false; };
	/** Through is how much of a hit gets through a swim ring, Slips the share of the road after which it's gone. */
	struct Rules { float Boldness = 1, Speed = 1, Damage = 1, Income = 1, Health = 1, Through = .25f, Slips = .3f, Squares = 1, Ram = 1, Parcels = 1, Eager = 2 /* how much faster the first three waves come up to the first tower */; bool Invincible = false; unsigned Gifts = 0; /* what the workshop has done, see TideCareer.h */ unsigned long long Shop = 0; /* the island's own event: 0 never, 1 as it is meant, 2 in every wave */ int Events = 1; /* a race after every so many waves, or 0 for none, and how much longer the medals take */ int Races = Derby::Every; float Parole = 1; /* how often a ring for the driver comes, and 0 is never */ float Rings = 1; /* how much harder the car hits with every surfer it runs over in a row, and whether driving past a dazed tower wakes it */ float Skittles = .1f; bool bHonks = true; /* how tough the boss of the week is, and how much he drinks */ float Giant = 1, Thirst = 1; };
	/** What happened in this game so far, for the jobs and the last page. */
	struct Ledger { int Leaked = 0, Most = 0, Seas = 0, Tallest = 0, Rammed = 0, Toppled = 0, Crates = 0, Merged = 0, Richest = 0, Bosses = 0; unsigned Used = 0; float Clock = 0; };
	/** Gnorman the garden gnome sits there and does nothing at all, until a boss walks past. Then he throws them back into the sea. He hides on one island, and belongs to whoever finds him. */
	struct Angler
	{
		enum { Nowhere, Hiding, InHand, Sitting };
		/** His one big moment, in seconds. They are the times of his move. */
		static constexpr float Hooks = 3.2f, Pulls = 3.9f, Hangs = 4.25f, LetsGo = 10.42f, Lands = 11.15f, Over = 12.4f, Reach = 190, Share = .33f;
		/** The island he hides on, and how many waves he needs until he is in the mood again. */
		static constexpr int Nest = 2, Rest = 3;
		int Is = Nowhere;
		Point Pos;
		unsigned Fish = 0;
		float Time = -1;
		int Again = 0;
	};
	enum class Site { Clear, Beach, Road, Occupied, Water, Loose /* no cable goes that far */, Junk /* the driver has to clear it first */ };
	class Match
	{
	public:
		/** The first of Roads, for whatever only needs the tank or one road. */
		Trail Road;
		std::vector<Trail> Roads;
		/** Keep going after the last wave. */
		bool Endless = false;
		/** Lives at the start. */
		int Full = TankLife;
		std::vector<Structure> Towers;
		/** How many people play this game, each with a driver of their own. Two meet stronger surfers, see TideTogether.h. */
		int Seats = 1;
		std::vector<Unit> Pack;
		std::vector<Effect> Effects;
		std::vector<Thing> Things;
		std::vector<Parcel> Parcels;
		Rules Tune;
		/** What a special way to play changes. Neutral in a usual game. */
		Extras More;
		Ledger Book;
		Phase State = Phase::Ready;
		int Map = 0, Level = 1, Wave = 0, Life = TankLife, Coins = 240, Popped = 0, Saved = 0, Charge = 0, Sent = 0;
		float Time = 0, Surge = -1, WaveAge = 0, Rushed = 0, Curtain = 0;
		/** Which of Twists, and what the lucky dip draws from. */
		int Play = 0;
		unsigned Banned = 0;
		void Begin(int Which, int Difficulty, int Special = 0, unsigned Seed = 77);
		/** That wave of this game, and how deep into a usual game this one would be. */
		const Set& Ordered(int Number) const;
		int Deep() const { return Wave + More.Shift; }
		// TideCurses.cpp
		/** One step stronger, or exactly this strong. */
		void Hex(Curse C, int Rank = -1);
		/** Goes on after the last wave: every fifth one brings three bargains, a prize with a curse each. */
		void GoOn();
		bool Bargaining() const { return More.Offered[0] >= 0; }
		/** How much steeper it gets after the last wave. */
		float Steep() const;
		/** Points for what was held after the last wave, the same for the same skill on every level. */
		int Score() const;
		// TideEvents.cpp: what the island does by itself.
		Happening Act;
		/** Whether that wave brings it, the seconds until it starts or -1, and the road that wave gets for it. */
		bool Stirs(int Number) const;
		float Until() const;
		int Chosen(int Number) const;
		/** Starts it right now. */
		void Stir();
		// TideQuirks.cpp: the rule some islands have of their own.
		Oddity Odd;
		/** How much farther a tower sees from there, and how much more a surfer pays there. */
		float View(Point P) const;
		float Worth(int Way, float Along) const;
		/** On a floe that is still there, far enough from its edge for a tower. */
		bool Afloat(Point P) const;
		/** The floe that drifts away after the wave with this number, or -1. */
		int Breaks(int Number) const;
		/** In the lighthouse's beam, or behind a hedge from there. Flat corn hides nobody. */
		bool Lit(Point P) const;
		bool Hidden(Point From, Point To) const;
		/** The tower that is half price before and during the wave with this number, or -1. */
		int Bargain(int Number) const;
		bool Halved(int Type) const;
		/** Whether a cable goes that far. */
		bool Plugged(Point P) const;
		/** For every tower where its power comes from: another tower, -1 and below for a socket, -1000 for nowhere. Links counts the cables to the socket. */
		std::vector<int> Cables(std::vector<int>* Links = nullptr) const;
		const Twist& Rule() const { return Twists[Play]; }
		// TideWeek.cpp: the boss of the week and the time trials. Right after Begin.
		Contest Fair;
		void Enter(const Contest& C);
		/** In a trial: sends the next wave while the last one is still walking, once all of it is there. */
		bool CanHurry() const;
		bool Hurry();
		/** The clock with the fine for every life lost, in seconds. */
		float TrialTime() const;
		/** How many lives he would drink if he were at the tank now. */
		int Thirst(const Unit& U) const;
		/** The prizes taken so far, one bit each, and the three to pick from right now, or -1. */
		unsigned Taken = 0;
		int Three[3] = { -1, -1, -1 };
		bool Won(Prize P) const { return (Taken >> int(P) & 1) != 0; }
		bool Choosing() const { return Three[0] >= 0; }
		/** For the prizes: the Backwash came back already, somebody knocks over others right now, and the lives lost when this wave began. */
		bool bEchoed = false, bTumbling = false;
		int LostBefore = 0;
		/** Other towers next door. */
		int Beside(const Structure& T) const { int N = 0; for (const auto& F : Towers) N += &F != &T && F.Star < 0 && Distance(F.Pos,T.Pos) <= NextDoor; return N; }
		int Prized() const { int N = 0; for (int I = 0; I < Prizes; ++I) N += Taken >> I & 1; return N; }
		/** Puts three on the table when one is owed. The same three for everybody in the same game. */
		bool Deal(bool bGift = false);
		void Support(); // what towers give each other
		bool Take(int Which);
		/** What the Backwash and merging need in this game. */
		int SeaAt() const;
		int Glue() const { return Won(Prize::Glue) ? MergeCost/2 : MergeCost; }
		bool Owns(Gift G) const { return (Tune.Gifts >> int(G) & 1) != 0; }
		/** Somebody in the next wave whom no tower here can hit yet, or -1. */
		int Blind() const;
		/** TideBag.cpp: how many helpers from the bag this game has had, and the lives the sandbags still catch. */
		int Helped = 0, Bags = 0;
		bool CanHelp(Helper What) const;
		bool Help(Helper What);
		/** The XP in a picnic right now. */
		int Lunch() const;
		/** The life ring has been used. */
		bool Spent = false;
		bool Allows(int Type) const { return !(Banned >> Type & 1); }
		bool Crowded() const { return Rule().Most && Built() >= Rule().Most; }
		/** What 1 XP is worth in this game. */
		float Pay() const { return Rule().Purse[Level] ? 0.f : Tune.Income * Rule().Pay * More.Pay * (Won(Prize::Tips) ? 1.12f : 1.f); }
		bool Send();
		void Advance(double Seconds);
		Site Ground(Point P) const;
		/** Close to a free special square a tower goes right onto it. */
		Point Snap(Point P) const;
		/** The special square here, or -1. */
		int Square(Point P) const;
		bool Free(int Square) const;
		int Find(Point P) const;
		int Build(int Type, Point P);
		bool Upgrade(int Index, int Path);
		/** Sets or clears a goal. False when the other side already goes past two. */
		bool Plan(int Index, int Path, int Step);
		/** Buys the cheapest next step anybody has as a goal, never on credit. Says whose, or -1. */
		int Strive();
		bool Sell(int Index);
		int RecipeFor(int First, int Second) const;
		int Fuse(int First, int Second);
		/** One bit for each tower kind that has become a legend in this game. */
		unsigned Legends = 0;
		bool CanLegend(int Index) const;
		int LegendCost(int Type) const;
		std::vector<int> LegendSacrifices(int Index) const;
		int Ascend(int Index);
		int LegendCount() const;
		bool Ring();
		// The ability of a tower that has earned one, or nothing.
		const Rung* Ability(int Index, int Slot = 0) const;
		bool Use(int Index, int Slot = 0);
		/** Every tower hurries after an ability, with that prize. */
		void Clap();
		/** Puts a hero on the island, for free: you come with a driver. Only one a game, but until the first wave another one may take over. */
		int Hire(int Which, Point P, int Seat = 0);
		/** Next hero talent tier waiting to be picked (0..2 for levels 3, 6, 9), or -1. */
		int TalentWaiting(int Seat = 0) const;
		/** Picks talent Choice (0 or 1) for Tier (0..2) once the hired hero reaches that level. */
		bool PickTalent(int Tier, int Choice, int Seat = 0);
		bool HasTalent(int Tier, int Choice) const;
		int TalentChoice(int Tier) const;
		/** Sends the hero there, over grass and road alike, straight through whoever is in the way. False without one or for a place in the sea. */
		bool Go(Point P, int Seat = 0);
		/** The player drives the hero's car, until Park. */
		void Steer(float Gas, float Turn, bool bBoost, int Seat = 0);
		void Park(int Seat = 0);
		// TideRace.cpp: the races between the waves.
		Derby Race;
		Cheer Hoop;
		/** Whether this game has races at all. */
		bool Races() const;
		/** Lights the courses, if it's time for a race. The match does it after each wave, F1 whenever it likes. */
		void Kindle(bool bNow = false);
		/** The driver goes to the start of that course. Without a car it's the match's own. False when there is no race there now. */
		bool LineUp(int Which, const Wheels* Car = nullptr);
		/** Whoever moves the car during a race says where it is. */
		void Tow(Point At, float Heading, float Pace);
		/** Gives up this try. */
		void Quit();
		void GoHome();
		/** Puts the driver at the last gate of the race, looking the way it goes on. */
		bool Back();
		/** Lets a crate fall somewhere the driver can get to, but not right beside the car. False when there is no such place. */
		bool Drop();
		/** Whether the car may be there: on land, and in nothing. */
		bool Rolls(Point P) const;
		Angler Gnome;
		/** Gnorman sits down here, once in a game. */
		bool Seat(Point P);
		/** The place on this island that is furthest from every road. */
		Point Nook() const;
		/** Open ground close to the tank, where the driver waits at first. */
		Point Door(const Structure* Beside = nullptr) const;
		/** The way a car takes from here to there, round water and towers. Ends as close as it can get. */
		std::vector<Point> Route(Point From, Point To) const;
		/** Towers that stand here, without the drivers. Those are always the last in the list. */
		int Built() const { int N = int(Towers.size()); while (N > 0 && Towers[size_t(N-1)].Star >= 0) --N; return N; }
		int Hired(int Seat = 0) const { for (size_t I = 0; I < Towers.size(); ++I) if (Towers[I].Star >= 0 && Towers[I].Seat == Seat) return int(I); return -1; }
		/** The driver closest to this place, or -1. */
		int Nearest(Point P) const;
		// TideTogether.cpp: two people in one game.
		/** A second player comes in with a driver. */
		bool Join(int Star);
		/** Somebody goes, and the other one plays on with everything that stands. */
		void Leave(int Seat);
		/** One step of the clock, a 60th of a second. Advance does the same from any time that has passed. */
		void Tick() { Step(1.f/60.f); }
		/** What a new tower of this kind costs in this game. */
		int Cost(int Type) const;
		bool Afford(int Price) const { return Coins + Credit() >= Price; }
		int Credit() const;
		bool Finished() const { return State == Phase::Won || State == Phase::Lost; }
		const Set& Next() const;
		/** The number of the next wave with a boss or mostly flyers, two to five waves from now. 0 if there is none: whoever sees it coming can build for it. */
		int Ahead() const;
		int Total() const { return Next().Count; }
		/** The wave that wins the game. */
		int Last() const { return Fair.Waves ? int(Fair.Waves->size()) : More.Waves.empty() ? WavesOn(Map,Level) : int(More.Waves.size()); }
		/** On an island with a tide: the road this wave takes, or the next one between waves. Else -1. */
		int Dry() const;
		/** Distance to the nearest road. */
		float From(Point P) const;
		/** Whether a tank stands that near. An island can have two. */
		bool NearTank(Point P, float Margin) const;
		/** How full the tank at the end of a road is, from 0 to 1, and how many lives are still in it. Both are about the only one there is, unless the road forks. */
		float Filled(int Way) const;
		/** How many tanks there are. Each stands at the end of the road with its number. */
		int Tanks() const;
		/** How far along the road the fork is. 0 without one. */
		float ForkAt() const;
		/** The way surfers take at the fork now: one of the roads, or -1 when they take turns. */
		int Thirsty() const;
		/** Somebody got to the tank at the end of that road. */
		void Spill(int Way, int Takes);
		float PaceAt(float Along, int Which = 0) const;
		bool Valid(int I) const { return I >= 0 && I < int(Towers.size()); }
		void Skip(int Number);
		/** F1 and tests: start a wave with this many of one rider only. */
		void Only(int Type, int Count);
		/** These are the ones of Only, and no usual wave. */
		bool Tries() const { return State == Phase::Running && Special.Count > 0; }
		/** Riders of that one kind, when a wave was started that way. */
		Set Special;
	private:
		friend struct Snapshot;
		friend bool HandleExtraEvent(Match& G, const Event& E, float Dt, std::vector<float>& StepStart);
		void Bend(unsigned Seed);
		// TideCurses.cpp
		bool DealBargain();
		int Swapped(int Type);
		float Shrugs(int What) const;
		void Sulk();
		void Jam();
		int Rent() const;
		float Calm = 0;
		double Leftover = 0;
		std::vector<int> Out;
		std::vector<float> Were, Start;
		std::vector<Unit*> Queue;
		int Turn = 0;
		void Step(float Dt);
		void Release();
		bool bActed = false;
		void Happen(float Dt);
		Site OddGround(Point P) const;
		void OddStep(float Dt);
		void OddEvening();
		bool OddEvent(const Event& E);
		float Gust(float Along, int Which) const;
		void Elbow(float Dt);
		void Settle(Unit& U, float From, float Dt);
		void Spawn(int Type, float Along = 0, int Which = -1);
		void EffectAt(Cue What, Point From, Point To, int Type, float Seconds, float Size = 0);
		// TideRiders.cpp
		std::vector<Late> Coming;
		unsigned Ids = 0, Dice = 77;
		float Regroup = 0;
		float Roll() { Dice = Dice*1664525u + 1013904223u; return float(Dice >> 8) / 16777216.f; }
		void Meet(Unit& U);
		void Mingle();
		void Live(Unit& U, float Dt);
		/** How fast they would go if nobody stopped them, and how fast they do. */
		float Walk(const Unit& U) const;
		float Stride(const Unit& U) const;
		void Trick(Unit& U, float Dt);
		void Daze(Point At, int By, float Radius, float Seconds, int Count);
		void Brace(Unit& U, int What, Point Mark, float MarkAlong = 0);
		void Scheme(Unit& U);
		void Land(Unit& U);
		void Break(Unit& U, bool bLoud = true);
		void Hunt(Unit& U, float Dt);
		void Fish(float Dt);
		float Closest(int Way, Point P) const;
		/** Times the damage this hit counts for breaking off a move. */
		float Grip = 1;
		void Daze(const Unit& By, float Radius, float Seconds, int Count);
		bool Fall(Unit& U);
		bool Rescue(Unit& U);
		// TideHeroes.cpp
		bool Encore(Structure& T, int Slot);
		void Drive(Structure& T, float Dt);
		void Unpack(float Dt);
		/** Its own luck, so that crates change nothing about who comes and what towers do. */
		unsigned Fortune = 4021;
		float Due = -1;
		int Falls = 0;
		unsigned Luck = 77;
		bool Shine(Structure& T);
		void Teach(Structure& T, int Points);
		float Feast = 0;
		// TideRace.cpp
		void Clock(float Dt);
		void Finish(float Took);
		void Spend();
		void Toll();
		/** Rings on the road for whoever drives while the wave is on. */
		void Root(float Dt);
		// TideTalents.cpp
		bool bAnyTalent = false;
		void TalentStep(Structure& T, float Dt);
		float TalentSpeed(const Structure& T) const;
		bool TalentKeepSpeedOnRam(const Structure& T) const;
		int TalentRamHarm(const Structure& T) const;
		void TalentRam(Structure& T, Unit& U, float Fast, float RamHit);
		float TalentCrateReach(const Structure& T) const;
		void TalentCrate(Structure& T, const Parcel& X);
		void TalentShine(Structure& T, const std::vector<Unit*>& Aimed, float P, float Reach);
		void TalentEncore(Structure& T, int Slot, float M, float Reach, const std::vector<Unit*>& All, const std::vector<Unit*>& In, Unit* Top);
		void TalentSupport();
		void TalentSupport(int Who);
		void TalentHurt(const Structure& T, int Who, Unit& U, float& Power);
		void TalentHurt(Structure* T, Unit& U, int What, float& Power);
		void TalentEvening(Structure& T);
		// TideWeek.cpp
		float Follows() const;
		void Rise(Unit& U);
		float Thick(Unit& U, int What, float Power);
		void Burst(Unit& U);
		void Loom(Unit& U, float Dt);
		void Mend(Unit* U, float Share);
		bool Gulp(Unit& U);
		void Bow(Unit& U);
		// TideAttack.cpp
		void Work(Structure& T, float Dt);
		bool Fire(Structure& T, Arm& W);
		void Perform(Structure& T);
		void PerformLegend(Structure& T);
		void SupportLegends();
		int EveningLegends();
		void Move(Thing& X, float Dt);
		void StepThings(float Dt);
		int Evening();
		Structure* Owner(unsigned Id);
		float Might(const Structure& T, const Arm& W) const;
		bool Can(const Structure& T, const Arm& W, const Unit& U) const;
		struct UnitList
		{
			static constexpr size_t Inline = 64;
			Unit* Stack[Inline];
			std::vector<Unit*> Extra;
			size_t Count = 0;
			void push_back(Unit* U)
			{
				if (Extra.empty())
				{
					if (Count < Inline) { Stack[Count++] = U; return; }
					Extra.reserve(Inline * 2);
					Extra.assign(Stack, Stack + Inline);
				}
				Extra.push_back(U);
				Count = Extra.size();
			}
			bool empty() const { return Count == 0; }
			size_t size() const { return Count; }
			Unit* front() const { return data()[0]; }
			Unit* back() const { return data()[Count - 1]; }
			void pop_back() { if (Count > 0) resize(Count - 1); }
			Unit** data() { return Extra.empty() ? Stack : Extra.data(); }
			Unit* const* data() const { return Extra.empty() ? Stack : Extra.data(); }
			Unit** begin() { return data(); }
			Unit** end() { return data() + Count; }
			Unit* const* begin() const { return data(); }
			Unit* const* end() const { return data() + Count; }
			Unit*& operator[](size_t I) { return data()[I]; }
			Unit* operator[](size_t I) const { return data()[I]; }
			void resize(size_t N)
			{
				if (N < Count)
				{
					if (!Extra.empty()) Extra.resize(N);
					Count = N;
				}
			}
			void erase(Unit** First, Unit** Last)
			{
				if (Last == end()) resize(size_t(First - data()));
				else
				{
					Unit** OutIt = First;
					for (Unit** It = Last; It != end(); ++It) *OutIt++ = *It;
					resize(size_t(OutIt - data()));
				}
			}
			operator std::vector<Unit*>() const
			{
				return Extra.empty() ? std::vector<Unit*>(Stack, Stack + Count) : Extra;
			}
		};
		UnitList Pick(const Structure& T, const Arm& W, float Reach, int Count);
		UnitList Near(Point C, float R);
		bool Spot(const Structure& T, float Reach, int& Way, float& Along);
		void Lay(Structure& T, Item What, int Way, float Along, float Lasts, float Size, float Hit, float Pace = 0, int Uses = 1000, int Rank = 0);
		void Hurt(Structure* T, Unit& U, int Harm, float Power, bool Quiet = false);
		void Hold(Unit& U, float Seconds, bool Strong = false);
		void Push(Unit& U, float Far, bool Strong = false);
		void Chill(Unit& U, float Seconds, float By);
		void Weaken(Unit& U, float Seconds, float By);
		void Ignite(Structure& T, Unit& U, float Seconds, float Each);
	};
}
