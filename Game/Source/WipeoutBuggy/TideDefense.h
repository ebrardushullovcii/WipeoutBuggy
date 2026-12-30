#pragma once

// Everything a match knows lives here. It uses no world time, level, pawn, profile or driving tables.
// The overhead board and the balance player call the same operations in 1920 by 1080 design pixels.
#include <vector>

namespace Tide
{
	struct Point
	{
		float X = 0, Y = 0;
		Point operator+(Point B) const { return { X+B.X, Y+B.Y }; }
		Point operator-(Point B) const { return { X-B.X, Y-B.Y }; }
		Point operator*(float V) const { return { X*V, Y*V }; }
	};
	float Distance(Point A, Point B);
	struct Trail
	{
		std::vector<Point> Nodes;
		std::vector<float> Lengths;
		float Length = 0;
		void Layout(int Map);
		Point At(float Along) const;
		float From(Point Place) const;
	};

	enum Kind { Cannon, Ice, Fan, Zap, Decoy, Whirlpool, Ramp, Light, Guard, Volume, Urchin, Crab, Shirt, Signpost, Bank, Kinds };
	enum Rider { Surfer, Kid, Heavy, Kite, Rubber, Leader, Mum, Carrier, Van, Captain, King, Riders };
	enum class Phase { Ready, Running, Won, Lost };
	struct Kit
	{
		const char *Name, *Art, *Left, *Right, *Hint;
		int Cost;
		float Reach, Interval, Hit;
	};
	struct Recipe { int A, B; const char *Name, *Art; };
	struct Visitor { const char *Name, *Art; float Health, Pace; int Bounty, Leak; };
	struct Set { const char* Name; int Lead, Guest, Count; float Gap; int Boss = -1; };
	struct Island { const char *Name, *Line; };
	constexpr int Maps = 3, Levels = 3, Waves = 12, Merges = 14, TankLife = 20;
	extern const Kit Kits[Kinds];
	extern const Recipe Recipes[Merges];
	extern const Visitor Visitors[Riders];
	extern const Set Sets[Waves];
	extern const Island Islands[Maps];
	struct Structure
	{
		Point Pos;
		int Type = 0, Paid = 0, A = 0, B = 0, Merge = -1;
		float Wait = 0, Kick = 0, Special = 0;
		int Kills = 0;
		bool Has(int What) const;
		float Reach() const;
		float Interval() const;
		float Power() const;
		int Interest() const;
		float Cheer() const;
		int Price(int Path) const;
	};
	struct Unit
	{
		Point Pos;
		int Type = 0;
		bool Washed = false;
		float Along = 0, Health = 1, Max = 1, Wet = 0, Slow = 0, Held = 0, Hot = 0, Flash = 0, Age = 0, Trick = 0;
		bool Boss() const { return Type >= Van; }
	};
	enum class Cue { Shot, Pop, Leak, Horn, Build, Merge, Pay };
	struct Effect { Cue What; Point From, To; int Type; float Life, Total; };
	struct Rules { float Speed = 1, Damage = 1, Income = 1, Health = 1; bool Invincible = false; };
	enum class Site { Clear, Beach, Road, Occupied };
	class Match
	{
	public:
		Trail Road;
		std::vector<Structure> Towers;
		std::vector<Unit> Pack;
		std::vector<Effect> Effects;
		Rules Tune;
		Phase State = Phase::Ready;
		int Map = 0, Level = 1, Wave = 0, Life = TankLife, Coins = 240, Popped = 0, Saved = 0, Charge = 0, Sent = 0;
		float Time = 0, Surge = -1, WaveAge = 0;
		void Begin(int Which, int Difficulty);
		bool Send();
		void Advance(double Seconds);
		Site Ground(Point P) const;
		int Find(Point P) const;
		int Build(int Type, Point P);
		bool Upgrade(int Index, int Path);
		bool Sell(int Index);
		int RecipeFor(int First, int Second) const;
		int Fuse(int First, int Second);
		bool Ring();
		bool Finished() const { return State == Phase::Won || State == Phase::Lost; }
		const Set& Next() const;
		int Total() const;
		int Upcoming() const;
		float PaceAt(float Along) const;
		bool Valid(int I) const { return I >= 0 && I < int(Towers.size()); }
		void Skip(int Number);
	private:
		double Leftover = 0;
		float NextAt = 0;
		void Step(float Dt);
		void Spawn(int Type, float Along = 0);
		void Attack(Structure& T);
		float PaceOf(const Unit& U) const;
		void Trick(Unit& U, float Dt, std::vector<float>& Kids);
		void Hit(Structure& T, Unit& U, int Type, float Power);
		void EffectAt(Cue What, Point From, Point To, int Type, float Seconds);
	};
}
