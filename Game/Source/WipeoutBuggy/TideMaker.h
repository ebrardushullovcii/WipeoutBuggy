#pragma once

// Islands that players make themselves: what they drew, whether it can work, and the code a friend pastes in.
// Plain C++, no Unreal in here. A code may come from anybody, so nothing gets out of ReadCode that hasn't been checked.
#include "TideDefense.h"
#include "TideQuirks.h"
#include "TideShape.h"
#include <string>

namespace Tide
{
	/** What a maker turns up and down. A code holds which of the values it is, so there is no other one. Only ever add values at the end of a list: old codes count them. */
	enum class Dial { Hard, Waves, First, Lives, Coins, Pay, Health, Large, Pace, Most, Roof, Bosses, Count };
	constexpr int Dials = int(Dial::Count);
	struct DialKind
	{
		const char *Name, *Line;
		std::vector<int> Values;
		int Usual;
		/** What stands behind the number, and the word that stands there instead of the usual value, if any. */
		const char *Unit, *Word;
	};
	const DialKind& DialOf(Dial D);

	/** Somebody who comes in a wave that was made by hand: which of Guests or Chiefs, how many, how close together and when. The last two count in Gaps and Starts. */
	struct Troop { int Who = 0, Many = 1, Gap = 3, Start = 0; };
	constexpr float Gaps[8] = { .3f, .45f, .65f, .9f, 1.3f, 2, 3, 5 }, Starts[8] = { 0, 2, 5, 8, 12, 17, 24, 32 };
	constexpr int MostTroops = 4, MostInTroop = 60, MostInWave = 150, MostChiefs = 6;
	struct HandWave { int Number = 1; std::vector<Troop> Troops; };

	/** Everybody a maker can invite, in the order the codes count them. New ones go to the end. */
	constexpr int Guests[] = { Surfer, Kid, Heavy, Kite, Rubber, Leader, Mum, Carrier, Noodles, Pans, Sneak, Twins, Balloon, Roller, Lullaby, Builder, Melon, Comber, Chain, Hunter, Hitcher };
	constexpr int GuestKinds = int(sizeof(Guests) / sizeof(Guests[0]));
	constexpr int Chiefs[] = { Van, Captain, Shark, Giant, Thermidor, Brenda, Baggage, Klaus, Gouda, King };
	constexpr int ChiefKinds = int(sizeof(Chiefs) / sizeof(Chiefs[0]));
	/** Who behind a number from 0 on: first the guests, then the bosses. */
	inline int WhoIs(int I) { return I < 32 ? Guests[I] : Chiefs[I-32]; }

	/** Ready-made lists of guests, for a maker in a hurry. */
	struct Crowd { const char *Name, *Line; unsigned Guests; };
	extern const Crowd Crowds[];
	extern const int CrowdKinds;

	/** The islands whose looks can be borrowed, by name, so that new islands in between change nothing. */
	extern const char* const Dresses[];
	extern const int DressKinds;
	/** Which island that is today. */
	int DressOf(int Look);

	/** What the island can do by itself. */
	extern const int HappeningKinds;
	const Event& HappeningOf(int Which);
	struct Draft;
	/** High water needs a bridge, and the wind two roads. What doesn't fit just never happens. */
	bool HappeningFits(const Draft& D, int Which);
	/** Rules that some of the game's own islands have and that work on any drawing. Gold needs a single road, and a view needs hills. */
	struct Habit
	{
		const char* Name;
		/** How much more the surfers need to be as hard as without it, from the robots on six islands (harness/tide/fair.cpp, LAW=). */
		float Worth;
		Custom Rule;
	};
	extern const int HabitKinds;
	const Habit& HabitOf(int Which);
	bool HabitFits(const Draft& D, int Which);

	struct Draft
	{
		static constexpr int MostRoads = 3, MostCorners = 26, MostWater = 26, MostSquares = 8, MostLetters = 22, MostByHand = 40;
		std::string Name = "My island", By;
		int Look = 0;
		/** The whole round island, or only land along the roads: a broad strip or a narrow one. */
		int Shore = 0;
		/** Flat, soft, as on most islands, steep. */
		int Hills = 2;
		int Happens = 0;
		/** Its own rule, by its number in HabitOf. */
		int Law = 0;
		/** The first corner lies in the sea and the last one is the tank, the same for all of them. */
		std::vector<std::vector<Point>> Roads;
		/** Every wave takes another road, instead of everybody in turns. */
		bool bTide = false;
		std::vector<Pool> Water;
		/** Without this the game finds good places for them. */
		bool bSquares = false;
		std::vector<Square> Squares;
		int Knob[Dials];
		bool bNonstop = false, bBoxes = false, bPure = false, bApart = false;
		unsigned Towers = (1u << Kinds) - 1, Invited = (1u << GuestKinds) - 1, Kings = (1u << ChiefKinds) - 1;
		std::vector<HandWave> ByHand;
		/** Whoever made it has won it as it is now. */
		bool bProven = false;
		Draft();
		int Get(Dial D) const { return DialOf(D).Values[size_t(Knob[int(D)])]; }
		bool operator==(const Draft& B) const;
	};
	constexpr float WaterSizes[] = { 34, 52, 78 };
	constexpr int HillKinds = 4, ShoreKinds = 3;
	/** Roads may turn in here, and everything a maker places keeps to the grid. */
	constexpr float GridStep = 8, WestEnd = 120, EastEnd = 1360, BackEnd = 192, FrontEnd = 904, WestSea = 40, EastSea = 1440, FrontSea = 1056;

	/** Something that is wrong with a drawing. Stops is whether nobody can play it like this. */
	enum class Trouble { NoRoad, Short, Long, Itself, NoRoom, LittleRoom, NoTowers, NoAir, NoSight };
	struct Worry { Trouble What; bool bStops; Point At; const char* Text; };
	std::vector<Worry> Worries(const Draft& D);
	bool Playable(const Draft& D);
	/** Puts every number back into its range. ReadCode never needs it, drawing does. */
	void Mend(Draft& D);

	// ---- drawing
	/** Makes a road out of what a hand has drawn, and says which one it became. Road -1 adds one. The line may begin and end anywhere: it gets a landing place, and the tank is where it ends. Joins another road when it runs into one. */
	int Trace(Draft& D, const std::vector<Point>& Line, int Road = -1);
	/** Moves a corner, and keeps the ends where they belong. The last corner is the tank and takes all roads along. */
	void MoveCorner(Draft& D, int Road, int Corner, Point To);
	bool AddCorner(Draft& D, int Road, Point At);
	bool DropCorner(Draft& D, int Road, int Corner);
	bool DropRoad(Draft& D, int Road);
	/** The corner here, if there is one. */
	bool CornerAt(const Draft& D, Point P, float Near, int& Road, int& Corner);
	bool AddWater(Draft& D, Point P, int Size);
	bool DropWater(Draft& D, Point P);
	/** Puts a special square down, or takes this kind away again. */
	bool Mark(Draft& D, Point P, int Kind);
	/** Where the game itself would put the special squares. */
	std::vector<Square> GoodSquares(const Draft& D);

	// ---- ready-made ones
	constexpr int Patterns = 8;
	struct Ready { const char *Name, *Line; };
	extern const Ready PatternNames[Patterns];
	Draft Pattern(int Which);
	/** One of the game's own islands to change, by its number in Dresses. No roads when it has more than a drawing can hold. */
	Draft Known(int Dress);
	/** A new one every time, and always one that works. */
	Draft Surprise(unsigned Seed);
	std::string RandomName(unsigned Seed);
	/** Takes only the shape of another one: its roads, water, squares and looks. Who comes and what the rules are stays. */
	void Reshape(Draft& D, const Draft& Like);
	/** That wave as the game would make it, as something to change by hand. */
	HandWave AsMade(const Draft& D, int Number);

	// ---- the code
	std::string WriteCode(const Draft& D);
	enum class Reading { Good, NoCode, Broken, Newer, Unplayable };
	/** Looks for a code anywhere in the text. Out changes only when the answer is Good. Unfinished ones come back only for whoever made them. */
	Reading ReadCode(const std::string& Text, Draft& Out, bool bUnfinished = false);
	/** Letters, digits and signs that names may have. Leaves everything else out and cuts what is too long. */
	std::string CleanName(const std::string& Text, int Most = Draft::MostLetters);

	// ---- playing it
	/** From now on Islands[Homemade] and everything that belongs to it is this one. */
	void Install(const Draft& D);
	/** The one that is there, and a number that changes whenever it does. */
	const Draft& Installed();
	extern int Drawings;
	/** The same for the ground alone: it stays when only the name, the waves or a rule changes, and the island in the world with it. */
	extern int Grounds;
	/** How much health surfers need here so that it's about as hard as on the other islands. */
	float FairHealth(const Draft& D);
	/** The land it stands on. Nothing in it is the usual round island. */
	std::vector<Strip> LandOf(const Draft& D);
	/** How many different places there are for a tower, each with room for itself. */
	int RoomFor(const Draft& D);
	/** How much road a tower sees from the best places: that decides how easy an island is, far more than how long its roads are. */
	float SeenFrom(const Draft& D);
	/** What everybody starts with, when the maker hasn't said anything else. */
	int UsualCoins(const Draft& D);
}
