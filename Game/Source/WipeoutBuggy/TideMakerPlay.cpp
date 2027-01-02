// Makes an island out of a drawing: its land, its hills, who comes and what the rules are.
#include "TideEvents.h"
#include "TideMaker.h"
#include <algorithm>
#include <cmath>
#include <map>
#include <mutex>

namespace Tide
{
	int OwnWaves = 30, OwnFirst = 1, Drawings = 0, Grounds = 0;
	static Draft& Here() { static Draft D = Pattern(0); return D; }
	const Draft& Installed() { return Here(); }

	// ---- who comes
	/** What a wave is called when it isn't one everybody knows. */
	static const char* CrowdName(int Type)
	{
		switch (Type)
		{
		case Surfer: return "Surf's up"; case Kid: return "Free entry for kids"; case Heavy: return "Mind the door"; case Kite: return "A bit of a breeze";
		case Rubber: return "Everything floats"; case Leader: return "Follow me!"; case Mum: return "Who wants a snack?"; case Carrier: return "One ticket, please";
		case Noodles: return "Noodle soup"; case Pans: return "Washing-up day"; case Sneak: return "Just some boxes"; case Twins: return "Two of everything";
		case Balloon: return "Up, up and away"; case Roller: return "Roll out"; case Lullaby: return "Good night"; case Builder: return "Under construction";
		case Melon: return "Five a day"; case Comber: return "Lost property"; case Chain: return "Don't let go"; case Hunter: return "Nice car"; case Hitcher: return "Thumbs up";
		default: return Type >= Van ? "Somebody important" : "Surprise";
		}
	}
	static int KingFor(const Draft& D, int Turn)
	{
		int Count = 0; for (int I = 0; I < ChiefKinds; ++I) Count += D.Kings >> I & 1;
		if (!Count) return -1;
		Turn = std::max(Turn, 0) % Count;
		for (int I = 0; I < ChiefKinds; ++I) if (D.Kings >> I & 1 && Turn-- == 0) return Chiefs[I];
		return -1;
	}
	static Set WaveOf(const Draft& D, int Number)
	{
		Set S;
		for (const HandWave& H : D.ByHand) if (H.Number == Number)
		{
			for (const Troop& T : H.Troops) S.Groups.push_back({ WhoIs(T.Who), T.Many, Gaps[T.Gap], Starts[T.Start] });
			S.Name = CrowdName(S.Groups.front().Type);
			CloseWave(S);
			return S;
		}
		S = PlainWave(Number);
		const int Every = D.Get(Dial::Bosses); const bool bBoss = D.Kings && ((Every && Number % Every == 0) || !D.Invited);
		std::vector<int> Who; for (int I = 0; I < GuestKinds; ++I) if (D.Invited >> I & 1) Who.push_back(Guests[I]);
		const auto Comes = [&Who](int Type) { return std::find(Who.begin(), Who.end(), Type) != Who.end(); };
		// Where only bosses come, there is one in every wave and they take turns.
		const int Turned = (Every && D.Invited ? Number / Every : Number) - 1;
		bool bChanged = false, bHadBoss = false; int Turn = Number;
		std::vector<Group> Now;
		for (Group G : S.Groups)
		{
			if (G.Type == Local) { if (bBoss) { G.Type = KingFor(D, Turned); Now.push_back(G); bHadBoss = true; } continue; }
			// Vans come along now and then without being the boss of the day.
			if (G.Type >= Van) { if (Every && Who.size() && (D.Kings >> (G.Type - Van) & 1)) Now.push_back(G); continue; }
			if (Who.empty()) continue;
			if (!Comes(G.Type))
			{
				// Somebody else in their place, as many as weigh the same.
				const float Weighs = float(G.Count) * Visitors[G.Type].Health;
				G.Type = Who[size_t(Turn++) % Who.size()]; bChanged = true;
				const int Had = G.Count; G.Count = std::clamp(int(std::lround(Weighs / (Visitors[G.Type].Health + 4 * Visitors[G.Type].Armour))), 1, 70);
				G.Gap = std::clamp(G.Gap * float(Had) / float(G.Count), .28f, 4.f);
			}
			Now.push_back(G);
		}
		if (bBoss && !bHadBoss)
		{
			const int King_ = KingFor(D, Turned);
			// With nobody else around there are more of them the longer it goes on.
			Now.push_back({ King_, Who.empty() ? std::min(1 + Number / 12, 5) : 1, 9, Who.empty() ? 1.f : 6.f });
			if (Who.empty()) { Now.back().Count = std::min(Now.back().Count, 5); bChanged = true; }
		}
		if (Now.empty()) { Now.push_back({ Who.empty() ? Surfer : Who[size_t(Number) % Who.size()], 6 + Number, .8f }); bChanged = true; }
		// Without its boss a boss wave needs another name.
		bChanged |= std::any_of(S.Groups.begin(), S.Groups.end(), [](const Group& G) { return G.Type == Local; }) != bBoss;
		if (bChanged) S.Name = CrowdName(bBoss ? Van : std::max_element(Now.begin(), Now.end(), [](const Group& A, const Group& B) { return A.Count < B.Count; })->Type);
		S.Groups = std::move(Now); S.Boss = -1;
		CloseWave(S);
		return S;
	}
	static std::mutex WaveLock;
	static std::map<int, Set>& MadeWaves() { static std::map<int, Set> All; return All; }
	const Set& DrawnWave(int Number)
	{
		Number = std::clamp(Number, 1, 9999);
		std::lock_guard<std::mutex> Sync(WaveLock);
		auto& All = MadeWaves(); auto Found = All.find(Number);
		if (Found == All.end()) Found = All.emplace(Number, WaveOf(Here(), Number)).first;
		return Found->second;
	}

	HandWave AsMade(const Draft& D, int Number)
	{
		HandWave W; W.Number = Number;
		const Set S = WaveOf(D, Number);
		const auto Nearest = [](const float (&List)[8], float V) { int Best = 0; for (int I = 1; I < 8; ++I) if (std::abs(List[I] - V) < std::abs(List[Best] - V)) Best = I; return Best; };
		for (const Group& G : S.Groups)
		{
			Troop T; T.Who = -1;
			for (int I = 0; I < GuestKinds; ++I) if (Guests[I] == G.Type) T.Who = I;
			for (int I = 0; I < ChiefKinds; ++I) if (Chiefs[I] == G.Type) T.Who = 32 + I;
			if (T.Who < 0 || int(W.Troops.size()) >= MostTroops) continue;
			T.Many = std::clamp(G.Count, 1, MostInTroop); T.Gap = Nearest(Gaps, G.Gap); T.Start = Nearest(Starts, G.At);
			W.Troops.push_back(T);
		}
		if (W.Troops.empty()) W.Troops.push_back({ 0, 8, 3, 0 });
		return W;
	}

	// ---- how hard it is
	float FairHealth(const Draft& D)
	{
		// Fitted to 81 drawn islands, so that the average robot wins about 60 of 100 games on Medium (harness/tide/fair.cpp).
		float Shortest = 1.e9f;
		for (const auto& R : D.Roads) { Trail T; T.Lay(R); Shortest = std::min(Shortest, T.Length); }
		if (D.Roads.empty()) return 1;
		const float Seen = std::max(100.f, SeenFrom(D));
		const float More = D.Roads.size() > 1 ? -.4819f - (D.bTide ? .5615f : 0) : 0;
		const float Rule = HabitFits(D, D.Law) ? HabitOf(D.Law).Worth : 1;
		return std::clamp(Rule * std::exp(-6.5321f + .6356f * std::log(Seen) + .3312f * std::log(std::max(100.f, Shortest)) + More), .25f, 2.2f);
	}
	int UsualCoins(const Draft& D)
	{
		const float Pay = float(D.Get(Dial::Pay)) * .01f; const int First = D.Get(Dial::First), Last = First + D.Get(Dial::Waves) - 1;
		// What a player would have earned by now. Who earns nothing later gets most of it at once.
		// Waves made by hand before the first one never come, so they pay nothing either.
		Draft Plain = D; Plain.ByHand.clear();
		const auto Earned = [](const Draft& Of, int From, int To) { float All = 0; for (int W = From; W < To; ++W) { All += float(62 + W*5); for (const Set::Some& K : WaveOf(Of, W).Coming) All += float(K.Count * Visitors[K.Type].Bounty); } return All; };
		float All = float(Grades[D.Get(Dial::Hard)].Coins);
		if (First > 1) All += Earned(Plain, 1, First) * (Pay > 0 ? std::max(.7f, Pay) : 1);
		if (Pay <= 0) All += Earned(D, First, Last) * .85f;
		return int(std::min(All, 60000.f) / 10) * 10;
	}

	// ---- the island itself
	static Relief HillsOf(const Draft& D, const std::vector<Strip>& Land)
	{
		constexpr float Much[HillKinds] = { 0, .45f, 1, 1.5f };
		const float High = Much[D.Hills];
		// Low in front and high at the back, with a few waves in it, so that no hill hides the road behind it.
		const auto Base = [High](Point P) { const float Back = std::clamp((930 - P.Y) / 760, 0.f, 1.f); return 2.2f + High * (14.5f * Back + 2.4f * std::sin(P.X / 173 + 1.1f) * std::cos(P.Y / 151)); };
		Relief R;
		R.Steps = D.Hills < 2 ? 3.f : 6.f;
		std::vector<Trail> Ways;
		for (const auto& Road : D.Roads)
		{
			Ways.emplace_back(); Ways.back().Lay(Road);
			std::vector<float> Up{ 0 }; for (size_t I = 1; I < Road.size(); ++I) Up.push_back(std::max(1.5f, Base(Road[I])));
			// Nobody wants to push a pram up a wall.
			const auto Climb = [&Road](size_t A, size_t B) { return Distance(Road[A], Road[B]) * Shape::Metre * .24f + .5f; };
			for (size_t I = 1; I < Up.size(); ++I) Up[I] = std::min(Up[I], Up[I-1] + Climb(I, I-1));
			for (size_t I = Up.size()-1; I-- > 1;) Up[I] = std::min(Up[I], Up[I+1] + Climb(I, I+1));
			R.Corners.push_back(std::move(Up));
		}
		for (float X = 130; X < 1400; X += 205) R.Tops.push_back({ { X, 100 }, 3 + High * (19 + 4 * std::sin(X / 190)) });
		for (float Y = 240; Y < 960; Y += 130) for (float X = 130 + (int(Y) % 260 > 130 ? 65.f : 0.f); X < 1400; X += 130)
		{
			const Point P{ X, Y }; float Far = 1.e6f;
			for (const Trail& T : Ways) Far = std::min(Far, T.From(P));
			if (Far > 100 && InlandOf(Land, P) > 20) R.Tops.push_back({ P, std::max(1.5f, Base(P) + High * (Y < 560 ? 2.f : -.6f)) });
		}
		return R;
	}
	void Install(const Draft& From)
	{
		Draft D = From; Mend(D);
		if (D.Roads.empty()) D.Roads = Pattern(0).Roads;
		{
			std::lock_guard<std::mutex> Sync(WaveLock);
			// Which ground it is: everything the land and what stands on it is built from.
			const Draft& Old = Here();
			const auto SamePools = [](const std::vector<Pool>& A, const std::vector<Pool>& B) { return std::equal(A.begin(), A.end(), B.begin(), B.end(), [](const Pool& P, const Pool& Q) { return P.At.X == Q.At.X && P.At.Y == Q.At.Y && P.Radius == Q.Radius; }); };
			const auto SameSquares = [](const std::vector<Square>& A, const std::vector<Square>& B) { return std::equal(A.begin(), A.end(), B.begin(), B.end(), [](const Square& P, const Square& Q) { return P.At.X == Q.At.X && P.At.Y == Q.At.Y && P.Kind == Q.Kind; }); };
			const auto SameRoads = [](const std::vector<std::vector<Point>>& A, const std::vector<std::vector<Point>>& B) { return std::equal(A.begin(), A.end(), B.begin(), B.end(), [](const std::vector<Point>& V, const std::vector<Point>& W) { return std::equal(V.begin(), V.end(), W.begin(), W.end(), [](Point P, Point Q) { return P.X == Q.X && P.Y == Q.Y; }); }); };
			if (!Drawings || Old.Look != D.Look || Old.Shore != D.Shore || Old.Hills != D.Hills || Old.Happens != D.Happens || Old.Law != D.Law || Old.bTide != D.bTide || Old.bSquares != D.bSquares
				|| !SameRoads(Old.Roads, D.Roads) || !SamePools(Old.Water, D.Water) || !SameSquares(Old.Squares, D.Squares)) ++Grounds;
			MadeWaves().clear(); Here() = D; ++Drawings;
		}
		const Draft& Now = Here();
		static std::string Line; Line = Now.By.empty() ? "Made by hand, with sand." : "By " + Now.By + ". Made by hand, with sand.";
		Island& I = Drawn();
		I.Name = Now.Name.c_str(); I.Line = Line.c_str();
		I.Hardness = Tier(Now.Get(Dial::Hard)); I.Opens = 0; I.Paint = Islands[DressOf(Now.Look)].Paint;
		I.Roads = Now.Roads; I.Pools = Now.Water; I.Rule = Now.bTide ? Split::Tide : Split::Turns; I.Fast = {};
		I.Health = FairHealth(Now) * float(Now.Get(Dial::Health)) * .01f; I.Pace = 1;
		I.Land = LandOf(Now); I.Squares = Now.bSquares ? Now.Squares : GoodSquares(Now); I.Stands.clear();
		DrawnRelief() = HillsOf(Now, I.Land);
		Event& E = DrawnEvent(); E = HappeningFits(Now, Now.Happens) ? HappeningOf(Now.Happens) : Event();
		DrawnCustom() = HabitFits(Now, Now.Law) ? HabitOf(Now.Law).Rule : Custom();
		OwnFirst = Now.Get(Dial::First); OwnWaves = OwnFirst + Now.Get(Dial::Waves) - 1;
		if (E.What != Happens::Nothing) E.First += OwnFirst - 1;
		Twist& T = DrawnRule();
		T.Pay = float(Now.Get(Dial::Pay)) * .01f; T.Large = float(Now.Get(Dial::Large)) * .01f; T.Pace = float(Now.Get(Dial::Pace)) * .01f;
		T.Lives = Now.Get(Dial::Lives); T.Most = Now.Get(Dial::Most); T.Roof = Now.Get(Dial::Roof);
		T.Coins = Now.Get(Dial::Coins) ? Now.Get(Dial::Coins) : UsualCoins(Now);
		T.Banned = ~Now.Towers & ((1u << Kinds) - 1);
		T.Nonstop = Now.bNonstop; T.Boxes = Now.bBoxes; T.Pure = Now.bPure; T.Apart = Now.bApart;
	}
}
