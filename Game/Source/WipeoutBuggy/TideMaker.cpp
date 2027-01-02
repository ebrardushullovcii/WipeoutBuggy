// Drawing an island: the road a hand has drawn, water, squares, and what is wrong with it. TideMakerCode.cpp has the codes, TideMakerPlay.cpp makes the island real.
#include "TideMaker.h"
#include <algorithm>
#include <cmath>
#include <random>

namespace Tide
{
	const DialKind& DialOf(Dial D)
	{
		static const DialKind All[Dials] = {
			{ "Level", "How tough surfers are, and how much tougher they get.", { 0, 1, 2, 3 }, 1, "", nullptr },
			{ "Waves", "How many waves until it's won.", { 5, 10, 15, 20, 25, 30, 35, 40, 50, 60 }, 3, "", nullptr },
			{ "First wave", "Start later and surfers are tougher, but there's more XP to begin with.", { 1, 5, 10, 15, 20, 25, 30, 40 }, 0, "", nullptr },
			{ "Lives", "How much water is in the tank.", { 1, 3, 5, 10, 15, 20, 30, 50, 100, 200 }, 5, "", nullptr },
			{ "XP at the start", "What everybody has for the first towers.", { 0, 100, 200, 300, 500, 800, 1200, 2000, 3500, 6000, 10000, 20000 }, 0, "", "Fair" },
			{ "XP for surfers", "None at all means: what you start with has to last.", { 0, 25, 50, 75, 100, 125, 150, 200, 300 }, 4, "%", "None" },
			{ "Surfers' health", "For everybody, on top of the level.", { 25, 50, 75, 100, 125, 150, 200, 300 }, 3, "%", nullptr },
			{ "Big ones' health", "Only for bosses and everybody big.", { 50, 75, 100, 150, 200, 300 }, 2, "%", nullptr },
			{ "Surfers' speed", "How fast everybody walks.", { 50, 75, 100, 115, 130, 150, 200 }, 2, "%", nullptr },
			{ "Towers at most", "Merging two makes room for one more.", { 0, 1, 2, 3, 4, 5, 6, 8, 10, 12, 15, 20 }, 0, "", "No limit" },
			{ "Highest step", "How far towers can be upgraded.", { 0, 1, 2, 3, 4, 5, 6 }, 6, "", "No upgrades" },
			{ "A boss every", "How many waves from one boss to the next.", { 0, 10, 7, 5, 4, 3, 2, 1 }, 1, " waves", "Never" }
		};
		return All[std::clamp(int(D), 0, Dials-1)];
	}
	const Crowd Crowds[] = {
		{ "Everybody", "The whole beach, a bit of everything.", (1u << GuestKinds) - 1 },
		{ "Crowds", "Weak ones, and lots of them.", 1u<<0 | 1u<<1 | 1u<<11 | 1u<<18 },
		{ "Heavyweights", "Few, but they can take it.", 1u<<2 | 1u<<7 | 1u<<8 | 1u<<9 | 1u<<16 },
		{ "In the air", "Kites and balloons. Bring a fan.", 1u<<3 | 1u<<12 },
		{ "Sneaks", "Towers can't see them. Cardboard, mostly.", 1u<<10 | 1u<<17 | 1u<<20 },
		{ "Fast ones", "Blink and they're past.", 1u<<1 | 1u<<5 | 1u<<13 },
		{ "Troublemakers", "They all do something annoying.", 1u<<2 | 1u<<14 | 1u<<15 | 1u<<16 | 1u<<19 },
		{ "Just bosses", "Nobody else. That's plenty.", 0 }
	};
	const int CrowdKinds = int(sizeof(Crowds) / sizeof(Crowds[0]));
	// New ones go to the end: codes count them.
	const char* const Dresses[] = { "Sunscreen Bay", "Rubber Ring", "Lazy River", "Cactus Crossing", "Flip-Flop", "Twin Piers", "Low Tide", "Slippery Slope", "Sandcastle", "Rush Hour", "Short Cut", "Four Winds", "Roundabout", "The King's Stage", "Carousel", "Stepping Stones", "Gold Mile", "Extension Cord", "Lookout", "Spring Cleaning", "Iceberg", "Lighthouse Point", "Bargain Bay", "Lost in the Corn" };
	const int DressKinds = int(sizeof(Dresses) / sizeof(Dresses[0]));
	int DressOf(int Look)
	{
		const std::string Name = Dresses[std::clamp(Look, 0, DressKinds-1)];
		for (int I = 0; I < Maps; ++I) if (Name == Islands[I].Name) return I;
		return 0;
	}
	static const std::vector<Event>& EveryHappening()
	{
		static const std::vector<Event> All = {
			{},
			{ Happens::BigWave, "The big one", "A big wave is on its way. It washes over everything in front!", "Hold them in front until it comes.", 3, 4, 20, 9, { {740,1060}, {740,765} }, 90, 0, 0, true, .35f, 260, 4 },
			{ Happens::Ring, "The rubber ring", "Somebody has let go of the big rubber ring. It rolls all the way down!", "The closer together they are, the more it knocks over.", 3, 4, 16, 14, {}, 430, 52, 0, false, .3f, 170, 0 },
			{ Happens::Sandstorm, "Sandstorm", "A sandstorm is coming. Nobody will see far and nobody will run!", "Towers right beside the road don't mind.", 3, 4, 9, 18, {}, 0, 0, 0, false, 0, 0, 0, .72f, .8f },
			{ Happens::Castle, "The castle contest", "Today is the castle contest. Everybody will stop and look!", "They crowd around it. Cover that place.", 3, 4, 4, 40, {}, 0, 75, 0, false, 0, 0, 0 },
			{ Happens::KingTide, "King tide", "King tide! The road goes under, and surfers are fast on water.", "Wet surfers take twice as much from Lightning.", 4, 4, 9, 13, {}, 0, 0, 0, false, 0, 0, 0, 1.3f, 1 },
			{ Happens::Encore, "Encore", "The king wants an encore. Everybody sings along!", "They walk in time with the music: fast, then not at all.", 4, 4, 10, 20, {}, 0, 0, 0, false, 0, 0, 0 },
			{ Happens::Flood, "High water", "The water is rising. Every bridge will be under it!", "Nobody is fast on a wet bridge. Aim there.", 3, 4, 10, 18, {}, 0, 0, 0, false, 0, 0, 0, .42f, 1 },
			{ Happens::Winds, "The wind turns", "The wind turns with every wave. Whoever has it behind them runs!", "Surfers into the wind crawl, so that road can wait.", 2, 1, 0, 1.e6f },
			{ Happens::FleaMarket, "Flea market", "Flea market tomorrow! Everybody will stop at every stall.", "Three stalls, three stops. Aim there.", 3, 4, 10, 15 },
			{ Happens::BlackIce, "Black ice", "The road will freeze! Whoever is slowed down there falls over.", "Slow them down and they land on their nose.", 3, 4, 10, 12, {}, 0, 0, 0, false, 0, 0, 0, 1.3f },
			{ Happens::HappyHour, "Happy hour", "Happy hour! Surfers pay the gold price everywhere.", "Keep your abilities for it.", 3, 4, 10, 14 },
			{ Happens::Closing, "Closing sale", "Closing sale! For a few seconds everything is half price.", "Buy now, while they walk.", 3, 4, 14, 12 },
			{ Happens::LowCloud, "Low clouds", "Clouds are coming in. Up there nobody will see far!", "The towers at the bottom don't mind.", 3, 4, 9, 15 }
		};
		return All;
	}
	const int HappeningKinds = 14;
	const Event& HappeningOf(int Which) { const auto& All = EveryHappening(); return All[size_t(std::clamp(Which, 0, int(All.size())-1))]; }

	static const std::vector<Habit>& EveryHabit()
	{
		static const std::vector<Habit> All = {
			{ "None", 1, {} },
			{ "Gold road", .86f, { Quirk::Gold, "On gold, surfers pay triple. Before it, only half.", {}, .5f, 3, .76f } },
			{ "Half price", 1.16f, { Quirk::Sale, "Every wave another tower is half price, upgrades too." } },
			{ "Good view", 1.22f, { Quirk::Lookout, "The higher a tower stands, the farther it sees.", {}, .84f, 1.36f } }
		};
		return All;
	}
	const int HabitKinds = 4;
	const Habit& HabitOf(int Which) { const auto& All = EveryHabit(); return All[size_t(std::clamp(Which, 0, int(All.size())-1))]; }
	bool HabitFits(const Draft& D, int Which)
	{
		const Quirk W = HabitOf(Which).Rule.What;
		return W == Quirk::Gold ? D.Roads.size() == 1 : W == Quirk::Lookout ? D.Hills > 0 : true;
	}

	Draft::Draft()
	{
		for (int I = 0; I < Dials; ++I) Knob[I] = DialOf(Dial(I)).Usual;
	}
	static bool Same(const std::vector<Point>& A, const std::vector<Point>& B)
	{
		return A.size() == B.size() && std::equal(A.begin(), A.end(), B.begin(), [](Point P, Point Q) { return P.X == Q.X && P.Y == Q.Y; });
	}
	/** Whether two drawings play the same. Who has won one of them doesn't matter. */
	bool Draft::operator==(const Draft& B) const
	{
		if (Name != B.Name || By != B.By || Look != B.Look || Shore != B.Shore || Hills != B.Hills || Happens != B.Happens || Law != B.Law || bTide != B.bTide || bSquares != B.bSquares) return false;
		if (bNonstop != B.bNonstop || bBoxes != B.bBoxes || bPure != B.bPure || bApart != B.bApart || Towers != B.Towers || Invited != B.Invited || Kings != B.Kings) return false;
		if (Roads.size() != B.Roads.size() || Water.size() != B.Water.size() || ByHand.size() != B.ByHand.size()) return false;
		for (size_t I = 0; I < Roads.size(); ++I) if (!Same(Roads[I], B.Roads[I])) return false;
		for (size_t I = 0; I < Water.size(); ++I) if (Water[I].At.X != B.Water[I].At.X || Water[I].At.Y != B.Water[I].At.Y || Water[I].Radius != B.Water[I].Radius) return false;
		if (bSquares)
		{
			if (Squares.size() != B.Squares.size()) return false;
			for (size_t I = 0; I < Squares.size(); ++I) if (Squares[I].At.X != B.Squares[I].At.X || Squares[I].At.Y != B.Squares[I].At.Y || Squares[I].Kind != B.Squares[I].Kind) return false;
		}
		for (int I = 0; I < Dials; ++I) if (Knob[I] != B.Knob[I]) return false;
		for (size_t I = 0; I < ByHand.size(); ++I)
		{
			const HandWave &V = ByHand[I], &W = B.ByHand[I];
			if (V.Number != W.Number || V.Troops.size() != W.Troops.size()) return false;
			for (size_t K = 0; K < V.Troops.size(); ++K) if (V.Troops[K].Who != W.Troops[K].Who || V.Troops[K].Many != W.Troops[K].Many || V.Troops[K].Gap != W.Troops[K].Gap || V.Troops[K].Start != W.Troops[K].Start) return false;
		}
		return true;
	}

	// ---- the grid
	static float Snapped(float V, float Low, float High) { return std::isfinite(V) ? std::clamp(std::round(V / GridStep) * GridStep, Low, High) : Low; }
	static Point Inner(Point P) { return { Snapped(P.X, WestEnd, EastEnd), Snapped(P.Y, BackEnd, FrontEnd) }; }
	/** The place in the sea closest to this one: in the west, the east or in front. Nobody comes from the back, because the player couldn't see them. */
	static Point Seaward(Point P)
	{
		const float West = P.X - 79, East = 1402 - P.X, Front = 970 - P.Y;
		if (Front < West && Front < East) return { Snapped(P.X, 200, EastEnd - 80), FrontSea };
		return { West <= East ? WestSea : EastSea, Snapped(P.Y, 200, 880) };
	}
	static bool AtSea(Point P) { return P.X == WestSea || P.X == EastSea || P.Y == FrontSea; }
	static float ToShore(Point P) { return std::min({ P.X - 79, 1402 - P.X, 970 - P.Y }); }

	void Mend(Draft& D)
	{
		D.Name = CleanName(D.Name); D.By = CleanName(D.By, 16);
		if (D.Name.empty()) D.Name = "My island";
		D.Look = std::clamp(D.Look, 0, DressKinds-1); D.Shore = std::clamp(D.Shore, 0, ShoreKinds-1); D.Hills = std::clamp(D.Hills, 0, HillKinds-1); D.Happens = std::clamp(D.Happens, 0, HappeningKinds-1); D.Law = std::clamp(D.Law, 0, HabitKinds-1);
		for (int I = 0; I < Dials; ++I) D.Knob[I] = std::clamp(D.Knob[I], 0, int(DialOf(Dial(I)).Values.size())-1);
		D.Towers &= (1u << Kinds) - 1; D.Invited &= (1u << GuestKinds) - 1; D.Kings &= (1u << ChiefKinds) - 1;
		if (!D.Invited && !D.Kings) D.Invited = 1;
		if (int(D.Roads.size()) > Draft::MostRoads) D.Roads.resize(Draft::MostRoads);
		const Point Tank = D.Roads.empty() || D.Roads[0].empty() ? Point{ 740, 544 } : Inner(D.Roads[0].back());
		for (auto& R : D.Roads)
		{
			if (R.empty()) R.push_back({ WestSea, 544 });
			if (int(R.size()) > Draft::MostCorners) R.erase(R.begin() + Draft::MostCorners - 1, R.end() - 1);
			if (!AtSea(R[0])) R[0] = Seaward(R[0]);
			else if (R[0].Y == FrontSea) R[0].X = Snapped(R[0].X, 200, EastEnd - 80);
			else R[0].Y = Snapped(R[0].Y, 200, 880);
			// Two corners in one place would be a corner without a direction.
			std::vector<Point> Good{ R[0] };
			for (size_t I = 1; I + 1 < R.size(); ++I) if (const Point P = Inner(R[I]); Distance(P, Good.back()) >= 24 && Distance(P, Tank) >= 24) Good.push_back(P);
			Good.push_back(Tank);
			R = std::move(Good);
		}
		if (D.Roads.size() < 2) D.bTide = false;
		for (Pool& W : D.Water)
		{
			W.At = { Snapped(W.At.X, 80, 1400), Snapped(W.At.Y, 120, 968) };
			float Best = WaterSizes[0]; for (const float S : WaterSizes) if (std::abs(S - W.Radius) < std::abs(Best - W.Radius)) Best = S;
			W.Radius = Best;
		}
		// The tank stays dry, whatever moves.
		if (!D.Roads.empty()) D.Water.erase(std::remove_if(D.Water.begin(), D.Water.end(), [&](const Pool& W) { return Distance(W.At, Tank) < W.Radius + 84; }), D.Water.end());
		if (int(D.Water.size()) > Draft::MostWater) D.Water.resize(Draft::MostWater);
		if (!D.bSquares) D.Squares.clear();
		if (int(D.Squares.size()) > Draft::MostSquares) D.Squares.resize(Draft::MostSquares);
		for (Square& Q : D.Squares) { Q.At = { Snapped(Q.At.X, 128, 1352), Snapped(Q.At.Y, 184, 912) }; Q.Kind = std::clamp(Q.Kind, 0, int(ForXp)); }
		const int Last = D.Get(Dial::First) + D.Get(Dial::Waves) - 1;
		D.ByHand.erase(std::remove_if(D.ByHand.begin(), D.ByHand.end(), [&](const HandWave& W) { return W.Troops.empty() || W.Number < 1 || W.Number > Last; }), D.ByHand.end());
		std::stable_sort(D.ByHand.begin(), D.ByHand.end(), [](const HandWave& A, const HandWave& B) { return A.Number < B.Number; });
		D.ByHand.erase(std::unique(D.ByHand.begin(), D.ByHand.end(), [](const HandWave& A, const HandWave& B) { return A.Number == B.Number; }), D.ByHand.end());
		if (int(D.ByHand.size()) > Draft::MostByHand) D.ByHand.resize(Draft::MostByHand);
		for (HandWave& W : D.ByHand)
		{
			if (int(W.Troops.size()) > MostTroops) W.Troops.resize(MostTroops);
			int Left = MostInWave, Bosses = MostChiefs;
			for (Troop& T : W.Troops)
			{
				T.Who = T.Who >= 32 ? 32 + std::clamp(T.Who - 32, 0, ChiefKinds-1) : std::clamp(T.Who, 0, GuestKinds-1);
				int& Room = T.Who >= 32 ? Bosses : Left;
				T.Many = std::clamp(T.Many, 1, std::max(1, std::min(MostInTroop, Room))); Room -= T.Many;
				T.Gap = std::clamp(T.Gap, 0, 7); T.Start = std::clamp(T.Start, 0, 7);
			}
		}
	}

	// ---- room and worries
	static std::vector<Trail> Laid(const Draft& D)
	{
		std::vector<Trail> All;
		for (const auto& R : D.Roads) if (R.size() > 1) { All.emplace_back(); All.back().Lay(R); }
		return All;
	}
	/** The same as Match::Ground, for an island that isn't there yet. */
	static bool Fits(const Draft& D, const std::vector<Trail>& Roads, const std::vector<Strip>& Land, Point P, float Spare = 0)
	{
		if (Roads.empty() || P.Y < 177 || P.Y > 914 || InlandOf(Land, P) < 48 + Spare || Distance(P, Roads[0].Nodes.back()) < 123 + Spare) return false;
		for (const Pool& W : D.Water) if (Distance(P, W.At) < W.Radius + 30 + Spare) return false;
		for (const Trail& R : Roads) if (R.From(P) < 76 + Spare) return false;
		return true;
	}
	std::vector<Strip> LandOf(const Draft& D)
	{
		std::vector<Strip> All;
		if (D.Shore == 0) return All;
		const float R = D.Shore == 1 ? 236.f : 168.f;
		const auto Keep = [R](Point P) { return Point{ std::clamp(P.X, 79 + R, 1402 - R), std::clamp(P.Y, 118 + R, 970 - R) }; };
		for (const auto& Road : D.Roads)
		{
			Point From = Keep(Road[0]);
			for (size_t I = 1; I < Road.size(); ++I)
			{
				const Point To = Keep(Road[I]);
				// Small wiggles don't show in the shore, and every strip costs time.
				if (I + 1 < Road.size() && Distance(From, To) < 70) continue;
				const bool bKnown = std::any_of(All.begin(), All.end(), [&](const Strip& S) { return DistSq(S.A, From) + DistSq(S.B, To) < 1; });
				if (!bKnown) All.push_back({ From, To, R });
				From = To;
			}
		}
		return All;
	}
	int RoomFor(const Draft& D)
	{
		const auto Roads = Laid(D); const auto Land = LandOf(D);
		std::vector<Point> Taken;
		for (float Y = 180; Y <= 912; Y += 24) for (float X = 128; X <= 1352; X += 24)
		{
			const Point P{ X, Y };
			if (std::any_of(Taken.begin(), Taken.end(), [P](Point Q) { return DistSq(P, Q) < 97.f*97.f; }) || !Fits(D, Roads, Land, P)) continue;
			// A tower that reaches no road is no use to anybody.
			if (std::none_of(Roads.begin(), Roads.end(), [P](const Trail& R) { return R.From(P) < 190; })) continue;
			Taken.push_back(P);
		}
		return int(Taken.size());
	}
	float SeenFrom(const Draft& D)
	{
		constexpr int Best = 20;
		const auto Roads = Laid(D); const auto Land = LandOf(D);
		std::vector<float> Seen;
		for (float Y = 180; Y < 914; Y += 24) for (float X = 130; X < 1354; X += 24)
		{
			if (!Fits(D, Roads, Land, { X, Y })) continue;
			float Much = 0;
			for (const Trail& R : Roads) for (float A = 0; A < R.Length; A += 15) if (DistSq(R.At(A), { X, Y }) < 213.f*213.f) Much += 15;
			Seen.push_back(Much);
		}
		std::sort(Seen.rbegin(), Seen.rend());
		float Sum = 0; const int Count = std::min(Best, int(Seen.size()));
		for (int I = 0; I < Count; ++I) Sum += Seen[size_t(I)];
		return Count ? Sum / float(Count) : 0;
	}
	static bool Brings(const Draft& D, std::initializer_list<int> Who)
	{
		for (const int W : Who)
		{
			for (int I = 0; I < GuestKinds; ++I) if (Guests[I] == W && (D.Invited >> I & 1)) return true;
			for (const HandWave& H : D.ByHand) for (const Troop& T : H.Troops) if (WhoIs(T.Who) == W) return true;
		}
		return false;
	}
	std::vector<Worry> Worries(const Draft& D)
	{
		std::vector<Worry> All;
		if (D.Roads.empty()) { All.push_back({ Trouble::NoRoad, true, { 740, 544 }, "Draw a road first. Start in the sea and end where the tank should stand." }); return All; }
		const auto Roads = Laid(D); const Point Tank = D.Roads[0].back();
		float Sum = 0;
		for (const Trail& R : Roads)
		{
			Sum += R.Length;
			if (R.Length < 800) All.push_back({ Trouble::Short, true, R.At(R.Length * .5f), "This road is too short. They'd be at the tank before you've built anything." });
			else if (R.Length < 1500 && Roads.size() == 1) All.push_back({ Trouble::Short, false, R.At(R.Length * .5f), "A short road. A few more bends give towers more time." });
			if (R.Length > 9000) All.push_back({ Trouble::Long, true, R.At(R.Length * .5f), "This road is too long. Nobody has that much vacation." });
		}
		if (Sum > 17000 && All.empty()) All.push_back({ Trouble::Long, true, Tank, "All these roads together are too long. Make one of them shorter." });
		// Side by side with itself, closer than a road is wide
		for (const Trail& R : Roads)
		{
			bool bFound = false;
			for (float A = 0; A < R.Length && !bFound; A += 40)
			{
				float Beside = 0;
				for (float B = A + 220; B < R.Length; B += 20) Beside = DistSq(R.At(A), R.At(B)) < 52.f*52.f ? Beside + 20 : std::max(0.f, Beside - 20);
				if (Beside > 150) { bFound = true; All.push_back({ Trouble::Itself, false, R.At(A), "The road lies on top of itself here. A little more room looks better." }); }
			}
			if (bFound) break;
		}
		const bool bStopped = std::any_of(All.begin(), All.end(), [](const Worry& W) { return W.bStops; });
		if (!bStopped)
		{
			const int Room = RoomFor(D);
			if (Room < 4) All.push_back({ Trouble::NoRoom, true, Tank, "There's no room for towers. Leave more land beside the road." });
			else if (Room < 9) All.push_back({ Trouble::LittleRoom, false, Tank, "Only a few towers fit here. That can be fun, or very short." });
		}
		const auto Has = [&D](std::initializer_list<int> Some) { for (const int K : Some) if (D.Towers >> K & 1) return true; return false; };
		if (!Has({ Cannon, Ice, Fan, Zap, Whirlpool, Ramp, Light, Guard, Urchin, Crab, Shirt })) All.push_back({ Trouble::NoTowers, true, Tank, "No tower here can stop anybody. Allow at least one that hurts." });
		else
		{
			bool bAir = false; for (int K = 0; K < Kinds; ++K) bAir |= (D.Towers >> K & 1) && Kits[K].Air;
			if (!bAir && Brings(D, { Kite, Balloon })) All.push_back({ Trouble::NoAir, false, Tank, "Somebody here flies, and no tower you allow can hit them." });
			if (!Has({ Cannon, Fan, Whirlpool, Light }) && Brings(D, { Sneak })) All.push_back({ Trouble::NoSight, false, Tank, "Nobody here can see the sneaks in their boxes. A lighthouse, water or wind would help." });
		}
		std::stable_sort(All.begin(), All.end(), [](const Worry& A, const Worry& B) { return A.bStops > B.bStops; });
		return All;
	}
	bool Playable(const Draft& D)
	{
		for (const Worry& W : Worries(D)) if (W.bStops) return false;
		return true;
	}

	// ---- drawing
	static float Aside(Point P, Point A, Point B)
	{
		const Point D = B - A, E = P - A;
		return Distance(P, A + D * std::clamp((D.X*E.X + D.Y*E.Y) / std::max(.01f, D.X*D.X + D.Y*D.Y), 0.f, 1.f));
	}
	/** Only the points that matter: what is left out lies within Slack of the line. */
	static std::vector<Point> Simpler(const std::vector<Point>& Line, float Slack)
	{
		if (Line.size() < 3) return Line;
		std::vector<char> Keep(Line.size(), 0); Keep.front() = Keep.back() = 1;
		std::vector<std::pair<size_t, size_t>> Open{ { 0, Line.size()-1 } };
		while (!Open.empty())
		{
			const auto [A, B] = Open.back(); Open.pop_back();
			float Most = Slack; size_t Which = 0;
			for (size_t I = A + 1; I < B; ++I) if (const float Far = Aside(Line[I], Line[A], Line[B]); Far > Most) { Most = Far; Which = I; }
			if (Which) { Keep[Which] = 1; Open.push_back({ A, Which }); Open.push_back({ Which, B }); }
		}
		std::vector<Point> Out;
		for (size_t I = 0; I < Line.size(); ++I) if (Keep[I]) Out.push_back(Line[I]);
		return Out;
	}
	int Trace(Draft& D, const std::vector<Point>& Drawn, int Road)
	{
		std::vector<Point> Line;
		for (const Point P : Drawn)
		{
			if (!std::isfinite(P.X) || !std::isfinite(P.Y)) continue;
			const Point Q{ std::clamp(P.X, 0.f, 1480.f), std::clamp(P.Y, 60.f, 1080.f) };
			if (Line.empty() || Distance(Q, Line.back()) > 6) Line.push_back(Q);
			if (Line.size() > 6000) break;
		}
		if (Line.size() < 2) return -1;
		const int Count = int(D.Roads.size());
		const bool bNew = Road < 0 || Road >= Count;
		if (bNew && Count >= Draft::MostRoads) return -1;
		const bool bOnly = Count == 0 || (!bNew && Count == 1);
		// Many people start at the tank, because that's where they look first.
		const auto Turn = [&Line] { std::reverse(Line.begin(), Line.end()); };
		if (bOnly) { if (ToShore(Line.front()) > 120 && ToShore(Line.back()) < 40) Turn(); }
		else if (const Point T = D.Roads[0].back(); Distance(Line.front(), T) < 110 && Distance(Line.back(), T) > 160) Turn();
		const Point Start = Seaward(Line.front()); const Point Tank = bOnly ? Inner(Line.back()) : D.Roads[0].back();
		// Where it ends on another road, everybody goes on along that one.
		std::vector<Point> Rest;
		if (!bOnly && Distance(Line.back(), Tank) > 110)
		{
			// Whoever draws across a road and stops a little behind it means the road, so the last place where they meet counts.
			for (size_t At = Line.size(); At-- > 0 && Rest.empty();)
			{
				float Near = 64;
				for (int I = 0; I < Count; ++I)
				{
					if (I == Road) continue;
					const auto& R = D.Roads[size_t(I)];
					for (size_t K = 1; K < R.size(); ++K) if (const float Far = Aside(Line[At], R[K-1], R[K]); Far < Near) { Near = Far; Rest.assign(R.begin() + long(K), R.end()); }
				}
				if (!Rest.empty()) Line.resize(At + 1);
			}
		}
		if (Rest.empty()) Rest.push_back(Tank);
		// Out of the sea first, so that only corners on land are left.
		while (Line.size() > 1 && ToShore(Line.front()) < 30) Line.erase(Line.begin());
		if (bOnly || Distance(Line.back(), Rest.front()) < 90) Line.pop_back();
		const int Room = std::max(2, Draft::MostCorners - 1 - int(Rest.size()));
		std::vector<Point> Few;
		for (float Slack = 13; Slack < 400; Slack *= 1.3f)
		{
			Few.clear();
			if (!Line.empty())
			{
				std::vector<Point> Whole{ Start }; Whole.insert(Whole.end(), Line.begin(), Line.end()); Whole.push_back(Rest.front());
				const auto Kept = Simpler(Whole, Slack);
				for (size_t I = 1; I + 1 < Kept.size(); ++I)
				{
					const Point P = Inner(Kept[I]);
					// Corners need a little room, or the bend between them is a kink.
					if (!Few.empty() && Distance(P, Few.back()) < 56) continue;
					if (Distance(P, Rest.front()) < 56) continue;
					Few.push_back(P);
				}
			}
			if (int(Few.size()) <= Room) break;
		}
		if (int(Few.size()) > Room) Few.resize(size_t(Room));
		std::vector<Point> Made{ Start };
		Made.insert(Made.end(), Few.begin(), Few.end()); Made.insert(Made.end(), Rest.begin(), Rest.end());
		if (bNew) { D.Roads.push_back(Made); Road = Count; } else D.Roads[size_t(Road)] = Made;
		D.bProven = false;
		Mend(D);
		return Road;
	}
	void MoveCorner(Draft& D, int Road, int Corner, Point To)
	{
		if (Road < 0 || Road >= int(D.Roads.size()) || Corner < 0 || Corner >= int(D.Roads[size_t(Road)].size()) || !std::isfinite(To.X) || !std::isfinite(To.Y)) return;
		const Point Was = D.Roads[size_t(Road)][size_t(Corner)], Now = Corner ? Inner(To) : Seaward(To);
		if (Was.X == Now.X && Was.Y == Now.Y) return;
		// Roads that run together stay together.
		for (auto& R : D.Roads) for (size_t I = 0; I < R.size(); ++I) if ((I == 0) == (Corner == 0) && R[I].X == Was.X && R[I].Y == Was.Y) R[I] = Now;
		D.bProven = false;
		const Point Tank = D.Roads[0].back();
		D.Water.erase(std::remove_if(D.Water.begin(), D.Water.end(), [&](const Pool& W) { return Distance(W.At, Tank) < W.Radius + 84; }), D.Water.end());
	}
	bool AddCorner(Draft& D, int Road, Point At)
	{
		if (Road < 0 || Road >= int(D.Roads.size()) || int(D.Roads[size_t(Road)].size()) >= Draft::MostCorners) return false;
		auto& R = D.Roads[size_t(Road)];
		size_t Where = 1; float Near = 1.e9f;
		for (size_t I = 1; I < R.size(); ++I) if (const float Far = Aside(At, R[I-1], R[I]); Far < Near) { Near = Far; Where = I; }
		const Point P = Inner(At);
		if (Distance(P, R[Where]) < 40 || Distance(P, R[Where-1]) < 40) return false;
		R.insert(R.begin() + long(Where), P); D.bProven = false;
		return true;
	}
	bool DropCorner(Draft& D, int Road, int Corner)
	{
		if (Road < 0 || Road >= int(D.Roads.size())) return false;
		auto& R = D.Roads[size_t(Road)];
		if (Corner < 1 || Corner + 1 >= int(R.size()) || R.size() < 4) return false;
		R.erase(R.begin() + Corner); D.bProven = false;
		return true;
	}
	bool DropRoad(Draft& D, int Road)
	{
		if (Road < 0 || Road >= int(D.Roads.size())) return false;
		D.Roads.erase(D.Roads.begin() + Road); D.bProven = false;
		if (D.Roads.size() < 2) D.bTide = false;
		return true;
	}
	bool CornerAt(const Draft& D, Point P, float Near, int& Road, int& Corner)
	{
		bool bFound = false;
		for (size_t R = 0; R < D.Roads.size(); ++R) for (size_t I = 0; I < D.Roads[R].size(); ++I)
			if (const float Far = Distance(P, D.Roads[R][I]); Far < Near) { Near = Far; Road = int(R); Corner = int(I); bFound = true; }
		return bFound;
	}
	bool AddWater(Draft& D, Point P, int Size)
	{
		if (int(D.Water.size()) >= Draft::MostWater || !std::isfinite(P.X) || !std::isfinite(P.Y)) return false;
		const float R = WaterSizes[std::clamp(Size, 0, 2)]; const Point At{ Snapped(P.X, 80, 1400), Snapped(P.Y, 120, 968) };
		if (!D.Roads.empty() && Distance(At, D.Roads[0].back()) < R + 84) return false;
		for (const Pool& W : D.Water) if (Distance(W.At, At) < std::max(W.Radius, R) * .6f) return false;
		D.Water.push_back({ At, R }); D.bProven = false;
		return true;
	}
	bool DropWater(Draft& D, Point P)
	{
		const size_t Had = D.Water.size();
		D.Water.erase(std::remove_if(D.Water.begin(), D.Water.end(), [P](const Pool& W) { return Distance(P, W.At) < W.Radius + 14; }), D.Water.end());
		D.bProven &= D.Water.size() == Had;
		return D.Water.size() != Had;
	}
	bool Mark(Draft& D, Point P, int Kind)
	{
		if (!std::isfinite(P.X) || !std::isfinite(P.Y)) return false;
		// Only what really changes something turns the island's own squares into hand-made ones.
		std::vector<Square> All = D.bSquares ? D.Squares : GoodSquares(D);
		const auto Take = [&D,&All] { D.Squares = std::move(All); D.bSquares = true; D.bProven = false; };
		for (size_t I = 0; I < All.size(); ++I) if (Distance(All[I].At, P) < 60)
		{
			Take();
			if (D.Squares[I].Kind == Kind) D.Squares.erase(D.Squares.begin() + long(I)); else D.Squares[I].Kind = std::clamp(Kind, 0, int(ForXp));
			return true;
		}
		const Point At{ Snapped(P.X, 128, 1352), Snapped(P.Y, 184, 912) };
		if (int(All.size()) >= Draft::MostSquares || !Fits(D, Laid(D), LandOf(D), At)) return false;
		for (const Square& Q : All) if (Distance(Q.At, At) < 100) return false;
		Take(); D.Squares.push_back({ At, std::clamp(Kind, 0, int(ForXp)) });
		return true;
	}
	std::vector<Square> GoodSquares(const Draft& D)
	{
		const auto Roads = Laid(D); const auto Land = LandOf(D);
		struct Place { Point At; float Sees; };
		std::vector<Place> All;
		for (float Y = 184; Y <= 912; Y += 32) for (float X = 128; X <= 1352; X += 32)
		{
			const Point P{ X, Y };
			if (!Fits(D, Roads, Land, P, 4)) continue;
			float Sees = 0; for (const Trail& R : Roads) for (float A = 0; A < R.Length; A += 40) Sees += Distance(P, R.At(A)) < 210;
			if (Sees > 0) All.push_back({ P, Sees });
		}
		std::stable_sort(All.begin(), All.end(), [](const Place& A, const Place& B) { return A.Sees > B.Sees; });
		std::vector<Square> Out;
		const int Want = std::min(7, RoomFor(D) / 4);
		const auto Far = [&Out](Point P, float Least) { return std::none_of(Out.begin(), Out.end(), [&](const Square& Q) { return Distance(Q.At, P) < Least; }); };
		constexpr int Order[7] = { ForCrowds, ForCrowds, ForFlyers, ForSlow, ForStrong, ForFar, ForXp };
		for (int I = 0; I < Want && !All.empty(); ++I)
		{
			// Two side by side in the best place, so that they can merge. The others lie all over the island, each a little less good than the one before.
			const size_t From = I < 2 ? 0 : All.size() * size_t(I - 2) / 8;
			const float Least = I == 1 ? 104.f : 170.f;
			for (size_t K = From; K < All.size(); ++K) if (Far(All[K].At, Least) && (I != 1 || Distance(Out[0].At, All[K].At) < 170)) { Out.push_back({ All[K].At, Order[I] }); break; }
		}
		return Out;
	}
	bool HappeningFits(const Draft& D, int Which)
	{
		const Happens W = HappeningOf(Which).What;
		if (W == Happens::Winds) return D.Roads.size() > 1;
		// Some only mean something where that rule holds.
		const Quirk Needs = W == Happens::HappyHour ? Quirk::Gold : W == Happens::Closing ? Quirk::Sale : W == Happens::LowCloud ? Quirk::Lookout : Quirk::None;
		if (Needs != Quirk::None) return HabitOf(D.Law).Rule.What == Needs && HabitFits(D, D.Law);
		if (W != Happens::Flood) return true;
		for (const Trail& R : Laid(D)) for (float A = 60; A < R.Length; A += 30) for (const Pool& P : D.Water) if (Distance(R.At(A), P.At) < P.Radius) return true;
		return false;
	}

	// ---- ready-made ones
	const Ready PatternNames[Patterns] = {
		{ "Duck Pond", "A few bends and a pond with a bridge." }, { "The Snail", "Round and round, and the tank in the middle." },
		{ "Two Front Doors", "One road from each side." }, { "The Pretzel", "A road that crosses itself twice." },
		{ "Zigzag", "Left, right, left, right. Good for everything that reaches far." }, { "Soggy Bottom", "More water than land, and four bridges." },
		{ "Three Cheers", "Three roads that all become one." }, { "No Time at All", "A short road. Be quick." }
	};
	Draft Known(int Dress)
	{
		const Island& I = Islands[DressOf(Dress)];
		Draft D; D.Name = I.Name; D.Look = std::clamp(Dress, 0, DressKinds-1);
		if (int(I.Roads.size()) > Draft::MostRoads) return D;
		D.Roads = I.Roads; D.Water = I.Pools; D.bTide = I.Rule == Split::Tide;
		D.Squares = I.Squares; D.bSquares = !I.Squares.empty();
		// What it does by itself and its own rule come along where a drawing can have them.
		const int Map = DressOf(Dress);
		for (int K = 1; K < HabitKinds; ++K) if (HabitOf(K).Rule.What == CustomOf(Map).What) D.Law = K;
		for (int K = 1; K < HappeningKinds; ++K) if (HappeningOf(K).What == Events[Map].What) D.Happens = K;
		Mend(D);
		if (!HabitFits(D, D.Law)) D.Law = 0;
		if (!HappeningFits(D, D.Happens)) D.Happens = 0;
		return D;
	}
	Draft Pattern(int Which)
	{
		Draft D;
		Which = std::clamp(Which, 0, Patterns-1);
		D.Name = PatternNames[Which].Name;
		switch (Which)
		{
		default:
			D.Roads = { { { 40, 360 }, { 264, 320 }, { 424, 232 }, { 624, 280 }, { 640, 480 }, { 480, 608 }, { 480, 784 }, { 680, 848 }, { 896, 776 }, { 920, 552 }, { 1000, 344 }, { 1176, 320 }, { 1240, 528 } } };
			D.Water = { { { 776, 640 }, 78 }, { { 856, 664 }, 78 }, { { 936, 680 }, 52 } };
			break;
		case 1:
			D.Look = 1;
			D.Roads = { { { 40, 696 }, { 200, 808 }, { 480, 880 }, { 880, 880 }, { 1184, 776 }, { 1272, 544 }, { 1168, 312 }, { 880, 216 }, { 520, 224 }, { 320, 384 }, { 352, 592 }, { 560, 688 }, { 880, 680 }, { 1024, 544 }, { 920, 408 }, { 712, 432 } } };
			break;
		case 2:
			D.Look = 5; D.Happens = 8;
			D.Roads = { { { 40, 320 }, { 280, 272 }, { 456, 376 }, { 424, 584 }, { 256, 712 }, { 392, 848 }, { 600, 768 }, { 728, 592 } }, { { 1440, 760 }, { 1208, 816 }, { 1024, 712 }, { 1048, 504 }, { 1224, 376 }, { 1088, 240 }, { 872, 312 }, { 728, 592 } } };
			break;
		case 3:
			D.Look = 4; D.Happens = 2;
			D.Roads = { { { 40, 800 }, { 304, 824 }, { 520, 688 }, { 720, 480 }, { 944, 264 }, { 1184, 272 }, { 1256, 496 }, { 1120, 680 }, { 872, 656 }, { 640, 440 }, { 456, 232 }, { 240, 288 }, { 232, 512 }, { 424, 608 } } };
			break;
		case 4:
			D.Look = 3;
			D.Roads = { { { 40, 264 }, { 1240, 232 }, { 1256, 432 }, { 264, 416 }, { 248, 624 }, { 1224, 608 }, { 1240, 824 }, { 480, 824 } } };
			break;
		case 5:
			D.Look = 2; D.Happens = 7; D.Shore = 1; D.Hills = 1;
			D.Roads = { { { 40, 680 }, { 280, 696 }, { 384, 496 }, { 360, 296 }, { 576, 224 }, { 712, 384 }, { 704, 608 }, { 816, 800 }, { 1016, 776 }, { 1064, 560 }, { 1040, 352 }, { 1232, 264 } } };
			for (int I = 0; I < 21; ++I) D.Water.push_back({ { 224 + 48 * float(I), 528 + std::round(std::sin(float(I) * .55f) * 5) * 8 }, 34 });
			break;
		case 6:
			D.Look = 11;
			D.Roads = { { { 40, 312 }, { 232, 256 }, { 424, 320 }, { 512, 504 }, { 704, 544 }, { 904, 480 }, { 1016, 304 }, { 1208, 288 }, { 1264, 488 }, { 1120, 632 } },
				{ { 40, 824 }, { 256, 816 }, { 376, 672 }, { 512, 504 }, { 704, 544 }, { 904, 480 }, { 1016, 304 }, { 1208, 288 }, { 1264, 488 }, { 1120, 632 } },
				{ { 704, 1056 }, { 712, 808 }, { 704, 544 }, { 904, 480 }, { 1016, 304 }, { 1208, 288 }, { 1264, 488 }, { 1120, 632 } } };
			break;
		case 7:
			D.Look = 9; D.Knob[int(Dial::Waves)] = 1;
			D.Roads = { { { 1440, 672 }, { 1176, 704 }, { 984, 560 }, { 768, 480 }, { 560, 600 }, { 400, 496 } } };
			break;
		}
		Mend(D);
		return D;
	}
	std::string RandomName(unsigned Seed)
	{
		static const char* const First[] = { "Soggy", "Sunny", "Lost", "Wobbly", "Salty", "Grumpy", "Sleepy", "Crooked", "Sticky", "Windy", "Secret", "Noisy", "Sandy", "Lazy", "Cheesy", "Slippery", "Itchy", "Royal", "Upside-down", "Very Small" };
		static const char* const Second[] = { "Sock", "Sandal", "Coconut", "Flamingo", "Pickle", "Crab", "Towel", "Melon", "Noodle", "Parrot", "Waffle", "Snorkel", "Seagull", "Bucket", "Donkey", "Pancake" };
		static const char* const Third[] = { "Bay", "Island", "Beach", "Reef", "Rock", "Cove", "Point", "Bank" };
		std::mt19937 Dice(Seed);
		for (;;)
		{
			const std::string N = std::string(First[Dice() % 20]) + " " + Second[Dice() % 16] + " " + Third[Dice() % 8];
			if (N.size() <= size_t(Draft::MostLetters)) return N;
		}
	}
	void Reshape(Draft& D, const Draft& Like)
	{
		D.Look = Like.Look; D.Shore = Like.Shore; D.Hills = Like.Hills; D.Happens = Like.Happens; D.Law = Like.Law;
		D.Roads = Like.Roads; D.bTide = Like.bTide; D.Water = Like.Water; D.bSquares = Like.bSquares; D.Squares = Like.Squares;
	}
	Draft Surprise(unsigned Seed)
	{
		std::mt19937 Dice(Seed * 2654435761u + 17);
		constexpr int Wide = 6, Deep = 4;
		const auto Spot = [&Dice](int C) { return Point{ 232.f + 204 * float(C % Wide) + float(int(Dice() % 57) - 28), 240.f + 200 * float(C / Wide) + float(int(Dice() % 57) - 28) }; };
		for (int Try = 0; Try < 400; ++Try)
		{
			Draft D;
			bool Used[Wide*Deep] = {};
			// A walk from field to field that never enters one twice
			const auto Walk = [&](int At, int Long, int Goal)
			{
				std::vector<int> Way{ At }; Used[At] = true;
				while (int(Way.size()) < Long)
				{
					const int X = At % Wide, Y = At / Wide; std::vector<int> Next;
					if (X > 0 && !Used[At-1]) Next.push_back(At-1);
					if (X < Wide-1 && !Used[At+1]) Next.push_back(At+1);
					if (Y > 0 && !Used[At-Wide]) Next.push_back(At-Wide);
					if (Y < Deep-1 && !Used[At+Wide]) Next.push_back(At+Wide);
					if (Goal >= 0) for (const int N : { At-1, At+1, At-Wide, At+Wide }) if (N == Goal && (N/Wide == Y || N%Wide == X)) return Way;
					if (Next.empty()) break;
					At = Next[Dice() % Next.size()]; Used[At] = true; Way.push_back(At);
				}
				return Goal >= 0 ? std::vector<int>() : Way;
			};
			const bool bEast = Dice() % 4 == 0;
			const auto Way = Walk(int(Dice() % Deep) * Wide + (bEast ? Wide-1 : 0), 9 + int(Dice() % 8), -1);
			if (Way.size() < 8) continue;
			std::vector<Point> Marks; for (const int C : Way) Marks.push_back(Spot(C));
			Marks.insert(Marks.begin(), { bEast ? EastSea : WestSea, Marks[0].Y });
			D.Roads.push_back(Marks);
			if (Dice() % 3 == 0) for (int K = 0; K < 6; ++K)
			{
				const int From = int(Dice() % Deep) * Wide + (bEast ? 0 : Wide-1); if (Used[From]) continue;
				bool Before[Wide*Deep]; std::copy(std::begin(Used), std::end(Used), std::begin(Before));
				const auto Other = Walk(From, 14, Way.back());
				if (Other.size() < 4) { std::copy(std::begin(Before), std::end(Before), std::begin(Used)); continue; }
				std::vector<Point> More; for (const int C : Other) More.push_back(Spot(C));
				More.insert(More.begin(), { bEast ? WestSea : EastSea, More[0].Y }); More.push_back(Marks.back());
				D.Roads.push_back(More); D.bTide = Dice() % 3 == 0;
				break;
			}
			for (int K = int(Dice() % 3); K > 0; --K)
			{
				const int C = int(Dice() % (Wide*Deep)); if (Used[C]) continue;
				const Point P = Spot(C); const int Size = int(Dice() % 3);
				D.Water.push_back({ P, WaterSizes[Size] }); if (Dice() % 2) D.Water.push_back({ P + Point{ 64, 24 }, WaterSizes[Size] });
			}
			D.Name = RandomName(unsigned(Dice())); D.Look = int(Dice() % unsigned(DressKinds)); D.Hills = 1 + int(Dice() % 3); D.Shore = Dice() % 3 ? 0 : 1;
			if (Dice() % 4 == 0) { D.Law = 1 + int(Dice() % unsigned(HabitKinds - 1)); if (!HabitFits(D, D.Law)) D.Law = 2; }
			D.Happens = int(Dice() % unsigned(HappeningKinds)); if (!HappeningFits(D, D.Happens)) D.Happens = int(Dice() % 7);
			if (Dice() % 3 == 0) D.Invited = Crowds[1 + Dice() % unsigned(CrowdKinds - 2)].Guests | 1;
			Mend(D);
			if (Worries(D).empty()) return D;
		}
		return Pattern(0);
	}
}
