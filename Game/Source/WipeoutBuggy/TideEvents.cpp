// Each island's own event: when it comes, whom it hits, what it changes.
#include "TideDefense.h"
#include "TideFarIslands.h"
#include "TideMoreIslands.h"
#include "TideShape.h"
#include <algorithm>
#include <cmath>

namespace Tide
{
	static Event EveryEvent[Places] = {
		{ Happens::BigWave, "The big one", "A big wave is on its way. It washes over the whole lower road!", "Hold them on the lower road until it comes.", 3, 4, 20, 9,
			{ {740,1060}, {740,765} }, 90, 0, 0, true, .35f, 260, 4 },
		{ Happens::Ring, "The rubber ring", "Somebody has let go of the big rubber ring. It rolls all the way down!", "The closer together they are, the more it knocks over.", 3, 4, 16, 14,
			{}, 430, 52, 0, false, .3f, 170, 0 },
		{ Happens::Flood, "High water", "The river is rising. All four bridges will be under water!", "Nobody is fast on a wet bridge. Aim there.", 3, 4, 10, 18,
			{}, 0, 0, 0, false, 0, 0, 0, .42f, 1 },
		{ Happens::Sandstorm, "Sandstorm", "A sandstorm is coming. Nobody will see far and nobody will run!", "Towers right beside the road don't mind.", 3, 4, 9, 18,
			{}, 0, 0, 0, false, 0, 0, 0, .72f, .8f },
		{ Happens::Plane, "Flight 9", "Flight 9 has nowhere to land. It will take the road!", "It comes in from the lower right, straight over the crossing.", 3, 4, 20, 6,
			{ {1640,1560}, {890,690}, {740,520}, {590,350}, {-60,-390} }, 560, 74, 60, false, .5f, 200, 3 },
		{ Happens::Ferry, "The ferry", "The ferry is coming. Everybody gets off at the same pier!", "The sign says which pier. Get that side ready.", 3, 3, 0, 1.e6f },
		{ Happens::KingTide, "King tide", "King tide! Both roads go under, and surfers are fast on water.", "Wet surfers take twice as much from Lightning.", 4, 4, 9, 13,
			{}, 0, 0, 0, false, 0, 0, 0, 1.3f, 1 },
		{ Happens::Avalanche, "Avalanche", "The snow on the summit is loose. It will come down the front!", "It sweeps three parts of the road, and puts towers in its way to sleep.", 3, 4, 20, 9,
			{ {1235,120}, {1160,290}, {1090,430}, {1030,570}, {1000,700}, {985,840}, {975,1000} }, 190, 78, 320, false, .4f, 240, 5 },
		{ Happens::Castle, "The castle contest", "Today is the castle contest. Everybody will stop and look!", "They crowd around it. Cover that place.", 3, 4, 4, 40,
			{}, 0, 75, 0, false, 0, 0, 0 },
		{ Happens::DamOpens, "The dam opens", "They are letting water out of the dam. The middle floods!", "It washes everybody it meets far back. Keep them in the middle.", 3, 4, 18, 10,
			{ {700,90}, {700,200}, {690,300}, {640,420}, {560,560}, {520,700}, {540,855}, {560,1000} }, 330, 62, 900, false, .25f, 420, 0 },
		{ Happens::Shortcut, "The short cut", "Word gets around: you can jump right over the big hole!", "They all land at the same place.", 2, 3, 6, 16 },
		{ Happens::Winds, "The wind turns", "The wind turns with every wave. Whoever has it behind them runs!", "Surfers into the wind crawl, so that road can wait.", 2, 1, 0, 1.e6f },
		ExtraEvent(0),
		ExtraEvent(1),
		ExtraEvent(2),
		FAR_ISLANDS(FarEvent)
		{ Happens::Encore, "Encore", "The king wants an encore. Everybody sings along!", "They walk in time with the music: fast, then not at all.", 4, 4, 10, 20,
			{}, 0, 0, 0, false, 0, 0, 0 },
		{} // the island a player draws
	};
	const Event (&Events)[Places] = EveryEvent;
	Event& DrawnEvent() { return EveryEvent[Homemade]; }

	Gap ShortCut(const Trail& Road)
	{
		// The two places on either side of the biggest hole, where the road comes close to it and where it leaves it.
		thread_local float LastLen = -1.f;
		thread_local Point LastFirst{}, LastBack{};
		thread_local Gap Cached{};
		if (!Road.Nodes.empty() && Road.Length == LastLen && Road.Nodes.front().X == LastFirst.X && Road.Nodes.front().Y == LastFirst.Y && Road.Nodes.back().X == LastBack.X && Road.Nodes.back().Y == LastBack.Y)
			return Cached;
		float A = 0, B = 0, Near = 1e9f, Far = 1e9f;
		for (float X = 0; X < Road.Length; X += 8)
		{
			const Point P = Road.At(X);
			if (const float D = Distance(P, { 430, 435 }); D < Near) { Near = D; A = X; }
			if (const float D = Distance(P, { 958, 600 }); D < Far) { Far = D; B = X; }
		}
		Cached = { A, B };
		if (!Road.Nodes.empty()) { LastLen = Road.Length; LastFirst = Road.Nodes.front(); LastBack = Road.Nodes.back(); }
		return Cached;
	}
	bool Match::Stirs(int Number) const
	{
		const Event& E = Events[Map];
		if (E.What == Happens::Nothing || Tune.Events <= 0 || More.bNoEvents || Special.Count) return false;
		return Tune.Events >= 2 || (Number >= E.First && (Number - E.First) % E.Every == 0);
	}
	float Match::Until() const { return State == Phase::Running && !bActed && Stirs(Wave) ? std::max(0.f, Events[Map].At - WaveAge) : -1; }
	int Match::Chosen(int Number) const
	{
		const Happens W = Events[Map].What;
		if (W == Happens::Ferry || W == Happens::Winds) return Stirs(Number) ? (Number*5/3) % int(Roads.size()) : -1;
		return ExtraChosen(*this, Number);
	}
	void Match::Stir()
	{
		const int Before = Act.Number;
		Act = Happening();
		Act.Number = Before + 1; Act.Age = 0; bActed = true;
		const Happens W = Events[Map].What;
		if (W == Happens::Ferry || W == Happens::Winds) Act.Road = std::max(0, Chosen(Wave));
		if (W == Happens::Castle) Act.Pos = Road.At(Road.Length * .42f);
		ExtraStir(*this);
	}
	float Match::Gust(float Along, int Which) const
	{
		if (!Act.On()) return 1;
		const Event& E = Events[Map];
		switch (E.What)
		{
		case Happens::Flood: return ToPool(Map, Roads[size_t(Which)].At(Along)) < 1.2f ? E.Pace : 1;
		case Happens::Winds: return Which == Act.Road ? 1.35f : (Which + 2) % int(Roads.size()) == Act.Road ? .72f : 1;
		case Happens::Encore: return std::fmod(Act.Age, 4.f) < 2.6f ? 1.25f : .1f;
		default: return E.Pace;
		}
	}
	/** One step of it. Called after everybody has walked and before the towers work. */
	void Match::Happen(float Dt)
	{
		const Event& E = Events[Map];
		if (!Act.On()) { if (!bActed && Stirs(Wave) && WaveAge >= E.At) Stir(); else return; }
		Act.Age += Dt;
		if (Act.Age > E.Lasts) { Act.Age = -1; Act.Leaps.clear(); Support(); return; }
		if (E.Reach != 1 && Regroup == .2f) for (auto& T : Towers) T.Far *= E.Reach; // Support has just worked them out
		if (E.What == Happens::KingTide) for (Unit& U : Pack) if (U.Ashore) U.Wet = std::max(U.Wet, 1.f);
		const auto New = [this](unsigned Id) { if (std::find(Act.Done.begin(), Act.Done.end(), Id) != Act.Done.end()) return false; Act.Done.push_back(Id); return true; };
		if (E.What == Happens::Castle)
			for (Unit& U : Pack) if (!U.Boss() && !U.Away() && !U.Is(Flies) && Distance(U.Pos, Act.Pos) < E.Wide && New(U.Id)) Hold(U, 2.2f);
		if (E.What == Happens::Shortcut)
		{
			const Gap G = ShortCut(Road);
			for (Unit& U : Pack) if (!U.Boss() && !U.Away() && U.Held <= 0 && U.Along >= G.From && U.Along < G.From + 40 && Act.Age < E.Lasts - 1.5f && New(U.Id)) Act.Leaps.push_back({ U.Id, 0 });
			const Point A = Road.At(G.From), B = Road.At(G.To);
			for (auto& L : Act.Leaps)
			{
				L.Share += Dt / 1.4f;
				for (Unit& U : Pack) if (U.Id == L.Id)
				{
					const float T = std::min(L.Share, 1.f);
					U.Along = G.From + (G.To - G.From) * T; U.Pos = A + (B - A) * T;
				}
			}
			Act.Leaps.erase(std::remove_if(Act.Leaps.begin(), Act.Leaps.end(), [](const Happening::Leap& L) { return L.Share >= 1; }), Act.Leaps.end());
		}
		if (HandleExtraEvent(*this, E, Dt, Start) || OddEvent(E)) return;
		if (E.Fast <= 0 || (E.Harm <= 0 && E.Back <= 0)) return;
		// Something comes along.
		Act.Gone = Act.Age * E.Fast;
		thread_local float RingLen = -1.f;
		thread_local Point RingFirst{}, RingBack{};
		thread_local std::vector<Point> RingWay;
		const std::vector<Point>* WayPtr = &E.Path;
		if (E.Path.empty())
		{
			if (Road.Nodes.empty() || Road.Length != RingLen || Road.Nodes.front().X != RingFirst.X || Road.Nodes.front().Y != RingFirst.Y || Road.Nodes.back().X != RingBack.X || Road.Nodes.back().Y != RingBack.Y)
			{
				RingWay.clear();
				for (float A = Road.Length - 130; A > 0; A -= 24) RingWay.push_back(Road.At(A));
				if (!Road.Nodes.empty()) { RingLen = Road.Length; RingFirst = Road.Nodes.front(); RingBack = Road.Nodes.back(); }
			}
			WayPtr = &RingWay;
		}
		const std::vector<Point>& Way = *WayPtr;
		float Left = Act.Gone;
		size_t I = 1;
		for (; I < Way.size() && Left > Distance(Way[I-1], Way[I]); ++I) Left -= Distance(Way[I-1], Way[I]);
		const bool bEnd = I >= Way.size();
		Act.Pos = bEnd ? Way.back() : Way[I-1] + (Way[I]-Way[I-1]) * (Left / std::max(1.f, Distance(Way[I-1], Way[I])));
		if (bEnd && E.Tail <= 0 && !E.bFront) { Act.Age = E.Lasts; return; }
		const auto Hit = [&](Point P, float Wide)
		{
			if (E.bFront) return P.Y > Act.Pos.Y;
			if (Distance(P, Act.Pos) < Wide && !bEnd) return true;
			// Its tail, back along the path
			float Back = E.Tail; Point From = Act.Pos;
			for (size_t K = std::min(I, Way.size()-1); K-- > 0 && Back > 0;)
			{
				const Point To = Way[K]; const float L = std::max(1.f, Distance(From, To)), S = std::min(1.f, Back / L);
				const Point D = (To - From) * S, V = P - From;
				const float T = std::clamp((D.X*V.X + D.Y*V.Y) / std::max(1.f, D.X*D.X + D.Y*D.Y), 0.f, 1.f);
				if (Distance(P, From + D * T) < Wide) return true;
				Back -= L; From = To;
			}
			return false;
		};
		for (Unit& U : Pack)
		{
			if (U.Away() || U.Aloft() || !Hit(U.Pos, E.Wide) || !New(U.Id)) continue;
			const bool bBig = U.Boss();
			Hurt(nullptr, U, 0, U.Max * E.Harm * (bBig ? .2f : U.Is(Large) ? .6f : 1.f));
			U.Along = std::max(0.f, U.Along - E.Back * (bBig ? .15f : U.Is(Large) ? .5f : 1.f) * U.Mood());
			if (E.What != Happens::Ring && E.What != Happens::Plane) U.Wet = 5;
			U.Shown = std::max(U.Shown, 3.f);
			EffectAt(Cue::Ram, U.Pos, U.Pos, U.Type, .4f);
		}
		if (E.Doze > 0) for (auto& T : Towers) if (T.Star < 0 && T.Asleep <= 0 && !T.Steady && Hit(T.Pos, E.Wide + 20) && New(1u << 31 | T.Id)) T.Asleep = E.Doze;
	}
}
