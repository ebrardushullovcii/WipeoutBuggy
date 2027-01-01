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
		constexpr Look Farm{ 0x0E86A8, 0x7ED9C8, 0xF2D58E, 0xB9C94E, 0xC98646, Plant::Palm };
		constexpr Look Airfield{ 0x1380B8, 0x7FDBE6, 0xF7DCC0, 0x8FCB7A, 0x9B97A8, Plant::Palm };
		constexpr Look Harbour{ 0x12698E, 0x66C4CF, 0xEFD7A6, 0x93BF6B, 0xC58E5E, Plant::Palm };
		constexpr Look Shells{ 0x0FA3B8, 0x86E8E0, 0xFFE3C4, 0xF7CBA4, 0xE8A07C, Plant::Palm };
		constexpr Look Autumn{ 0x1E6C8C, 0x79B8C4, 0xDCC9A0, 0xD9953F, 0x9A6A48, Plant::Fir };
		constexpr Look Moonlight{ 0x141A4A, 0x4650A8, 0xF2D982, 0xEFC65A, 0xC9974A, Plant::Cactus };
		constexpr Look Royal{ 0x2C2A78, 0x8A6BD0, 0xF6C48C, 0x9A6AC0, 0xC8503C, Plant::Palm };
		constexpr Look Dusk{ 0x3B4C9B, 0x8E7CC9, 0xF3BFA0, 0xC48BB0, 0x7D5A8C, Plant::Palm };
	}

	// Corners in 1920 by 1080 design pixels. Between two roads there must be 152 for a tower to fit.
	const Island Islands[Maps] = {
		{ "Sunscreen Bay", "Wide bends and one very popular beach.", Tier::Easy, 0, Coast,
			{ { {42,340}, {284,340}, {284,210}, {881,210}, {881,511}, {401,511}, {401,829}, {1180,829}, {1180,356}, {1370,356} } },
			{}, Split::Turns, {}, .98f, 1, {},
			// The pair in the middle can merge and keeps both.
			{ { {500,360}, 0 }, { {200,440}, 2 }, { {1010,420}, 4 }, { {775,650}, 3 }, { {885,690}, 1 }, { {250,680}, 6 }, { {1290,490}, 0 } } },
		{ "Rubber Ring", "Round and round and up they go. The top sees everything.", Tier::Easy, 0, Lagoon,
			{ { {42,560}, {190,680}, {390,820}, {740,868}, {1070,825}, {1260,690}, {1290,520}, {1200,350}, {1010,245}, {740,208}, {480,245}, {330,350}, {300,500}, {390,640}, {560,704}, {760,710}, {950,655}, {1030,530}, {950,420}, {760,390}, {610,430}, {590,550} } },
			{}, Split::Turns, {}, 1.15f, 1,
			{ { {505,545}, {975,545}, 428 } },
			{ { { 836, 502 }, 0 }, { { 740, 542 }, 0 }, { { 1148, 574 }, 1 }, { { 188, 542 }, 6 }, { { 516, 430 }, 4 }, { { 356, 214 }, 2 }, { { 236, 358 }, 3 } } },
		{ "Lazy River", "A long, lazy walk over four bridges. Take your time.", Tier::Easy, 0, Farm,
			{ { {36,790}, {210,822}, {330,710}, {265,490}, {330,300}, {500,232}, {610,350}, {600,560}, {640,760}, {790,845}, {920,730}, {890,520}, {900,320}, {1000,220}, {1160,240}, {1215,400}, {1190,600}, {1240,770} } },
			{ { {1045,210}, 42 }, { {1050,262}, 42 }, { {1052,315}, 42 }, { {1055,365}, 42 }, { {1052,415}, 42 }, { {1040,462}, 42 }, { {1015,505}, 42 }, { {978,540}, 42 }, { {935,562}, 42 }, { {888,574}, 42 }, { {840,578}, 42 }, { {792,572}, 42 }, { {746,562}, 42 }, { {700,556}, 42 }, { {652,560}, 42 }, { {606,572}, 42 }, { {560,584}, 42 }, { {513,588}, 42 }, { {466,584}, 42 }, { {420,574}, 42 }, { {374,566}, 42 }, { {328,568}, 42 }, { {284,578}, 42 }, { {240,594}, 42 }, { {196,612}, 42 }, { {150,628}, 42 }, { {100,640}, 42 } }, Split::Turns, {}, .93f, 1,
			{ { {345,420}, {345,690}, 266 }, { {700,410}, {700,690}, 290 }, { {1090,420}, {1090,690}, 290 } },
			{ { { 468, 830 }, 5 }, { { 420, 742 }, 5 }, { { 740, 286 }, 2 }, { { 1300, 510 }, 1 }, { { 204, 286 }, 6 }, { { 812, 686 }, 0 }, { { 476, 358 }, 4 } } },
		{ "Cactus Crossing", "They sprint on hot sand. Watch the last stretch.", Tier::Medium, 0, Desert,
			{ { {42,770}, {220,745}, {330,600}, {300,400}, {400,255}, {590,235}, {690,370}, {680,560}, {760,760}, {940,845}, {1140,800}, {1270,650}, {1250,430}, {1130,290}, {960,300}, {920,430}, {980,545}, {1090,545} } },
			{}, Split::Turns, { .82f, 1.3f }, .88f, 1,
			{ { {330,400}, {320,710}, 250 }, { {620,430}, {900,650}, 318 }, { {1120,400}, {1110,690}, 278 } },
			{ { { 492, 350 }, 0 }, { { 476, 454 }, 0 }, { { 940, 614 }, 1 }, { { 1316, 734 }, 3 }, { { 1164, 198 }, 4 }, { { 284, 838 }, 6 }, { { 804, 254 }, 2 } } },
		{ "Flip-Flop", "The road crosses itself. Your water hits everybody twice.", Tier::Medium, 0, Airfield,
			{ { {42,760}, {250,825}, {450,745}, {600,635}, {740,520}, {880,405}, {1060,262}, {1230,300}, {1300,470}, {1240,690}, {1060,790}, {890,690}, {740,520}, {590,350}, {410,235}, {240,290}, {185,450}, {240,590}, {390,575} } },
			{}, Split::Turns, {}, 1.08f, 1,
			{ { {380,420}, {380,690}, 300 }, { {1100,410}, {1100,690}, 300 }, { {500,545}, {980,545}, 270 } },
			{ { { 388, 374 }, 0 }, { { 300, 422 }, 0 }, { { 980, 214 }, 6 }, { { 756, 742 }, 3 }, { { 1180, 430 }, 4 }, { { 172, 702 }, 1 }, { { 1028, 510 }, 5 } } },
		{ "Twin Piers", "Two piers, two roads, one tank. Hold the middle or split up.", Tier::Medium, 0, Harbour,
			{ { {42,250}, {300,240}, {430,320}, {570,370}, {720,275}, {880,232}, {1040,300}, {1190,400}, {1260,545} },
			  { {42,840}, {300,855}, {420,765}, {560,705}, {710,785}, {870,862}, {1040,805}, {1190,700}, {1260,545} } },
			{}, Split::Turns, {}, .56f, 1,
			{ { {470,290}, {1200,310}, 178 }, { {450,792}, {1190,780}, 178 }, { {1190,420}, {1190,690}, 205 }, { {690,545}, {960,545}, 120 } },
			{ { { 444, 206 }, 1 }, { { 556, 198 }, 1 }, { { 444, 870 }, 2 }, { { 1252, 222 }, 6 }, { { 1060, 614 }, 0 }, { { 860, 342 }, 4 }, { { 828, 590 }, 5 } } },
		{ "Low Tide", "Every wave the sea leaves a different road dry.", Tier::Medium, 0, Dusk,
			{ { {42,250}, {260,235}, {450,320}, {600,470}, {740,630}, {920,780}, {1120,795}, {1270,690}, {1230,535} },
			  { {42,840}, {260,860}, {450,770}, {600,620}, {740,460}, {920,300}, {1120,275}, {1270,380}, {1230,535} } },
			{ { {415,545}, 52 }, { {985,545}, 62 } }, Split::Tide, {}, .36f, 1,
			{ { {270,300}, {1180,310}, 190 }, { {270,785}, {1180,775}, 190 }, { {620,545}, {1180,545}, 222 } },
			{ { { 364, 678 }, 2 }, { { 268, 710 }, 2 }, { { 700, 870 }, 5 }, { { 692, 310 }, 0 }, { { 1284, 254 }, 6 }, { { 212, 342 }, 1 }, { { 924, 198 }, 4 } } },
		{ "Slippery Slope", "Once round the mountain. The last bend goes downhill fast.", Tier::Hard, 2, Snow,
			{ { {42,310}, {230,265}, {430,215}, {650,205}, {810,290}, {750,420}, {540,440}, {330,500}, {290,650}, {450,760}, {680,730}, {870,620}, {1030,450}, {1170,290}, {1310,370}, {1290,580}, {1180,760}, {980,845} } },
			{}, Split::Turns, { .73f, 1.3f }, .78f, 1,
			{ { {350,385}, {360,680}, 270 }, { {700,410}, {740,660}, 308 }, { {1110,410}, {1060,670}, 296 } },
			{ { { 436, 318 }, 0 }, { { 532, 350 }, 0 }, { { 1212, 206 }, 4 }, { { 860, 446 }, 2 }, { { 1148, 606 }, 1 }, { { 220, 686 }, 6 }, { { 620, 638 }, 3 } } },
		{ "Sandcastle", "The best spots are under water. Make do with the rest.", Tier::Hard, 2, Shells,
			{ { {42,330}, {220,255}, {450,215}, {740,205}, {1040,220}, {1250,320}, {1310,540}, {1240,750}, {1030,865}, {740,885}, {450,860}, {260,750}, {240,600}, {340,545}, {560,545}, {860,545} } },
			{ { {1080,545}, 42 }, { {1073,572}, 42 }, { {1053,597}, 42 }, { {1021,620}, 42 }, { {977,640}, 42 }, { {925,656}, 42 }, { {866,667}, 42 }, { {802,672}, 42 }, { {738,672}, 42 }, { {674,667}, 42 }, { {615,656}, 42 }, { {563,640}, 42 }, { {519,620}, 42 }, { {487,597}, 42 }, { {467,572}, 42 }, { {460,545}, 42 }, { {467,518}, 42 }, { {487,493}, 42 }, { {519,470}, 42 }, { {563,450}, 42 }, { {615,434}, 42 }, { {674,423}, 42 }, { {738,418}, 42 }, { {802,418}, 42 }, { {866,423}, 42 }, { {925,434}, 42 }, { {977,450}, 42 }, { {1021,470}, 42 }, { {1053,493}, 42 }, { {1073,518}, 42 } }, Split::Turns, {}, .6f, 1,
			{ { {490,545}, {1000,545}, 426 }, { {300,330}, {300,760}, 190 }, { {1200,350}, {1200,750}, 200 } },
			{ { { 700, 302 }, 6 }, { { 596, 310 }, 6 }, { { 596, 750 }, 0 }, { { 1300, 262 }, 4 }, { { 196, 454 }, 1 }, { { 388, 398 }, 5 }, { { 1132, 646 }, 2 } } },
		{ "Rush Hour", "They come from both ends and meet in the middle.", Tier::Hard, 2, Autumn,
			{ { {42,270}, {230,230}, {410,290}, {440,460}, {270,540}, {200,700}, {330,840}, {540,855}, {740,790} },
			  { {1440,260}, {1260,240}, {1080,310}, {880,245}, {700,290}, {630,440}, {740,560}, {940,565}, {1110,640}, {1110,800}, {950,860}, {740,790} } },
			{ { {900,420}, 50 }, { {560,640}, 46 } }, Split::Turns, {}, .59f, 1,
			{ { {330,370}, {330,720}, 250 }, { {620,400}, {900,690}, 285 }, { {1130,390}, {1110,690}, 275 } },
			{ { { 164, 390 }, 1 }, { { 284, 366 }, 1 }, { { 1148, 470 }, 3 }, { { 756, 646 }, 0 }, { { 1300, 550 }, 5 }, { { 604, 198 }, 6 }, { { 444, 638 }, 2 }, { { 812, 374 }, 4 } } },
		{ "Short Cut", "Somebody told them about the short cut.", Tier::Expert, 5, Moonlight,
			{ { {42,560}, {240,560}, {420,440}, {600,330}, {800,320}, {950,440}, {960,620}, {1120,745}, {1310,700} } },
			{ { {640,545}, 74 }, { {215,705}, 44 }, { {1120,560}, 46 } }, Split::Turns, {}, .83f, 1,
			{ { {300,540}, {480,420}, 222 }, { {480,420}, {700,330}, 222 }, { {700,330}, {930,400}, 225 }, { {930,400}, {970,620}, 222 }, { {970,650}, {1190,690}, 222 } },
			{ { { 812, 598 }, 5 }, { { 892, 662 }, 5 }, { { 604, 230 }, 1 }, { { 356, 654 }, 6 }, { { 220, 406 }, 0 }, { { 1092, 470 }, 3 }, { { 860, 214 }, 4 } } },
		{ "Four Winds", "Four roads. One tank. Good luck!", Tier::Expert, 5, Canyon,
			{ { {42,380}, {220,300}, {420,250}, {600,310}, {690,430}, {740,545} }, { {1440,250}, {1240,260}, {1130,400}, {1080,560}, {920,600}, {740,545} },
			  { {1440,770}, {1260,835}, {1060,850}, {880,780}, {800,670}, {740,545} }, { {42,840}, {240,835}, {350,690}, {390,530}, {550,490}, {740,545} } },
			{}, Split::Turns, {}, .6f, .75f,
			{ { {740,545}, {741,545}, 330 }, { {330,300}, {560,320}, 190 }, { {1200,330}, {1130,500}, 205 }, { {1170,790}, {900,740}, 190 }, { {320,790}, {420,560}, 205 } },
			{ { { 1124, 638 }, 3 }, { { 1188, 534 }, 3 }, { { 732, 326 }, 3 }, { { 316, 502 }, 6 }, { { 748, 758 }, 1 }, { { 548, 614 }, 0 }, { { 460, 766 }, 5 }, { { 940, 374 }, 4 } } },
		{ "The King's Stage", "His island, his stage, his rules. Three roads and one tank.", Tier::Expert, 12, Royal,
			{ { {42,620}, {200,680}, {370,775}, {560,825}, {740,755}, {745,650}, {880,575}, {1080,560}, {1195,430}, {1100,300}, {920,290}, {740,375}, {560,455}, {390,410}, {350,285}, {500,225} },
			  { {1440,620}, {1280,680}, {1110,775}, {920,825}, {740,755}, {745,650}, {880,575}, {1080,560}, {1195,430}, {1100,300}, {920,290}, {740,375}, {560,455}, {390,410}, {350,285}, {500,225} },
			  { {740,1060}, {740,900}, {740,755}, {745,650}, {880,575}, {1080,560}, {1195,430}, {1100,300}, {920,290}, {740,375}, {560,455}, {390,410}, {350,285}, {500,225} } },
			{}, Split::Turns, {}, 1.f, 1,
			{ { {500,545}, {980,545}, 428 } },
			{ { { 628, 574 }, 0 }, { { 700, 502 }, 0 }, { { 1100, 214 }, 1 }, { { 780, 198 }, 3 }, { { 308, 494 }, 5 }, { { 260, 326 }, 4 }, { { 1340, 510 }, 6 }, { { 1012, 702 }, 2 } } }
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
		{ Van, Captain, Baggage },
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
		return Gust(Along,Which) * I.Pace * (Along > Roads[Which].Length * I.Fast.From ? I.Fast.Pace : 1.f);
	}
}
