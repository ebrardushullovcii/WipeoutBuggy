// Islands: roads, water, looks and waves.
#include "TideDefense.h"
#include "TideFarIslands.h"
#include "TideMoreIslands.h"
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
	// The last one is only a stand-in for the island a player draws.
	static Island EveryIsland[Places] = {
		{ "Sunscreen Bay", "Wide bends and one very popular beach.", Tier::Easy, 0, Coast,
			{ { {42,340}, {284,340}, {284,210}, {881,210}, {881,511}, {401,511}, {401,829}, {1180,829}, {1180,356}, {1370,356} } },
			{}, Split::Turns, {}, 1.04f, 1, {},
			// The pair in the middle can merge and keeps both.
			{ { {500,360}, 0 }, { {200,440}, 2 }, { {1010,420}, 4 }, { {775,650}, 3 }, { {885,690}, 1 }, { {250,680}, 6 }, { {1290,490}, 0 } } },
		{ "Rubber Ring", "Round and round and up they go. The top sees everything.", Tier::Easy, 0, Lagoon,
			{ { {42,560}, {190,680}, {390,820}, {740,868}, {1070,825}, {1260,690}, {1290,520}, {1200,350}, {1010,245}, {740,208}, {480,245}, {330,350}, {300,500}, {390,640}, {560,704}, {760,710}, {950,655}, {1030,530}, {950,420}, {760,390}, {610,430}, {590,550} } },
			{}, Split::Turns, {}, 1.38f, 1,
			{ { {505,545}, {975,545}, 428 } },
			{ { { 836, 502 }, 0 }, { { 740, 542 }, 0 }, { { 1148, 574 }, 1 }, { { 188, 542 }, 6 }, { { 516, 430 }, 4 }, { { 356, 214 }, 2 }, { { 236, 358 }, 3 } },
			{ { {850,560}, 15 } } },
		{ "Lazy River", "A long, lazy walk over four bridges. Take your time.", Tier::Easy, 0, Farm,
			{ { {36,790}, {210,822}, {330,710}, {265,490}, {330,300}, {500,232}, {610,350}, {600,560}, {640,760}, {790,845}, {920,730}, {890,520}, {900,320}, {1000,220}, {1160,240}, {1215,400}, {1190,600}, {1240,770} } },
			{ { {1045,210}, 42 }, { {1050,262}, 42 }, { {1052,315}, 42 }, { {1055,365}, 42 }, { {1052,415}, 42 }, { {1040,462}, 42 }, { {1015,505}, 42 }, { {978,540}, 42 }, { {935,562}, 42 }, { {888,574}, 42 }, { {840,578}, 42 }, { {792,572}, 42 }, { {746,562}, 42 }, { {700,556}, 42 }, { {652,560}, 42 }, { {606,572}, 42 }, { {560,584}, 42 }, { {513,588}, 42 }, { {466,584}, 42 }, { {420,574}, 42 }, { {374,566}, 42 }, { {328,568}, 42 }, { {284,578}, 42 }, { {240,594}, 42 }, { {196,612}, 42 }, { {150,628}, 42 }, { {100,640}, 42 } }, Split::Turns, {}, .905f, 1,
			{ { {345,420}, {345,690}, 266 }, { {700,410}, {700,690}, 290 }, { {1090,420}, {1090,690}, 290 } },
			{ { { 468, 830 }, 5 }, { { 420, 742 }, 5 }, { { 740, 286 }, 2 }, { { 1300, 510 }, 1 }, { { 204, 286 }, 6 }, { { 812, 686 }, 0 }, { { 476, 358 }, 4 } },
			{ { {1246,567}, 8 }, { {1150,567}, 8 }, { {770,245}, 12 }, { {471,770}, 18 }, { {489,760}, 18 } } },
		{ "Cactus Crossing", "They sprint on hot sand. Watch the last stretch.", Tier::Medium, 0, Desert,
			{ { {42,770}, {220,745}, {330,600}, {300,400}, {400,255}, {590,235}, {690,370}, {680,560}, {760,760}, {940,845}, {1140,800}, {1270,650}, {1250,430}, {1130,290}, {960,300}, {920,430}, {980,545}, {1090,545} } },
			{}, Split::Turns, { .82f, 1.3f }, .98f, 1,
			{ { {330,400}, {320,710}, 250 }, { {620,430}, {900,650}, 318 }, { {1120,400}, {1110,690}, 278 } },
			{ { { 492, 350 }, 0 }, { { 476, 454 }, 0 }, { { 940, 614 }, 1 }, { { 1316, 734 }, 3 }, { { 1164, 198 }, 4 }, { { 284, 838 }, 6 }, { { 804, 254 }, 2 } },
			{ { {1004,701}, 16 }, { {1016,679}, 16 }, { {488,789}, 28 }, { {827,399}, 20 }, { {833,391}, 20 }, { {545,375}, 18 }, { {1371,340}, 16 }, { {1345,330}, 16 }, { {1319,320}, 16 }, { {348,231}, 12 }, { {432,337}, 12 } } },
		{ "Flip-Flop", "The road crosses itself. Your water hits everybody twice.", Tier::Medium, 0, Airfield,
			{ { {42,760}, {250,825}, {450,745}, {600,635}, {740,520}, {880,405}, {1060,262}, {1230,300}, {1300,470}, {1240,690}, {1060,790}, {890,690}, {740,520}, {590,350}, {410,235}, {240,290}, {185,450}, {240,590}, {390,575} } },
			{}, Split::Turns, {}, 1.05f, 1,
			{ { {380,420}, {380,690}, 300 }, { {1100,410}, {1100,690}, 300 }, { {500,545}, {980,545}, 270 } },
			{ { { 388, 374 }, 0 }, { { 300, 422 }, 0 }, { { 980, 214 }, 6 }, { { 756, 742 }, 3 }, { { 1180, 430 }, 4 }, { { 172, 702 }, 1 }, { { 1028, 510 }, 5 } },
			{ { {1362,253}, 9 }, { {1347,249}, 9 }, { {1332,244}, 9 }, { {1317,240}, 9 }, { {1302,236}, 9 }, { {1287,231}, 9 }, { {1272,227}, 9 }, { {356,415}, 11 }, { {374,422}, 11 }, { {392,428}, 11 }, { {410,435}, 11 }, { {428,442}, 11 }, { {446,448}, 11 }, { {464,455}, 11 }, { {613,856}, 9 }, { {599,850}, 9 }, { {584,844}, 9 }, { {570,838}, 9 }, { {556,832}, 9 }, { {541,826}, 9 }, { {527,820}, 9 }, { {1100,480}, 26 } } },
		{ "Twin Piers", "Two piers, two roads, one tank. Hold the middle or split up.", Tier::Medium, 0, Harbour,
			{ { {42,250}, {300,240}, {430,320}, {570,370}, {720,275}, {880,232}, {1040,300}, {1190,400}, {1260,545} },
			  { {42,840}, {300,855}, {420,765}, {560,705}, {710,785}, {870,862}, {1040,805}, {1190,700}, {1260,545} } },
			{}, Split::Turns, {}, .44f, 1,
			{ { {470,290}, {1200,310}, 178 }, { {450,792}, {1190,780}, 178 }, { {1190,420}, {1190,690}, 205 }, { {690,545}, {960,545}, 120 } },
			{ { { 444, 206 }, 1 }, { { 556, 198 }, 1 }, { { 444, 870 }, 2 }, { { 1252, 222 }, 6 }, { { 1060, 614 }, 0 }, { { 860, 342 }, 4 }, { { 828, 590 }, 5 } },
			{ { {1288,485}, 8 }, { {1196,529}, 8 }, { {720,508}, 24 }, { {720,533}, 24 }, { {720,557}, 24 }, { {720,582}, 24 }, { {1329,640}, 22 }, { {1345,640}, 22 }, { {1361,640}, 22 } } },
		{ "Low Tide", "Every wave the sea leaves a different road dry.", Tier::Medium, 0, Dusk,
			{ { {42,250}, {260,235}, {450,320}, {600,470}, {740,630}, {920,780}, {1120,795}, {1270,690}, {1230,535} },
			  { {42,840}, {260,860}, {450,770}, {600,620}, {740,460}, {920,300}, {1120,275}, {1270,380}, {1230,535} } },
			{ { {415,545}, 52 }, { {985,545}, 62 } }, Split::Tide, {}, .555f, 1,
			{ { {270,300}, {1180,310}, 190 }, { {270,785}, {1180,775}, 190 }, { {620,545}, {1180,545}, 222 } },
			{ { { 364, 678 }, 2 }, { { 268, 710 }, 2 }, { { 700, 870 }, 5 }, { { 692, 310 }, 0 }, { { 1284, 254 }, 6 }, { { 212, 342 }, 1 }, { { 924, 198 }, 4 } },
			{ { {900,545}, 20 } } },
		{ "Slippery Slope", "Once round the mountain. The last bend goes downhill fast.", Tier::Hard, 2, Snow,
			{ { {42,310}, {230,265}, {430,215}, {650,205}, {810,290}, {750,420}, {540,440}, {330,500}, {290,650}, {450,760}, {680,730}, {870,620}, {1030,450}, {1170,290}, {1310,370}, {1290,580}, {1180,760}, {980,845} } },
			{}, Split::Turns, { .73f, 1.3f }, 1.16f, 1,
			{ { {350,385}, {360,680}, 270 }, { {700,410}, {740,660}, 308 }, { {1110,410}, {1060,670}, 296 } },
			{ { { 436, 318 }, 0 }, { { 532, 350 }, 0 }, { { 1212, 206 }, 4 }, { { 860, 446 }, 2 }, { { 1148, 606 }, 1 }, { { 220, 686 }, 6 }, { { 620, 638 }, 3 } },
			{ { {180,480}, 20 }, { {1090,640}, 16 }, { {1160,470}, 16 }, { {1345,720}, 23 }, { {958,416}, 13 }, { {1070,516}, 13 }, { {440,615}, 26 }, { {595,315}, 34 } } },
		{ "Sandcastle", "The best spots are under water. Make do with the rest.", Tier::Hard, 2, Shells,
			{ { {42,330}, {220,255}, {450,215}, {740,205}, {1040,220}, {1250,320}, {1310,540}, {1240,750}, {1030,865}, {740,885}, {450,860}, {260,750}, {240,600}, {340,545}, {560,545}, {860,545} } },
			{ { {1080,545}, 42 }, { {1073,572}, 42 }, { {1053,597}, 42 }, { {1021,620}, 42 }, { {977,640}, 42 }, { {925,656}, 42 }, { {866,667}, 42 }, { {802,672}, 42 }, { {738,672}, 42 }, { {674,667}, 42 }, { {615,656}, 42 }, { {563,640}, 42 }, { {519,620}, 42 }, { {487,597}, 42 }, { {467,572}, 42 }, { {460,545}, 42 }, { {467,518}, 42 }, { {487,493}, 42 }, { {519,470}, 42 }, { {563,450}, 42 }, { {615,434}, 42 }, { {674,423}, 42 }, { {738,418}, 42 }, { {802,418}, 42 }, { {866,423}, 42 }, { {925,434}, 42 }, { {977,450}, 42 }, { {1021,470}, 42 }, { {1053,493}, 42 }, { {1073,518}, 42 } }, Split::Turns, {}, 1.04f, 1,
			{ { {490,545}, {1000,545}, 426 }, { {300,330}, {300,760}, 190 }, { {1200,350}, {1200,750}, 200 } },
			{ { { 700, 302 }, 6 }, { { 596, 310 }, 6 }, { { 596, 750 }, 0 }, { { 1300, 262 }, 4 }, { { 196, 454 }, 1 }, { { 388, 398 }, 5 }, { { 1132, 646 }, 2 } },
			{ { {1370,830}, 24 }, { {535,310}, 21 }, { {403,112}, 46 }, { {403,134}, 44 }, { {970,93}, 40 }, { {960,119}, 40 }, { {700,457}, 25 }, { {700,475}, 25 }, { {965,546}, 44 }, { {965,574}, 44 } } },
		{ "Rush Hour", "They come from both ends and meet in the middle.", Tier::Hard, 2, Autumn,
			{ { {42,270}, {230,230}, {410,290}, {440,460}, {270,540}, {200,700}, {330,840}, {540,855}, {740,790} },
			  { {1440,260}, {1260,240}, {1080,310}, {880,245}, {700,290}, {630,440}, {740,560}, {940,565}, {1110,640}, {1110,800}, {950,860}, {740,790} } },
			{ { {900,420}, 50 }, { {560,640}, 46 } }, Split::Turns, {}, .63f, 1,
			{ { {330,370}, {330,720}, 250 }, { {620,400}, {900,690}, 285 }, { {1130,390}, {1110,690}, 275 }, { {470,755}, {660,770}, 185 } },
			{ { { 164, 390 }, 1 }, { { 284, 366 }, 1 }, { { 1148, 470 }, 3 }, { { 756, 646 }, 0 }, { { 1300, 550 }, 5 }, { { 604, 198 }, 6 }, { { 444, 638 }, 2 }, { { 812, 374 }, 4 } },
			{ { {1256,304}, 9 }, { {1238,202}, 9 }, { {213,190}, 9 }, { {213,294}, 9 }, { {319,661}, 23 }, { {330,690}, 23 }, { {341,719}, 23 }, { {1015,410}, 23 }, { {1010,440}, 23 }, { {1005,470}, 23 }, { {710,705}, 36 }, { {1330,640}, 31 } } },
		{ "Short Cut", "Somebody told them about the short cut.", Tier::Expert, 5, Moonlight,
			{ { {42,560}, {240,560}, {420,440}, {600,330}, {800,320}, {950,440}, {960,620}, {1120,745}, {1310,700} } },
			{ { {640,545}, 74 }, { {215,705}, 44 }, { {1120,560}, 46 } }, Split::Turns, {}, .52f, 1,
			{ { {300,540}, {480,420}, 222 }, { {480,420}, {700,330}, 222 }, { {700,330}, {930,400}, 225 }, { {930,400}, {970,620}, 222 }, { {970,650}, {1190,690}, 222 } },
			{ { { 812, 598 }, 5 }, { { 892, 662 }, 5 }, { { 604, 230 }, 1 }, { { 356, 654 }, 6 }, { { 220, 406 }, 0 }, { { 1092, 470 }, 3 }, { { 860, 214 }, 4 } },
			{ { {830,128}, 29 }, { {830,152}, 29 }, { {995,263}, 49 }, { {1013,279}, 49 }, { {808,686}, 49 }, { {784,692}, 49 }, { {960,840}, 54 }, { {165,385}, 20 }, { {1190,560}, 21 }, { {1218,560}, 21 }, { {1246,560}, 21 }, { {1274,560}, 21 }, { {1302,560}, 21 }, { {1330,560}, 21 } } },
		{ "Four Winds", "Four roads. One tank. Good luck!", Tier::Expert, 5, Canyon,
			{ { {42,380}, {220,300}, {420,250}, {600,310}, {690,430}, {740,545} }, { {1440,250}, {1240,260}, {1130,400}, {1080,560}, {920,600}, {740,545} },
			  { {1440,770}, {1260,835}, {1060,850}, {880,780}, {800,670}, {740,545} }, { {42,840}, {240,835}, {350,690}, {390,530}, {550,490}, {740,545} } },
			{}, Split::Turns, {}, .437f, .75f,
			{ { {740,545}, {741,545}, 330 }, { {330,300}, {560,320}, 190 }, { {1200,330}, {1130,500}, 205 }, { {1170,790}, {900,740}, 190 }, { {320,790}, {420,560}, 205 } },
			{ { { 1124, 638 }, 3 }, { { 1188, 534 }, 3 }, { { 732, 326 }, 3 }, { { 316, 502 }, 6 }, { { 748, 758 }, 1 }, { { 548, 614 }, 0 }, { { 460, 766 }, 5 }, { { 940, 374 }, 4 } },
			{ { {1300,660}, 20 }, { {180,180}, 20 }, { {875,360}, 28 }, { {1203,420}, 12 }, { {1089,354}, 12 } } },
		ExtraIsland(0),
		ExtraIsland(1),
		ExtraIsland(2),
		FAR_ISLANDS(FarIsland)
		{ "The King's Stage", "His island, his stage, his rules. Three roads and one tank.", Tier::Expert, ThroneAfter, Royal,
			{ { {42,620}, {200,680}, {370,775}, {560,825}, {740,755}, {745,650}, {880,575}, {1080,560}, {1195,430}, {1100,300}, {920,290}, {740,375}, {560,455}, {390,410}, {350,285}, {500,225} },
			  { {1440,620}, {1280,680}, {1110,775}, {920,825}, {740,755}, {745,650}, {880,575}, {1080,560}, {1195,430}, {1100,300}, {920,290}, {740,375}, {560,455}, {390,410}, {350,285}, {500,225} },
			  { {740,1060}, {740,900}, {740,755}, {745,650}, {880,575}, {1080,560}, {1195,430}, {1100,300}, {920,290}, {740,375}, {560,455}, {390,410}, {350,285}, {500,225} } },
			{}, Split::Turns, {}, 1.01f, 1,
			{ { {500,545}, {980,545}, 428 } },
			{ { { 628, 574 }, 0 }, { { 700, 502 }, 0 }, { { 1100, 214 }, 1 }, { { 780, 198 }, 3 }, { { 308, 494 }, 5 }, { { 260, 326 }, 4 }, { { 1340, 510 }, 6 }, { { 1012, 702 }, 2 } },
			{ { {412,640}, 52 }, { {520,640}, 52 }, { {506,755}, 9 }, { {490,859}, 9 }, { {688,917}, 9 }, { {792,917}, 9 }, { {993,858}, 9 }, { {975,756}, 9 }, { {1330,344}, 27 }, { {1303,335}, 27 }, { {1277,325}, 27 }, { {1250,316}, 27 }, { {205,361}, 27 }, { {178,370}, 27 }, { {152,380}, 27 }, { {125,389}, 27 }, { {940,665}, 42 }, { {700,200}, 42 }, { {340,628}, 37 }, { {592,638}, 35 } } },
		{ "Your island", "Nobody has drawn it yet.", Tier::Easy, 0, Coast, { { {42,340}, {400,340}, {740,545} } } }
	};
	const Island (&Islands)[Places] = EveryIsland;
	Island& Drawn() { return EveryIsland[Homemade]; }

	static float Segment(Point P, Point A, Point B)
	{
		const Point D = B-A, E = P-A;
		return Distance(P, A + D * std::clamp((D.X*E.X + D.Y*E.Y) / std::max(.01f, D.X*D.X+D.Y*D.Y), 0.f, 1.f));
	}
	float Inland(int Map, Point P) { return InlandOf(Islands[Map].Land, P); }
	float InlandOf(const std::vector<Strip>& Land, Point P)
	{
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
	void Trail::Layout(int Map, int Road) { Lay(Islands[Map].Roads[size_t(Road)]); }
	void Trail::Lay(const std::vector<Point>& Turns)
	{
		Length = 0; Nodes.clear(); Lengths.clear(); SegDelta.clear(); SegLenSq.clear(); Spots.clear(); BucketStep = 0;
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
		SegDelta.resize(Nodes.size());
		SegLenSq.resize(Nodes.size(), .01f);
		for (size_t I = 1; I < Nodes.size(); ++I)
		{
			const Point D = Nodes[I] - Nodes[I-1];
			SegDelta[I] = D;
			SegLenSq[I] = std::max(.01f, D.X*D.X + D.Y*D.Y);
		}
		if (Length > 0.f && Nodes.size() >= 2)
		{
			BucketStep = Length / float(Buckets);
			size_t Pos = 0;
			for (int B = 0; B <= Buckets; ++B)
			{
				const float Target = float(B) * BucketStep;
				while (Pos + 1 < Lengths.size() && Lengths[Pos + 1] <= Target) ++Pos;
				Bucket[B] = uint16_t(Pos);
			}
			for (float S = 30; S < Length - 40; S += 27) Spots.push_back(At(S));
		}
	}
	Point Trail::At(float Along) const
	{
		if (Along <= 0) return Nodes.front();
		if (Along >= Length) return Nodes.back();
		int N = 1;
		if (BucketStep > 0.f)
		{
			int B = int(Along / BucketStep);
			if (B < 0) B = 0;
			else if (B >= Buckets) B = Buckets - 1;
			N = int(Bucket[B]) + 1;
			const int Count = int(Lengths.size());
			while (N > 1 && Lengths[size_t(N-1)] > Along) --N;
			while (N < Count && Lengths[size_t(N)] <= Along) ++N;
		}
		else N = int(std::upper_bound(Lengths.begin(), Lengths.end(), Along) - Lengths.begin());
		return Nodes[size_t(N-1)] + (Nodes[size_t(N)]-Nodes[size_t(N-1)]) * ((Along-Lengths[size_t(N-1)]) / (Lengths[size_t(N)]-Lengths[size_t(N-1)]));
	}
	Point Trail::Side(float Along) const
	{
		const Point D = At(std::min(Length, Along+9)) - At(std::max(0.f, Along-9));
		const float L = std::max(.01f, std::sqrt(D.X*D.X + D.Y*D.Y));
		return { -D.Y/L, D.X/L };
	}
	float Trail::From(Point Place) const
	{
		float D = 1.e6f, D2 = 1.e12f;
		const size_t Count = Nodes.size();
		const bool bCached = SegDelta.size() == Count && SegLenSq.size() == Count;
		for (size_t I = 1; I < Count; ++I)
		{
			const Point A = Nodes[I-1];
			const Point Delta = bCached ? SegDelta[I] : Nodes[I] - A;
			const float LenSq = bCached ? SegLenSq[I] : std::max(.01f, Delta.X*Delta.X + Delta.Y*Delta.Y);
			const Point E = Place - A;
			const float T = std::clamp((Delta.X*E.X + Delta.Y*E.Y) / LenSq, 0.f, 1.f);
			const Point C = A + Delta * T;
			const float S2 = DistSq(Place, C);
			if (S2 < D2) { D = std::sqrt(S2); D2 = S2; }
			// Whoever is far from here can't be near the next bit of road either.
			if (I + 1 < Count)
			{
				const float End2 = DistSq(Place, Nodes[I]);
				const float Need = D + .1f;
				if (End2 > Need * Need)
				{
					const float Free = Lengths[I] + std::sqrt(End2) - D - .1f;
					while (I + 1 < Count && Lengths[I+1] < Free) ++I;
				}
			}
		}
		return D;
	}

	float Match::PaceAt(float Along, int Which) const
	{
		const Island& I = Islands[Map];
		return Gust(Along,Which) * I.Pace * (Along > Roads[Which].Length * I.Fast.From ? I.Fast.Pace : 1.f) * (More.Rank(Curse::Downhill) && Along > Roads[Which].Length * .6f ? 1 + .5f*float(More.Rank(Curse::Downhill)) : 1.f);
	}
}
