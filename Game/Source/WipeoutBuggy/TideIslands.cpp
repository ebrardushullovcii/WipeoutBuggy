// Islands: roads, water, looks and waves.
#include "TideDefense.h"
#include <algorithm>
#include <cmath>
#include <map>

namespace Tide
{
	namespace
	{
		constexpr Look Coast{ 0x078FAE, 0x63DCD5, 0xF6D795, 0xA3CF60, 0xD9974D, Plant::Palm };
		constexpr Look Desert{ 0xDB6946, 0xEB9650, 0xF6C47E, 0xE29B55, 0xB66348, Plant::Cactus };
		constexpr Look Snow{ 0x338AC9, 0x82C7EB, 0xF1F8FA, 0xC3E3F0, 0x799EC4, Plant::Fir };
		constexpr Look Lagoon{ 0x0A6FA8, 0x4CC9E0, 0xFBE3A8, 0x7FC48A, 0xC98A55, Plant::Palm };
		constexpr Look Canyon{ 0x2E8C9A, 0x7FD0C4, 0xEFC08A, 0xD9835A, 0x9C4F3C, Plant::Cactus };
		constexpr Look Dusk{ 0x3B4C9B, 0x8E7CC9, 0xF3BFA0, 0xC48BB0, 0x7D5A8C, Plant::Palm };
	}

	// Corners in 1920 by 1080 design pixels. Between two roads there must be 152 for a tower to fit.
	const Island Islands[Maps] = {
		{ "Sunscreen Bay", "Wide bends and one very popular beach.", Tier::Easy, 0, Coast,
			{ { {42,340}, {284,340}, {284,210}, {881,210}, {881,511}, {401,511}, {401,829}, {1180,829}, {1180,356}, {1370,356} } },
			{}, Split::Turns, {}, .98f, 1, {},
			// The pair in the middle can merge and keeps both.
			{ { {500,360}, 0 }, { {200,440}, 2 }, { {1010,420}, 4 }, { {775,650}, 3 }, { {885,690}, 1 }, { {250,680}, 6 }, { {1290,490}, 0 } } },
		{ "Rubber Ring", "Round and round they go. The middle sees everything.", Tier::Easy, 0, Lagoon,
			{ { {42,215}, {1290,215}, {1290,860}, {200,860}, {200,420}, {1075,420}, {1075,645}, {520,645} } },
			{}, Split::Turns, {}, 1.15f, 1 },
		{ "Lazy River", "A long, lazy walk. Take your time.", Tier::Easy, 0, Coast,
			{ { {42,830}, {250,830}, {250,240}, {515,240}, {515,830}, {780,830}, {780,240}, {1045,240}, {1045,830}, {1300,830}, {1300,430} } },
			{ { {382,330}, 40 }, { {648,735}, 40 }, { {912,330}, 40 } }, Split::Turns, {}, .93f, 1 },
		{ "Cactus Crossing", "They sprint on hot sand. Watch the last stretch.", Tier::Medium, 0, Desert,
			{ { {42,734}, {300,734}, {300,235}, {631,235}, {631,829}, {1260,829}, {1260,238}, {926,238}, {926,545}, {1369,545} } },
			{}, Split::Turns, { .82f, 1.3f }, .88f, 1 },
		{ "Flip-Flop", "The road crosses itself twice. So can your water.", Tier::Medium, 0, Lagoon,
			{ { {42,545}, {1250,545}, {1250,240}, {730,240}, {730,860}, {330,860}, {330,320} } },
			{ { {1010,392}, 46 } }, Split::Turns, {}, 1.08f, 1,
			{ { {330,330}, {330,740}, 232 }, { {330,730}, {730,730}, 232 }, { {730,390}, {1200,390}, 236 }, { {330,545}, {1150,545}, 150 } } },
		{ "Twin Piers", "Two roads, one tank. Hold the middle or split up.", Tier::Medium, 0, Coast,
			{ { {42,235}, {330,235}, {330,430}, {600,430}, {600,235}, {870,235}, {870,430}, {1115,430}, {1115,235}, {1310,235}, {1310,545} },
			  { {42,855}, {330,855}, {330,660}, {600,660}, {600,855}, {870,855}, {870,660}, {1115,660}, {1115,855}, {1310,855}, {1310,545} } },
			{}, Split::Turns, {}, .56f, 1,
			{ { {190,335}, {1230,335}, 190 }, { {190,755}, {1230,755}, 190 }, { {1230,400}, {1230,690}, 190 }, { {735,545}, {1200,545}, 130 } } },
		{ "Low Tide", "Every wave the sea leaves a different road dry.", Tier::Medium, 0, Dusk,
			{ { {42,235}, {640,235}, {640,425}, {920,425}, {920,235}, {1220,235}, {1220,545}, {1370,545} },
			  { {42,860}, {520,860}, {520,665}, {790,665}, {790,860}, {1220,860}, {1220,545}, {1370,545} } },
			{ { {430,548}, 60 }, { {1040,548}, 70 } }, Split::Tide, {}, .36f, 1,
			{ { {240,400}, {240,690}, 190 }, { {260,345}, {1210,345}, 200 }, { {260,750}, {1210,750}, 205 }, { {1210,400}, {1210,690}, 200 }, { {300,545}, {1200,545}, 120 } } },
		{ "Slippery Slope", "Short turns. The last bend goes downhill fast.", Tier::Hard, 2, Snow,
			{ { {42,252}, {523,252}, {523,557}, {242,557}, {242,839}, {826,839}, {826,215}, {1258,215}, {1258,560}, {1054,560}, {1054,853}, {1370,853} } },
			{}, Split::Turns, { .73f, 1.3f }, .78f, 1 },
		{ "Sandcastle", "The best spots are under water. Make do with the rest.", Tier::Hard, 2, Lagoon,
			{ { {42,300}, {1230,300}, {1230,800}, {230,800}, {230,540}, {560,540} } },
			{ { {900,545}, 125 }, { {745,430}, 62 }, { {1060,430}, 62 }, { {400,420}, 58 }, { {760,665}, 62 }, { {1060,665}, 62 }, { {420,672}, 52 } }, Split::Turns, {}, .6f, 1 },
		{ "Rush Hour", "They come from both ends and meet in the middle.", Tier::Hard, 2, Canyon,
			{ { {42,245}, {420,245}, {420,430}, {960,430}, {960,700}, {700,700}, {700,880} },
			  { {1430,240}, {1180,240}, {1180,565}, {330,565}, {330,880}, {700,880} } },
			{ { {1190,770}, 105 }, { {700,270}, 80 } }, Split::Turns, {}, .59f, 1 },
		{ "Short Cut", "Somebody told them about the short cut.", Tier::Expert, 5, Snow,
			{ { {42,545}, {480,545}, {480,320}, {900,320}, {900,700}, {1330,700} } },
			{}, Split::Turns, {}, .83f, 1,
			{ { {260,520}, {520,420}, 215 }, { {520,390}, {860,390}, 235 }, { {860,430}, {930,650}, 235 }, { {930,690}, {1190,690}, 215 } } },
		{ "Four Winds", "Four roads. One tank. Good luck!", Tier::Expert, 5, Dusk,
			{ { {42,235}, {330,235}, {330,545}, {700,545} }, { {1230,60}, {1230,250}, {700,250}, {700,545} },
			  { {1430,855}, {1050,855}, {1050,545}, {700,545} }, { {200,1040}, {200,810}, {700,810}, {700,545} } },
			{}, Split::Turns, {}, .6f, .75f,
			{ { {470,545}, {930,545}, 395 } } }
	};

	float Distance(Point A, Point B) { const Point D = A-B; return std::sqrt(D.X*D.X + D.Y*D.Y); }
	static float Segment(Point P, Point A, Point B)
	{
		const Point D = B-A, E = P-A;
		return Distance(P, A + D * std::clamp((D.X*E.X + D.Y*E.Y) / std::max(.01f, D.X*D.X+D.Y*D.Y), 0.f, 1.f));
	}
	float Inland(int Map, Point P)
	{
		const auto& Land = Islands[Map].Land;
		if (Land.empty())
		{
			// The rounded rectangle, as the board draws it.
			constexpr float Round = 132;
			const float X = std::max(std::abs(P.X-740.5f) - (661.5f-Round), 0.f), Y = std::max(std::abs(P.Y-544) - (426-Round), 0.f);
			return X > 0 && Y > 0 ? Round - std::sqrt(X*X + Y*Y) : std::min(661.5f - std::abs(P.X-740.5f), 426 - std::abs(P.Y-544));
		}
		float In = -1.e6f;
		for (const Strip& S : Land) In = std::max(In, S.Radius - Segment(P, S.A, S.B));
		return In;
	}
	void Trail::Layout(int Map, int Road)
	{
		const auto& Turns = Islands[Map].Roads[Road];
		Length = 0; Nodes.clear(); Lengths.clear();
		const auto Add = [this](Point P)
		{
			if (!Nodes.empty()) Length += Distance(P, Nodes.back());
			Nodes.push_back(P); Lengths.push_back(Length);
		};
		Add(Turns.front());
		for (int I = 1; I+1 < int(Turns.size()); ++I)
		{
			const Point Bend = Turns[I];
			const auto Near = [Bend](Point P) { return Bend + (P-Bend) * std::min(.48f, 112.f / Distance(P,Bend)); };
			const Point A = Near(Turns[I-1]), B = Near(Turns[I+1]);
			for (int K = 0; K <= 10; ++K)
			{
				const float T = K * .1f;
				Add(A * ((1-T)*(1-T)) + Bend * (2*T*(1-T)) + B * (T*T));
			}
		}
		Add(Turns.back());
	}
	Point Trail::At(float Along) const
	{
		if (Along <= 0) return Nodes.front();
		if (Along >= Length) return Nodes.back();
		const int N = int(std::upper_bound(Lengths.begin(), Lengths.end(), Along) - Lengths.begin());
		return Nodes[N-1] + (Nodes[N]-Nodes[N-1]) * ((Along-Lengths[N-1]) / (Lengths[N]-Lengths[N-1]));
	}
	Point Trail::Side(float Along) const
	{
		const Point D = At(std::min(Length, Along+9)) - At(std::max(0.f, Along-9));
		const float L = std::max(.01f, std::sqrt(D.X*D.X + D.Y*D.Y));
		return { -D.Y/L, D.X/L };
	}
	float Trail::From(Point Place) const
	{
		float D = 1.e6f;
		for (int I = 1; I < int(Nodes.size()); ++I) D = std::min(D, Segment(Place, Nodes[I-1], Nodes[I]));
		return D;
	}

	namespace
	{
		// Every new rider first comes alone. After a hard wave comes an easy one, and every tenth brings a boss.
		std::vector<Set> Tables()
		{
			std::vector<Set> W = {
				{ "First splash", { { Surfer, 10, 1.2f } } },
				{ "More of them", { { Surfer, 16, .95f } } },
				{ "Lost the parents", { { Kid, 12, .8f }, { Surfer, 6, 1.1f, 6 } } },
				{ "Hard hats", { { Heavy, 5, 1.9f }, { Surfer, 10, .9f, 5 } } },
				{ "Kite weather", { { Kite, 8, 1.3f }, { Kid, 10, .6f, 7 } } },
				{ "Pool noodles", { { Noodles, 8, 1.3f }, { Surfer, 14, .7f, 5 } } },
				{ "Rubber ducks", { { Rubber, 12, .9f }, { Heavy, 5, 1.7f, 5 } } },
				{ "School trip", { { Kid, 34, .4f } } },
				{ "Mum brought snacks", { { Mum, 2, 5.f, 1 }, { Heavy, 7, 1.5f }, { Surfer, 8, .8f, 6 } } },
				{ "First boss", { { Surfer, 10, .9f }, { Local, 1, 1, 5 }, { Kid, 10, .6f, 12 } } },
				{ "Nobody in this box", { { Sneak, 5, 2.f, 1 }, { Surfer, 10, .9f } } },
				{ "No running!", { { Leader, 3, 5.f }, { Kid, 28, .5f, .4f } } },
				{ "Seeing double", { { Twins, 12, 1.f }, { Kite, 10, .9f, 5 } } },
				{ "Extra baggage", { { Carrier, 8, 1.7f }, { Surfer, 14, .7f, 4 } } },
				{ "Ninety-nine balloons", { { Balloon, 4, 3.f, 1 }, { Surfer, 24, .5f } } },
				{ "Built like a pier", { { Heavy, 16, .95f }, { Mum, 3, 4.f, 3 } } },
				{ "Finders keepers", { { Comber, 4, 3.f, 1 }, { Rubber, 18, .7f } } },
				{ "Pots and pans", { { Pans, 7, 1.8f }, { Kite, 14, .8f, 5 } } },
				{ "Family outing", { { Mum, 4, 3.f }, { Kid, 26, .5f, 1 }, { Carrier, 5, 2.f, 6 } } },
				{ "Second boss", { { Kite, 12, .8f }, { Local, 1, 1, 6 }, { Twins, 10, .9f, 13 } } },
				{ "Out of control", { { Roller, 5, 2.4f }, { Surfer, 12, .8f, 3 } } },
				{ "Boarding school", { { Leader, 5, 3.f }, { Noodles, 24, .6f, .5f } } },
				{ "Building site", { { Builder, 4, 3.f }, { Heavy, 12, 1.1f, 3 } } },
				{ "Bedtime", { { Lullaby, 4, 3.f, 1 }, { Rubber, 22, .6f } } },
				{ "Two buses", { { Van, 2, 7.f, 2 }, { Sneak, 12, 1.1f } } },
				{ "Hand in hand", { { Chain, 14, .8f }, { Kid, 24, .4f, 4 } } },
				{ "Slow but sure", { { Heavy, 20, .8f }, { Pans, 6, 2.2f, 3 }, { Mum, 4, 4.f, 2 } } },
				{ "Dad's got a melon", { { Melon, 4, 3.4f, 2 }, { Noodles, 20, .7f } } },
				{ "Wind force nine", { { Kite, 30, .5f }, { Balloon, 6, 2.f, 3 } } },
				{ "Third boss", { { Heavy, 12, 1.f }, { Local, 1, 1, 5 }, { Mum, 3, 4.f, 9 } } },
				{ "Beach party", { { Surfer, 40, .4f } } },
				{ "Lost luggage", { { Carrier, 20, .8f }, { Comber, 5, 2.4f, 2 } } },
				{ "Bus lane", { { Van, 4, 4.5f, 1 }, { Twins, 24, .6f, 3 } } },
				{ "Pushy parents", { { Mum, 8, 2.f }, { Leader, 6, 2.4f, 1 }, { Chain, 20, .7f, 2 } } },
				{ "Sky full of kites", { { Kite, 44, .4f }, { Balloon, 8, 1.8f, 2 } } },
				{ "Demolition derby", { { Roller, 14, 1.1f }, { Builder, 5, 2.6f, 2 }, { Sneak, 12, 1.f, 5 } } },
				{ "The whole kitchen", { { Pans, 20, .95f }, { Lullaby, 5, 3.f, 2 } } },
				{ "Rush at sunset", { { Leader, 8, 2.f }, { Kid, 50, .3f, .5f }, { Rubber, 24, .55f, 6 } } },
				{ "Last bus home", { { Van, 5, 3.4f, 1 }, { Melon, 6, 2.4f, 2 }, { Carrier, 14, 1.f, 3 } } },
				{ "Everyone's favourite boss", { { Local, 1, 1, 6 }, { Pans, 10, 1.4f }, { Noodles, 24, .7f, 3 }, { Mum, 5, 3.f, 8 } } }
			};
			return W;
		}
		void Close(Set& S)
		{
			S.Lead = S.Groups.front().Type;
			S.Count = 0; S.Coming.clear();
			for (const Group& G : S.Groups)
			{
				S.Count += G.Count;
				auto Known = std::find_if(S.Coming.begin(), S.Coming.end(), [&G](const Set::Some& K) { return K.Type == G.Type; });
				if (Known == S.Coming.end()) S.Coming.push_back({ G.Type, G.Count }); else Known->Count += G.Count;
				if (G.Type >= Van) S.Boss = std::max(S.Boss, G.Type);
			}
		}
	}
	// Who comes in wave 10, 20 and 30, island by island. The king always comes last.
	static const int Bosses[Maps][3] = {
		{ Van, Captain, Thermidor },
		{ Van, Shark, Klaus },
		{ Van, Brenda, Baggage },
		{ Van, Giant, Thermidor },
		{ Captain, Shark, Klaus },
		{ Van, Captain, Baggage },
		{ Van, Brenda, Gouda },
		{ Van, Giant, Thermidor },
		{ Van, Brenda, Gouda },
		{ Captain, Shark, Klaus },
		{ Captain, Giant, Gouda },
		{ Van, Captain, Baggage }
	};
	const Set& WaveAt(int Number, int Map)
	{
		static const std::vector<std::vector<Set>> All = []
		{
			std::vector<std::vector<Set>> Every;
			for (const auto& Own : Bosses)
			{
				auto T = Tables();
				for (int W = 0; W < int(T.size()); ++W)
				{
					for (Group& G : T[W].Groups) if (G.Type == Local) G.Type = W/10 < 3 ? Own[W/10] : King;
					Close(T[W]);
				}
				Every.push_back(std::move(T));
			}
			return Every;
		}();
		const std::vector<Set>& Table = All[std::clamp(Map, 0, Maps-1)];
		Number = std::max(1, Number);
		if (Number <= int(Table.size())) return Table[Number-1];
		// Endless: the last twenty waves again, each round with more riders, closer together.
		static std::map<int, Set> Made;
		const int Key = Number*Maps + std::clamp(Map, 0, Maps-1);
		auto Found = Made.find(Key);
		if (Found == Made.end())
		{
			const int Past = Number - Written - 1, Lap = Past / 20 + 1;
			Set S = Table[Written - 20 + Past % 20];
			for (Group& G : S.Groups)
			{
				const bool bBoss = G.Type >= Van;
				G.Count = bBoss ? G.Count + Lap : std::min(80, int(G.Count * (1 + .25f * Lap)));
				G.Gap = bBoss ? G.Gap : std::max(.28f, G.Gap / (1 + .25f * Lap));
			}
			Close(S);
			Found = Made.emplace(Key, std::move(S)).first;
		}
		return Found->second;
	}
	float Growth(int Number, bool bBoss)
	{
		const float W = float(Number-1);
		return bBoss ? 1 + W*.2f + W*W*.012f : 1 + W*.16f + W*W*.028f;
	}
	float Match::PaceAt(float Along, int Which) const
	{
		const Island& I = Islands[Map];
		return I.Pace * (Along > Roads[Which].Length * I.Fast.From ? I.Fast.Pace : 1.f);
	}
}
