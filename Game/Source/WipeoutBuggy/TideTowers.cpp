// Towers: what they cost and do, upgrades, merges, aiming and hits.
#include "TideDefense.h"
#include <algorithm>
#include <cmath>

namespace Tide
{
	const Kit Kits[Kinds] = {
		{ "Water cannon", "cannon", "Flood", "Pressure", "Soaks groups. Wet surfers take double zap damage.", 70, 213, .79f, 10 },
		{ "Freezer", "freezer", "Blizzard", "Ice beam", "Chills surfers. Freezes wet ones in place.", 65, 197, .95f, 8 },
		{ "Giant fan", "gusto", "Hurricane", "Tailwind", "Pushes a crowd back. Hits kites twice as hard.", 75, 210, 1.15f, 11 },
		{ "Lightning", "livewire", "Storm", "Overcharge", "Jumps between riders. Loves a good soaking.", 95, 230, 1.1f, 15 },
		{ "Decoy", "decoy", "Superstar", "Stuntman", "Stops a surfer with a flying handbag.", 60, 185, 1.45f, 8 },
		{ "Whirlpool", "whirlpool", "Spin cycle", "Plughole", "Yanks a group back and gets them wet.", 105, 230, 1.8f, 16 },
		{ "Ramp tower", "ramp", "Stunt show", "Kickboxer", "Flings a rider back up the beach.", 85, 200, 1.25f, 21 },
		{ "Lighthouse", "lighthouse", "Searchlight", "Lookout", "Sets surfers on fire from far away.", 110, 305, 1.5f, 27 },
		{ "Lifeguard", "lifeguard", "Patrol", "Rescue", "Stops runners and patches the tank after a wave.", 95, 194, 1.3f, 13 },
		{ "Max Volume", "max", "Big talk", "Audiobook", "Cheers on nearby towers. They hit harder.", 105, 232, 1, 0 },
		{ "Auntie Ouch", "ouch", "Playtime", "Sharp lessons", "A volley of spines goes straight through armour.", 85, 175, .43f, 8 },
		{ "Sublet", "sublet", "Property", "Always moving", "Pinches the rider with the most health.", 120, 236, 1.35f, 34 },
		{ "Tank Topps", "topps", "Team spirit", "Star signing", "A free shirt makes a surfer turn on the next one.", 105, 219, 1.45f, 24 },
		{ "Norbert", "norbert", "Scenic route", "Rush hour", "Sends a surfer a long way back up the path.", 115, 188, 2.55f, 22 },
		{ "Clamantha", "clamantha", "Savings", "Loan shark", "Pays a bonus after every wave she watches.", 125, 160, 1, 0 }
	};
	const Recipe Recipes[Merges] = {
		{ Cannon, Ice, "Slushie Machine", "slushie-machine" }, { Cannon, Fan, "Car Wash", "car-wash" },
		{ Cannon, Zap, "Eel of Fortune", "eel-of-fortune" }, { Cannon, Decoy, "Dunk Tank", "dunk-tank" },
		{ Ice, Fan, "Snow Globe", "snow-globe" }, { Ice, Zap, "Frankenfridge", "frankenfridge" },
		{ Ice, Decoy, "Free Samples", "free-samples" }, { Fan, Zap, "Bad Hair Day", "bad-hair-day" },
		{ Fan, Decoy, "Wacky Walter", "wacky-walter" }, { Zap, Decoy, "Bug Zapper", "bug-zapper" },
		{ Whirlpool, Ramp, "Flume of Doom", "flume-of-doom" }, { Light, Guard, "Speed Trap", "speed-trap" },
		{ Volume, Whirlpool, "Go With the Flow", "go-with-the-flow" }, { Volume, Ramp, "Good Coach, Bad Coach", "good-coach-bad-coach" }
	};
	bool Structure::Has(int What) const { return Type == What || (Merge >= 0 && (Recipes[Merge].A == What || Recipes[Merge].B == What)); }
	float Structure::Reach() const
	{
		const float Radius = Merge < 0 ? Kits[Type].Reach : std::max(Kits[Recipes[Merge].A].Reach, Kits[Recipes[Merge].B].Reach) + 20;
		return Radius + A*13.f;
	}
	float Structure::Power() const { return 1.f + B*.32f + B*B*.085f; }
	float Structure::Interval() const
	{
		const int Main = Type == Volume && Merge >= 0 ? Recipes[Merge].B : Type;
		return Kits[Main].Interval / (1.f + A*.17f);
	}
	int Structure::Interest() const { return 28+A*9+B*11; }
	float Structure::Cheer() const { return 1.25f + B*.09f; }
	int Structure::Price(int Path) const
	{
		if (Path < 0 || Path > 1) return 0;
		const int Tier = Path == 0 ? A : B;
		const int Cost[] = { 40, 65, 95, 145, 200, 270 };
		return Tier >= 6 ? 0 : Cost[Tier] + (Merge >= 0 ? 20 : 0);
	}
	bool Match::Upgrade(int Index, int Path)
	{
		if (Finished() || !Valid(Index)) return false;
		Structure& T = Towers[Index];
		const int Price = T.Price(Path);
		if (!Price || Coins < Price) return false;
		Coins -= Price; T.Paid += Price;
		++(Path == 0 ? T.A : T.B);
		EffectAt(Cue::Build,T.Pos,T.Pos,T.Type,.4f);
		return true;
	}
	bool Match::Sell(int Index)
	{
		if (Finished() || !Valid(Index)) return false;
		Coins += Towers[Index].Paid * 3 / 4;
		Towers.erase(Towers.begin()+Index);
		return true;
	}
	int Match::RecipeFor(int First, int Second) const
	{
		if (!Valid(First) || !Valid(Second) || First == Second) return -1;
		const auto& L = Towers[First];
		const auto& R = Towers[Second];
		if (L.Merge >= 0 || R.Merge >= 0 || Distance(L.Pos,R.Pos) > 280 || L.A+L.B < 1 || R.A+R.B < 1) return -1;
		for (int I = 0; I < Merges; ++I)
		{
			const auto& M = Recipes[I];
			if ((M.A == L.Type && M.B == R.Type) || (M.B == L.Type && M.A == R.Type)) return I;
		}
		return -1;
	}
	int Match::Fuse(int First, int Second)
	{
		const int M = RecipeFor(First, Second);
		if (Finished() || M < 0 || Coins < 60) return -1;
		Structure& T = Towers[First];
		const Structure& R = Towers[Second];
		Coins -= 60; T.Paid += 60 + R.Paid;
		T.A = std::max(T.A,R.A); T.B = std::max(T.B,R.B); T.Merge = M; T.Type = Recipes[M].A;
		EffectAt(Cue::Merge,R.Pos,T.Pos,M,.62f);
		Towers.erase(Towers.begin()+Second);
		return First - (First > Second ? 1 : 0);
	}
	void Match::Hit(Structure& T, Unit& U, int Type, float Power)
	{
		if (U.Health <= 0) return;
		const bool Wet = U.Wet > 0;
		float Safety = U.Boss() ? .2f : 1.f;
		if (U.Type == Heavy && Type != Urchin && Type != Crab) Power *= .75f;
		if (U.Type == Rubber && Type == Zap) Power *= .35f;
		if (T.B >= 3 && U.Boss()) Power *= T.B == 6 ? 1.7f : 1.27f;
		switch (Type)
		{
		case Cannon: U.Wet = 3.5f; if (T.B >= 3) U.Along -= 14 * Safety; break;
		case Ice: U.Slow = 2.f; if (Wet || T.B >= 3) U.Held = (T.B == 6 ? .85f : .38f) * Safety; break;
		case Fan: if (U.Type == Kite || U.Type == Captain) Power *= 2; U.Along -= (17 + T.B*4) * Safety; break;
		case Zap: if (Wet) Power *= T.B >= 3 ? 2.4f : 2.f; break;
		case Decoy: U.Held = (.85f + .1f*T.B) * Safety; break;
		case Whirlpool: U.Wet = 4; U.Along -= (31 + T.B*8) * Safety; break;
		case Ramp: U.Along -= (48 + T.B*11) * Safety; break;
		case Light: U.Hot = 2.5f + T.B*.45f; break;
		case Guard: U.Held = (.72f + .06f*T.A) * Safety; break;
		case Signpost: U.Along -= (110 + T.B*19) * Safety; break;
		default: break;
		}
		// Even three fans cannot pin a boss or keep a whole wave at the entrance forever.
		U.Along = std::max(0.f, U.Along);
		U.Health -= Power;
		U.Flash = .13f;
		if (U.Health <= 0) ++T.Kills;
	}

	void Match::Attack(Structure& T)
	{
		if (T.Type == Bank || (T.Type == Volume && T.Merge < 0)) return;
		Unit* Target = nullptr;
		const float Reach = T.Reach();
		for (Unit& U : Pack)
		{
			if (U.Health <= 0 || Distance(T.Pos,U.Pos) > Reach) continue;
			if (!Target || (T.Has(Crab) ? U.Health > Target->Health : U.Along > Target->Along)) Target = &U;
		}
		if (!Target) return;
		const int Main = T.Type == Volume ? Recipes[T.Merge].B : T.Type;

		float Bonus = 1;
		for (const auto& Other : Towers)
			if (&T != &Other && Other.Has(Volume) && Distance(T.Pos,Other.Pos) <= Other.Reach())
				Bonus = std::max(Bonus,Other.Cheer());
		const float Power = Tune.Damage * T.Power() * Bonus;
		// The two paths trade area and cadence for individual hits. A fusion uses both attacks.
		T.Kick = .17f; T.Wait = T.Interval();
		for (int Part = 0; Part < (T.Merge >= 0 ? 2 : 1); ++Part)
		{
			const int Type = Part ? Recipes[T.Merge].B : T.Type;
			if (Type == Volume) continue;
			const bool Group = Type == Cannon || Type == Zap || Type == Whirlpool || Type == Fan || Type == Shirt || T.A >= 3;
			const float HitPower = Kits[Type].Hit * Power * (T.Merge >= 0 ? 1.14f : 1.f);
			const Point Impact = Target->Pos;
			EffectAt(Cue::Shot,T.Pos,Impact,Type,.23f);
			Hit(T,*Target,Type,HitPower);
			if (!Group) continue;
			int Remaining = T.A == 6 ? 10 : 2 + T.A/2;
			for (Unit& U : Pack)
			{
				if (&U == Target || U.Health <= 0 || Distance(Impact,U.Pos) > 92 + 15*T.A) continue;
				Hit(T,U,Type,HitPower * (Type == Shirt || Type == Zap ? .9f : .55f));
				if (Type == Zap || Type == Shirt) EffectAt(Cue::Shot,Impact,U.Pos,Type,.15f);
				if (--Remaining == 0) break;
			}
		}
		if (T.Merge >= 0 && T.Special <= 0)
		{
			T.Special = 6.f;
			EffectAt(Cue::Merge,T.Pos,Target->Pos,T.Merge,.55f);
			for (Unit& U : Pack) if (U.Health > 0 && Distance(U.Pos,Target->Pos) <= 204)
			{
				U.Held = U.Boss() ? .28f : 1.2f;
				Hit(T,U,Main,52.f*Power);
			}
		}
	}
}
