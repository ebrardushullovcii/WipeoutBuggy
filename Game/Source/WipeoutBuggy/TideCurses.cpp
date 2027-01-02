// Curses, and the bargains after the last wave. Each one asks for another crew, and none is only more health.
#include "TideCurses.h"
#include <algorithm>
#include <cmath>

namespace Tide
{
	const Hexed Hexes[Curses] = {
		{ "Union rules", "hard-hat", { "From the fourth tower of a kind on, they work half as fast.", "From the third tower of a kind on, they work half as fast.", "From the second tower of a kind on, they work half as fast." }, "Mix your crew" },
		{ "Sea fog", "bubble-trouble", { "Every tower sees 11% less far.", "Every tower sees 22% less far.", "Every tower sees 33% less far." }, "Build right beside the road" },
		{ "Raincoats", "shower-cap", { "Water and cold do 40% less.", "Water and cold do 60% less.", "Water and cold do 75% less." }, "Lightning, blows, spines and heat" },
		{ "Rubber boots", "moon-boot", { "Lightning does 40% less.", "Lightning does 60% less.", "Lightning does 75% less." }, "Anything but lightning" },
		{ "Helmets", "cowboy-hat", { "Blows and spines do 40% less.", "Blows and spines do 60% less.", "Blows and spines do 75% less." }, "Water, cold, lightning and heat" },
		{ "Strong coffee", "cup-holder", { "Slowing, holding and pushing works 28% less.", "Slowing, holding and pushing works 56% less.", "Slowing, holding and pushing works 84% less." }, "Hit hard instead of holding" },
		{ "Beach rent", "roof-tower", { "Each tower past the sixth costs 12 XP a wave.", "Each tower past the sixth costs 24 XP a wave.", "Each tower past the sixth costs 36 XP a wave." }, "Few towers, but big ones" },
		{ "Good glue", "life-ring-8", { "Swim rings hold for 43% of the road.", "Swim rings hold for 56% of the road.", "Swim rings hold for 69% of the road." }, "Build close to the tank, or ram them" },
		{ "Prima donna", "disco-ball", { "Your best tower sleeps for the first 12 seconds of a wave.", "Your best tower sleeps for the first 24 seconds of a wave.", "Your best tower sleeps for the first 36 seconds of a wave." }, "Max Volume wakes it, a second star helps" },
		{ "Kite fever", "enemy-flyer", { "Every fourth plain surfer comes by kite.", "Every third plain surfer comes by kite.", "Every second plain surfer comes by kite." }, "Towers that reach up, and a fan" },
		{ "Cardboard season", "enemy-sneak", { "Every fourth surfer hides in a box.", "Every third surfer hides in a box.", "Every second surfer hides in a box." }, "A lighthouse, and urchins" },
		{ "Tin hats", "tinfoil-hat", { "Everybody wears a little armour.", "Everybody wears proper armour.", "Everybody wears a lot of armour." }, "Big hits, spines and heat" },
		{ "Lazy day", "sun-hat", { "Abilities take half as long again, the Backwash needs 8 more.", "Abilities take twice as long, the Backwash needs 16 more.", "Abilities take far longer, the Backwash needs 24 more." }, "Towers that work without a button" },
		{ "Stowaways", "car-lost-luggage", { "One in four carries two nippers in the luggage.", "One in three carries two nippers in the luggage.", "One in two carries two nippers in the luggage." }, "Hit whole crowds, near the end too" },
		{ "Downhill", "banana-board", { "On the last stretch everybody is half as fast again.", "On the last stretch everybody is twice as fast.", "On the last stretch everybody is far more than twice as fast." }, "Stop them in the middle of the road" }
	};
	const char* Roman(int Rank) { static const char* const Signs[] = { "", "I", "II", "III" }; return Signs[std::clamp(Rank,0,3)]; }

	const Slope Slopes[Levels] = { { -.04f, .0011f }, { -.06f, .0015f }, { -.03f, .0012f }, { -.02f, .0012f } };
	const int WavePoints[Levels] = { 100, 120, 150, 180 };

	void Match::Hex(Curse C, int Rank)
	{
		const int I = int(C);
		if (I < 0 || I >= Curses) return;
		More.Ranks[I] = static_cast<unsigned char>(std::clamp(Rank < 0 ? More.Ranks[I]+1 : Rank, 0, CurseTop));
		More.bCursed = More.AllRanks() > 0;
		Support();
	}
	std::string Hexline(const Extras& E)
	{
		std::string S;
		for (const int R : E.Ranks) S += char('0' + R);
		return S;
	}
	void Unhex(Match& G, const std::string& Line)
	{
		for (size_t I = 0; I < size_t(Curses); ++I) G.Hex(Curse(int(I)), I < Line.size() ? int(Line[I]-'0') : 0);
	}

	void Match::GoOn()
	{
		if (State != Phase::Won) return;
		Endless = true; State = Phase::Ready;
		Deal();
	}
	float Match::Steep() const
	{
		if (!Endless || Wave <= Last() || Special.Count) return 1;
		const float N = float(Wave-Last());
		return std::min(std::exp(Slopes[Level].First*N + Slopes[Level].Then*N*N), 1e20f); // far on it would be more than a number can hold, and nobody could be beaten
	}
	bool Match::DealBargain()
	{
		if (Choosing() || Finished() || Rule().Pure || More.Bargains > (Wave-Last())/BargainEvery) return false;
		unsigned D = Luck*2246822519u + unsigned(More.Bargains+1)*40503u;
		const auto Next = [&D] { D = D*1664525u + 1013904223u; return int(D >> 10); };
		// Three prizes that are still there. Once they run out it's a bag of XP.
		const auto Bad = [this](int I)
		{
			return (Taken >> I & 1) != 0 || ((Prize(I) == Prize::Tips || Prize(I) == Prize::Piggy || Prize(I) == Prize::Wanted) && Pay() <= 0)
				|| ((Prize(I) == Prize::Lives || Prize(I) == Prize::Breath) && Rule().Lives == 1);
		};
		std::vector<int> Good, Ill;
		for (int I = 0; I < Prizes; ++I) if (!Bad(I)) Good.push_back(I);
		// Raincoats, boots and helmets together would leave nothing that hurts.
		const int Worn = More.Rank(Curse::Raincoats) + More.Rank(Curse::Boots) + More.Rank(Curse::Helmets);
		for (int I = 0; I < Curses; ++I)
		{
			if (More.Ranks[I] >= CurseTop || (Curse(I) == Curse::Rent && Pay() <= 0)) continue;
			if (Worn >= 3 && I >= int(Curse::Raincoats) && I <= int(Curse::Helmets)) continue;
			Ill.push_back(I);
		}
		if (Ill.size() < 3) return false;
		for (int N = 0; N < 3; ++N)
		{
			const size_t C = size_t(Next()) % Ill.size();
			More.Offered[N] = Ill[C]; Ill.erase(Ill.begin()+int(C));
			if (Good.empty()) { Three[N] = Prizes; continue; }
			const size_t P = size_t(Next()) % Good.size();
			Three[N] = Good[P]; Good.erase(Good.begin()+int(P));
		}
		return true;
	}
	int Match::Score() const
	{
		if (!Endless) return 0;
		const int Held = std::max(0,(State == Phase::Ready || State == Phase::Won ? Wave : Wave-1) - Last());
		return Held*WavePoints[Level] + More.Carried*CursePoints;
	}

	// ---------------------------------------------------------------- what they do

	/** Every few plain surfers one comes by kite instead. */
	int Match::Swapped(int Type)
	{
		const int R = More.Rank(Curse::Kites);
		return R && (Type == Surfer || Type == Kid || Type == Rubber || Type == Noodles) && Turn % (5-R) == 0 ? int(Kite) : Type;
	}
	/** How much of a hit gets through what they wear. */
	float Match::Shrugs(int What) const
	{
		constexpr float Through[CurseTop+1] = { 1, .6f, .4f, .25f };
		// A hit of two kinds is half of each.
		float Sum = 0; int Of = 0;
		for (const int One : { Water, Cold, Shock, Blow, Spine, Heat, Wind }) if (What & One)
		{
			++Of;
			Sum += (One & (Water | Cold)) ? Through[More.Rank(Curse::Raincoats)] : One == Shock ? Through[More.Rank(Curse::Boots)] : (One & (Blow | Spine)) ? Through[More.Rank(Curse::Helmets)] : 1.f;
		}
		return Of ? Sum / float(Of) : 1.f;
	}
	/** The tower with the most wipeouts sleeps in, unless somebody keeps it awake. */
	void Match::Sulk()
	{
		const int R = More.Rank(Curse::Diva);
		if (!R) return;
		Structure* Star = nullptr;
		for (auto& T : Towers) if (T.Star < 0 && T.Kills > 0 && (!Star || T.Kills > Star->Kills)) Star = &T;
		if (!Star || Star->Steady) return;
		Star->Asleep = std::max(Star->Asleep,12.f*float(R));
		EffectAt(Cue::Doze,Star->Pos,Star->Pos,Lullaby,.6f);
	}
	/** Called last when towers work out what they give each other. */
	void Match::Jam()
	{
		const int Fog = More.Rank(Curse::Fog), Union = More.Rank(Curse::Union);
		if (Fog) for (auto& T : Towers) T.Far *= 1 - .11f*float(Fog);
		if (!Union) return;
		int Of[Kinds] = {};
		for (auto& T : Towers) if (T.Star < 0)
		{
			// A merged one belongs to both of its unions.
			bool bMany = ++Of[T.Type] > 4-Union;
			if (T.Merge >= 0 && T.Mate.Type != T.Type) bMany |= ++Of[T.Mate.Type] > 4-Union;
			if (bMany) T.Fast *= .5f;
		}
	}
	int Match::Rent() const { return More.Rank(Curse::Rent) * 12 * std::max(0,Built()-6); }
}
