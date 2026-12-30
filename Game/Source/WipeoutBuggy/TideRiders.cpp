// Whoever comes up the path: their table, how fast they go and what they get up to.
#include "TideDefense.h"
#include <algorithm>
#include <cmath>

namespace Tide
{
	const Visitor Visitors[Riders] = {
		{ "Surfer", "surfer", 36, 93, 3, 1 }, { "Nipper", "small", 24, 144, 2, 1 }, { "Breaker", "breaker", 99, 68, 5, 2 },
		{ "Kite", "flyer", 52, 121, 4, 2 }, { "Rubber", "rubber", 40, 88, 4, 1 },
		{ "Loudmouth", "leader", 65, 89, 5, 2 }, { "Worried mum", "mum", 57, 79, 5, 2 },
		{ "Carrier", "carrier", 84, 69, 7, 2 }, { "Surf van", "boss-van", 700, 56, 50, 7 },
		{ "Kite captain", "boss-kite-captain", 1150, 65, 75, 10 }, { "Surfer king", "boss-surfer-king", 2200, 49, 120, 20 }
	};

	float Match::PaceOf(const Unit& U) const
	{
		float Pace = Visitors[U.Type].Pace * Tune.Speed * Grades[Level].Pace * PaceAt(U.Along, U.Way);
		if (U.Type != Leader)
			for (const Unit& Friend : Pack) if (Friend.Type == Leader && Friend.Health > 0 && Distance(U.Pos,Friend.Pos) < 146) { Pace *= 1.33f; break; }
		return Pace;
	}

	void Match::Trick(Unit& U, float Dt, std::vector<Young>& Kids)
	{
		if ((U.Boss() || U.Type == Mum) && (U.Trick -= Dt) <= 0)
		{
			U.Trick = 6.f;
			if (U.Type == Van) { Kids.push_back({ U.Along-68, U.Way }); Kids.push_back({ U.Along-136, U.Way }); }
			if (U.Type == Mum)
				for (auto& Friend : Pack) if (!Friend.Boss() && Friend.Health > 0 && Distance(U.Pos,Friend.Pos) < 142)
					Friend.Health = std::min(Friend.Max,Friend.Health + Friend.Max*.13f);
			if (U.Type == Captain) { U.Held = U.Slow = 0; U.Along += 110; }
			if (U.Type == King) for (auto& T : Towers) if (Distance(T.Pos,U.Pos)<290) T.Wait += .95f;
			EffectAt(Cue::Horn,U.Pos,U.Pos,U.Type,.5f);
		}
	}
}
