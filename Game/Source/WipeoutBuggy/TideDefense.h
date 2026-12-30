#pragma once

// Everything a match knows lives here. It uses no world time, level, pawn, profile or driving tables.
// The overhead board and the balance player call the same operations in 1920 by 1080 design pixels.
#include "TideIslands.h"
#include <vector>

namespace Tide
{
	enum Kind { Cannon, Ice, Fan, Zap, Decoy, Whirlpool, Ramp, Light, Guard, Volume, Urchin, Crab, Shirt, Signpost, Bank, Kinds };
	enum Rider { Surfer, Kid, Heavy, Kite, Rubber, Leader, Mum, Carrier, Van, Captain, King, Riders };
	/** How wide a rider is drawn, in design pixels. A crowd keeps its distances by it too. */
	inline float Width(int Type) { return Type >= Van ? 140.f : Type == Heavy ? 86.f : Type == Kid ? 56.f : 74.f; }
	enum class Phase { Ready, Running, Won, Lost };
	struct Kit
	{
		const char *Name, *Art, *Left, *Right, *Hint;
		int Cost;
		float Reach, Interval, Hit;
	};
	struct Recipe { int A, B; const char *Name, *Art; };
	struct Visitor { const char *Name, *Art; float Health, Pace; int Bounty, Leak; };
	constexpr int Merges = 14, TankLife = 20;
	extern const Kit Kits[Kinds];
	extern const Recipe Recipes[Merges];
	extern const Visitor Visitors[Riders];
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
		/** Which of the island's roads. */
		int Way = 0;
		/** How far beside the middle of the road. */
		float Lane = 0;
		bool Washed = false;
		/** How far they have been pushed back in all. */
		float Shoved = 0;
		/** 1 while fresh. Whoever has been held up for long or pushed far gets stubborn: nothing pins them for ever. */
		float Mood() const
		{
			const float Late = Age < 30 ? 1.f : Age > 75 ? 0.f : (75-Age) / 45, Far = Shoved < 250 ? 1.f : Shoved > 1000 ? 0.f : (1000-Shoved) / 750;
			return Late < Far ? Late : Far;
		}
		float Along = 0, Health = 1, Max = 1, Wet = 0, Slow = 0, Held = 0, Hot = 0, Flash = 0, Age = 0, Trick = 0;
		bool Boss() const { return Type >= Van; }
	};
	enum class Cue { Shot, Pop, Leak, Horn, Build, Merge, Pay };
	struct Effect { Cue What; Point From, To; int Type; float Life, Total; };
	struct Rules { float Speed = 1, Damage = 1, Income = 1, Health = 1; bool Invincible = false; };
	enum class Site { Clear, Beach, Road, Occupied, Water };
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
		int Total() const { return Next().Count; }
		/** The wave that wins the game. */
		int Last() const { return Grades[Level].Waves; }
		/** On an island with a tide: the road this wave takes, or the next one between waves. Else -1. */
		int Dry() const;
		/** Distance to the nearest road. */
		float From(Point P) const;
		float PaceAt(float Along, int Which = 0) const;
		bool Valid(int I) const { return I >= 0 && I < int(Towers.size()); }
		void Skip(int Number);
	private:
		double Leftover = 0;
		std::vector<int> Out;
		std::vector<float> Were;
		std::vector<Unit*> Queue;
		int Turn = 0;
		struct Young { float Along; int Way; };
		void Step(float Dt);
		void Release();
		void Elbow(float Dt);
		void Spawn(int Type, float Along = 0, int Which = -1);
		void Attack(Structure& T);
		float PaceOf(const Unit& U) const;
		void Trick(Unit& U, float Dt, std::vector<Young>& Kids);
		void Hit(Structure& T, Unit& U, int Type, float Power);
		void EffectAt(Cue What, Point From, Point To, int Type, float Seconds);
	};
}
