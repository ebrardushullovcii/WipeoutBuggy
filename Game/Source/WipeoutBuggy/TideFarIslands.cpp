// The islands with a rule of their own: where the road goes, who comes and what happens. See TideFarIslands.h.
#include "TideFarIslands.h"
#include "TideDefense.h"
#include <algorithm>

namespace Tide
{
	namespace TideFarIslandsLocal
	{
		constexpr Look Fair{ 0x1287B5, 0x74DCE0, 0xFBE0B4, 0x93CF6E, 0xC9A07C, Plant::Palm };
		constexpr Look OpenSea{ 0x0B5F94, 0x4FB7CF, 0xE9DDBE, 0x9DB59A, 0xB99C78, Plant::Palm };
		constexpr Look Boulevard{ 0x0C7FA6, 0x69D6D8, 0xFCE6B8, 0x86C98C, 0xE2B84C, Plant::Palm };
		constexpr Look Works{ 0x2B6F86, 0x86BDC0, 0xD9CDB0, 0xA8B98A, 0x8D8F93, Plant::Fir };
		constexpr Look Yard{ 0x1B7FA0, 0x7CCED2, 0xF0DDB4, 0x9CC47A, 0xB98A62, Plant::Palm };
		constexpr Look Floe{ 0x0E5F9C, 0x8FD4EC, 0xDCEFF8, 0xF2F8FC, 0xB4D4EA, Plant::Fir };
		constexpr Look Night{ 0x14406E, 0x3F86B0, 0xC9BE9C, 0x6E9A70, 0x9C8A74, Plant::Palm };
		constexpr Look Bay{ 0x1183A8, 0x7AD8DA, 0xFBE3BC, 0xA6CF7A, 0xD89A7C, Plant::Palm };
		constexpr Look Fields{ 0x2A7FA6, 0x8ACBD0, 0xEED9A4, 0xC9BC4A, 0xB98852, Plant::Palm };
		constexpr Look Lemons{ 0x0A93B8, 0x6FE0DC, 0xFCEBC4, 0xB9D65C, 0xE6CFA0, Plant::Palm };
		constexpr Look Vines{ 0x1A7C96, 0x80CFCB, 0xF4DDAE, 0xB6C25A, 0xC48A58, Plant::Palm };
	}
	using namespace TideFarIslandsLocal;

	Island FarIsland(int Slot)
	{
		switch (Far(Slot))
		{
		case Far::Carousel:
			// Round the turntable on all four sides, each at another time: fresh at the top, tired on the right and below, and nearly home on the left.
			return { "Carousel", "The middle turns. So does everything you put on it.", Tier::Medium, 3, Fair,
				{ { {42,255}, {230,255}, {470,275}, {740,290}, {960,235}, {1180,225}, {1300,360}, {1220,500}, {1030,540}, {1060,690}, {1210,790}, {1080,880}, {860,830}, {620,830}, {420,870}, {230,800}, {220,610}, {395,545} } },
				{}, Split::Turns, {}, .82f, 1, {},
				{ { {330,390}, 1 }, { {610,186}, 4 }, { {1130,360}, 0 }, { {1330,640}, 6 }, { {930,710}, 2 }, { {520,730}, 3 }, { {330,710}, 0 } },
				{ { {1352,885}, 62 }, { {1345,185}, 26 }, { {135,480}, 58 } } };
		case Far::Stones:
			return { "Stepping Stones", "Small rocks in a big sea. Each one holds one tower.", Tier::Medium, 4, OpenSea,
				{ { {42,300}, {220,290}, {400,210}, {600,250}, {620,430}, {450,520}, {260,600}, {290,790}, {500,850}, {700,770}, {780,590}, {860,380}, {1030,230}, {1230,290}, {1260,470}, {1120,590}, {1030,730}, {1150,850}, {1310,790} } },
				{}, Split::Turns, {}, .9f, 1,
				{ { {130,300}, {180,295}, 74 }, { {600,300}, {620,400}, 60 }, { {265,640}, {275,740}, 60 }, { {1190,832}, {1310,790}, 98 },
				  // the rocks
				  { {1064,446}, {1065,446}, 72 }, { {410,356}, {411,356}, 72 }, { {470,698}, {471,698}, 72 }, { {1204,664}, {1205,664}, 72 }, { {692,548}, {693,548}, 72 }, { {604,656}, {605,656}, 72 }, { {752,374}, {753,374}, 72 }, { {286,446}, {287,446}, 72 }, { {930,594}, {931,594}, 72 }, { {166,690}, {167,690}, 72 }, { {1190,178}, {1191,178}, 72 }, { {1060,900}, {1061,900}, 72 }, { {880,715}, {881,715}, 72 }, { {872,204}, {873,204}, 72 }, { {1344,386}, {1345,386}, 72 }, { {620,908}, {621,908}, 72 }, { {128,520}, {129,520}, 72 }, { {1344,560}, {1345,560}, 72 } },
				{ { {1064,446}, 1 }, { {410,356}, 0 }, { {470,698}, 2 }, { {1204,664}, 6 }, { {692,548}, 0 }, { {752,374}, 3 }, { {930,594}, 4 }, { {880,715}, 5 } }, {} };
		case Far::GoldMile:
			return { "Gold Mile", "They keep their wallets shut until the very last street.", Tier::Medium, 6, Boulevard,
				{ { {1440,845}, {1230,850}, {980,820}, {720,850}, {460,850}, {240,800}, {190,620}, {240,420}, {260,250}, {480,225}, {740,240}, {1000,215}, {1210,260}, {1290,400}, {1200,530}, {1000,535}, {720,535}, {450,535} } },
				{}, Split::Turns, {}, 1.16f, 1, {},
				{ { {360,380}, 2 }, { {620,385}, 1 }, { {880,380}, 0 }, { {1090,390}, 6 }, { {1100,690}, 4 }, { {840,690}, 3 }, { {580,690}, 1 } },
				{ { {640,150}, 40 }, { {880,150}, 40 }, { {1360,640}, 50 }, { {207,894}, 24 } } };
		case Far::Cord:
			return { "Extension Cord", "Two sockets for a whole island. Somebody has to start.", Tier::Hard, 8, Works,
				{ { {42,800}, {220,810}, {270,640}, {250,420}, {330,250}, {500,240}, {560,420}, {540,650}, {620,830}, {800,850}, {860,660}, {840,420}, {920,250}, {1110,235}, {1190,400}, {1170,600}, {1240,760} } },
				{}, Split::Turns, {}, 1.12f, 1, {},
				{ { {400,400}, 0 }, { {400,720}, 6 }, { {700,300}, 4 }, { {700,700}, 1 }, { {1010,420}, 3 }, { {1020,760}, 2 }, { {1310,330}, 0 } },
				{ { {118,520}, 24 }, { {1365,300}, 32 }, { {700,905}, 27 }, { {380,100}, 50 }, { {460,100}, 50 }, { {1000,95}, 50 }, { {1080,95}, 50 } } };
		case Far::Spring:
			// A big Z through a harbour yard, with the best places on both sides of its long slant.
			return { "Spring Cleaning", "Under all that junk there are some lovely spots.", Tier::Medium, 5, Yard,
				{ { {1440,260}, {1170,235}, {820,265}, {470,235}, {230,290}, {250,440}, {520,520}, {830,590}, {1130,660}, {1260,780}, {1120,880}, {800,860}, {480,885}, {220,800} } },
				{}, Split::Turns, {}, 1.22f, 1, {},
				{ { {600,385}, 1 }, { {860,420}, 0 }, { {1120,450}, 2 }, { {620,705}, 1 }, { {900,745}, 3 }, { {350,660}, 6 }, { {1330,520}, 4 } }, { { {120,420}, 26 } } };
		case Far::Iceberg:
			// Round and round into the middle. The floes lie off the corners, where nobody else gets as near to the outer round.
			return { "Iceberg", "The edge breaks off, piece by piece. You get your XP back.", Tier::Hard, 9, Floe,
				{ { {42,520}, {190,420}, {310,290}, {520,235}, {800,240}, {1060,245}, {1230,340}, {1270,520}, {1210,720}, {1050,840}, {800,860}, {560,845}, {390,750}, {400,590}, {570,520}, {790,530}, {970,570} } },
				{}, Split::Turns, {}, 1.17f, 1,
				{ { {420,500}, {1050,570}, 345 }, { {100,520}, {400,520}, 90 } },
				{ { {1310,850}, 1 }, { {170,250}, 2 }, { {1385,650}, 0 }, { {280,858}, 4 }, { {1340,230}, 1 }, { {1390,440}, 3 }, { {660,385}, 0 }, { {800,690}, 6 } }, { { {740,395}, 24 }, { {740,425}, 24 }, { {620,680}, 38 } } };
		case Far::Beacon:
			// Once round the lighthouse and a little further, so its beam comes past everybody.
			return { "Lighthouse Point", "The light is always on whoever is winning.", Tier::Hard, 7, Night,
				{ { {1440,240}, {1180,225}, {880,220}, {580,240}, {320,320}, {215,500}, {290,720}, {500,840}, {780,870}, {1050,830}, {1230,700}, {1250,510}, {1120,400} } },
				{}, Split::Turns, {}, .97f, 1, {},
				{ { {740,400}, 2 }, { {560,540}, 0 }, { {740,700}, 1 }, { {930,560}, 6 }, { {400,500}, 3 }, { {1110,660}, 4 } }, { { {740,560}, 54 } } };
		case Far::Bargain:
			return { "Bargain Bay", "Today only! And tomorrow something else, today only.", Tier::Medium, 5, Bay,
				{ { {42,250}, {260,235}, {440,300}, {480,480}, {400,660}, {470,830}, {680,870}, {840,770}, {820,570}, {800,370}, {930,235}, {1150,230}, {1290,350}, {1270,530}, {1120,610}, {1085,730}, {1190,800} } },
				{}, Split::Turns, {}, 1.16f, 1, {},
				{ { {300,420}, 1 }, { {250,700}, 4 }, { {640,420}, 2 }, { {650,680}, 0 }, { {1000,440}, 3 }, { {980,720}, 1 }, { {1120,370}, 6 } }, { { {120,420}, 32 }, { {1350,700}, 28 } } };
		case Far::Maze:
			return { "Lost in the Corn", "Nobody can see over it. Not even the scarecrow.", Tier::Expert, 11, Fields,
				{ { {42,240}, {250,225}, {480,235}, {600,330}, {560,480}, {400,530}, {230,600}, {230,770}, {400,860}, {640,850}, {790,740}, {790,540}, {800,350}, {930,230}, {1140,230}, {1280,350}, {1270,540}, {1150,660}, {1075,785}, {1176,862} } },
				{}, Split::Turns, {}, .81f, 1, {},
				{ { {180,400}, 1 }, { {408,346}, 6 }, { {420,690}, 2 }, { {660,660}, 0 }, { {690,420}, 4 }, { {1000,420}, 1 }, { {985,700}, 3 } }, { { {1040,700}, 22 }, { {120,860}, 24 }, { {1365,680}, 46 } } };
		case Far::Twins:
			// One road through the lemon trees, a fork in the middle, and a tank at either end. From the terrace between them a tower reaches both.
			return { "Twin Tanks", "One road, one fork, two tanks. Keep them level.", Tier::Hard, 12, Lemons,
				{ { {42,300}, {220,290}, {400,220}, {540,310}, {520,480}, {340,540}, {220,650}, {290,810}, {480,860}, {660,790}, {740,640}, {780,430}, {900,260}, {1090,210}, {1270,270}, {1310,420} },
				  { {42,300}, {220,290}, {400,220}, {540,310}, {520,480}, {340,540}, {220,650}, {290,810}, {480,860}, {660,790}, {740,640}, {930,640}, {980,800}, {1110,880}, {1280,840}, {1320,690} } },
				{}, Split::Turns, {}, 1, 1, {},
				{ { {380,390}, 1 }, { {660,420}, 4 }, { {400,690}, 2 }, { {600,640}, 0 }, { {930,450}, 1 }, { {1080,400}, 3 }, { {1120,690}, 0 }, { {830,850}, 6 } }, { { {1090,560}, 22 }, { {110,760}, 26 } } };
		default:
			return { "Lookout", "Two hills with a view. The best seats see it all.", Tier::Hard, 10, Vines,
				{ { {42,330}, {210,250}, {430,225}, {620,290}, {690,450}, {690,640}, {760,810}, {960,865}, {1170,830}, {1290,670}, {1300,450}, {1210,270}, {1010,225}, {880,330} } },
				{}, Split::Turns, {}, 1.19f, 1, {},
				{ { {420,520}, 1 }, { {540,400}, 0 }, { {560,640}, 2 }, { {1000,560}, 1 }, { {820,620}, 6 }, { {1140,690}, 3 }, { {1160,420}, 0 } },
				{ { {120,905}, 44 }, { {1000,450}, 27 }, { {470,745}, 22 }, { {1368,850}, 27 } } };
		}
	}

	Event FarEvent(int Slot)
	{
		switch (Far(Slot))
		{
		case Far::Carousel:
			return { Happens::FreeRide, "Free rides", "Free rides today! The turntable goes all the way round.", "Everything on it gets a turn on every side.", 3, 4, 12, 12 };
		case Far::Stones:
			return { Happens::Whale, "The whale", "A whale is on its way. It jumps right over the road!", "It throws them far back. Catch them when they come again.", 3, 4, 20, 7,
				{ {1480,60}, {1240,290}, {950,520}, {700,770}, {420,1010}, {300,1120} }, 260, 92, 0, false, .3f, 260, 0 };
		case Far::GoldMile:
			return { Happens::HappyHour, "Happy hour", "Happy hour! Surfers pay the gold price everywhere.", "Keep your abilities for it.", 3, 4, 10, 14 };
		case Far::Cord:
			return { Happens::PowerCut, "Power cut", "The power will fail. Towers far from a socket go dark!", "Two cables from a socket are always safe.", 3, 4, 12, 8 };
		case Far::Spring:
			return { Happens::FleaMarket, "Flea market", "Flea market tomorrow! Everybody will stop at every stall.", "Three stalls, three stops. Aim there.", 3, 4, 10, 15 };
		case Far::Iceberg:
			return { Happens::BlackIce, "Black ice", "The road will freeze! Whoever is slowed down there falls over.", "Slow them down and they land on their nose.", 3, 4, 10, 12,
				{}, 0, 0, 0, false, 0, 0, 0, 1.3f };
		case Far::Beacon:
			return { Happens::FullBeam, "Full beam", "The lighthouse keeper cleans the lamp. The beam gets twice as wide!", "More towers than ever are in the light.", 3, 4, 12, 12 };
		case Far::Bargain:
			return { Happens::Closing, "Closing sale", "Closing sale! For a few seconds everything is half price.", "Buy now, while they walk.", 3, 4, 14, 12 };
		case Far::Maze:
			return { Happens::Saucer, "Crop circles", "Lights over the corn! Something will press it flat.", "Flat corn hides nobody. Everybody sees everything.", 3, 4, 10, 12 };
		case Far::Twins:
			return { Happens::Lemonade, "Lemonade", "Somebody fills one tank with lemonade. The whole wave wants some!", "The sign says which tank. Get that side ready.", 3, 4, 0, 1.e6f };
		default:
			return { Happens::LowCloud, "Low clouds", "Clouds are coming in. Up there nobody will see far!", "The towers at the bottom don't mind.", 3, 4, 9, 15 };
		}
	}

	Custom FarCustom(int Slot)
	{
		switch (Far(Slot))
		{
		case Far::Carousel: return { Quirk::Turntable, "After every wave, the turntable moves on by a quarter.", { { {740,560}, 180 } } };
		case Far::Stones: return { Quirk::Rocks, "Every rock has room for one tower." };
		case Far::GoldMile: return { Quirk::Gold, "On gold, surfers pay triple. Before it, only half.", {}, .5f, 3, .76f };
		case Far::Cord: return { Quirk::Cord, "Build near a socket, or near a tower with power.", { { {695,520}, 190 }, { {1330,540}, 190 } } };
		case Far::Spring: return { Quirk::Junk, "Your driver clears junk nearby, but only during a wave.", { { {600,385}, 46 }, { {860,420}, 46 }, { {1120,450}, 46 }, { {620,705}, 46 }, { {900,745}, 46 }, { {350,660}, 46 } } };
		case Far::Iceberg: return { Quirk::Floes, "Every five waves a floe drifts off. Full refund.", { { {1310,850}, 84 }, { {170,250}, 84 }, { {1385,650}, 84 }, { {280,858}, 84 }, { {1340,230}, 84 }, { {1390,440}, 84 } } };
		case Far::Beacon: return { Quirk::Beam, "In the beam, towers work twice as fast.", { { {740,560}, 84 } } };
		case Far::Bargain: return { Quirk::Sale, "Every wave another tower is half price, upgrades too." };
		case Far::Maze: return { Quirk::Maze, "Towers can't see through the corn.", {
			{ {330,330}, 20 }, { {330,440}, 20 }, { {500,370}, 20 }, { {380,440}, 20 }, { {350,690}, 20 }, { {350,760}, 20 }, { {500,620}, 20 }, { {500,740}, 20 }, { {670,540}, 20 }, { {560,590}, 20 }, { {700,280}, 20 }, { {700,340}, 20 },
			{ {920,360}, 20 }, { {920,500}, 20 }, { {900,600}, 20 }, { {900,780}, 20 }, { {1060,340}, 20 }, { {1140,340}, 20 }, { {1130,420}, 20 }, { {1060,560}, 20 }, { {980,800}, 20 }, { {960,860}, 20 } } };
		case Far::Twins: return { Quirk::Fork, "At the fork, surfers go for the fuller tank." };
		default: return { Quirk::Lookout, "The higher a tower stands, the farther it sees.", {}, .84f, 1.36f };
		}
	}

	Relief FarRelief(int Slot)
	{
		switch (Far(Slot))
		{
		case Far::Carousel: // a flat fairground, a little higher at the back
			return { { { 0, 6, 11, 12, 15, 15, 12, 9, 7, 5, 4, 3, 3, 3, 3, 4, 6, 7 } },
				{ { {740,560}, 7 }, { {640,500}, 7 }, { {840,500}, 7 }, { {640,620}, 7 }, { {840,620}, 7 }, { {740,440}, 7 }, { {740,680}, 7 }, { {870,560}, 7 }, { {610,560}, 7 },
				  { {130,160}, 13 }, { {420,140}, 18 }, { {740,135}, 20 }, { {1050,125}, 20 }, { {1320,180}, 17 }, { {1370,520}, 9 }, { {1350,860}, 4 }, { {740,940}, 2 }, { {140,440}, 9 } }, 5 };
		case Far::Stones:
			return { { { 0, 4, 7, 6, 5, 4, 4, 3, 3, 3, 4, 6, 8, 8, 6, 5, 4, 4, 5 } }, { { {740,150}, 6 }, { {740,930}, 2 } }, 6 };
		case Far::GoldMile: // a street on a hillside: the lowest at the front, the gold in the middle
			return { { { 0, 3, 3, 3, 3, 4, 6, 10, 15, 17, 17, 16, 14, 11, 9, 8.5f, 8.5f, 9 } },
				{ { {130,160}, 19 }, { {400,130}, 23 }, { {740,135}, 25 }, { {1050,120}, 24 }, { {1330,190}, 20 }, { {620,385}, 13 }, { {1000,390}, 13 }, { {620,695}, 5 }, { {1000,695}, 5 }, { {1350,650}, 7 }, { {740,945}, 2 } }, 8 };
		case Far::Cord: // a big dam at the back and the works below it
			return { { { 0, 3, 7, 12, 18, 18, 13, 7, 3, 3, 7, 13, 18, 18, 14, 9, 6 } },
				{ { {140,300}, 17 }, { {420,140}, 24 }, { {700,150}, 27 }, { {1020,130}, 25 }, { {1320,220}, 20 }, { {410,520}, 11 }, { {700,520}, 11 }, { {1010,520}, 11 }, { {410,800}, 4 }, { {1020,820}, 4 }, { {1350,620}, 9 }, { {140,620}, 7 } }, 7 };
		case Far::Spring: // quays at the front, sheds at the back
			return { { { 0, 5, 9, 12, 13, 12, 9, 7, 6, 5, 4, 3, 3, 3 } },
				{ { {600,385}, 11 }, { {860,420}, 10 }, { {1120,450}, 8 }, { {620,705}, 5 }, { {900,745}, 4 }, { {350,660}, 6 }, { {130,160}, 16 }, { {470,130}, 18 }, { {820,140}, 18 }, { {1160,130}, 15 }, { {1350,520}, 6 }, { {1370,880}, 2 }, { {640,950}, 2 }, { {120,560}, 8 } }, 6 };
		case Far::Iceberg: // the top of something big
			return { { { 0, 5, 9, 11, 12, 11, 9, 7, 5, 4, 4, 5, 7, 9, 11, 12, 13 } },
				{ { {660,385}, 15 }, { {960,400}, 14 }, { {700,690}, 9 }, { {960,700}, 9 }, { {420,160}, 13 }, { {760,150}, 15 }, { {1080,160}, 12 }, { {1360,560}, 5 }, { {760,930}, 2 } }, 7 };
		case Far::Beacon: // the lighthouse stands on the top
			return { { { 0, 4, 8, 10, 11, 9, 6, 4, 3, 4, 6, 8, 9 } },
				{ { {740,560}, 17 }, { {640,500}, 14 }, { {840,620}, 14 }, { {740,420}, 13 }, { {740,710}, 10 }, { {520,560}, 10 }, { {960,560}, 12 }, { {130,160}, 13 }, { {430,135}, 16 }, { {880,130}, 17 }, { {1340,160}, 12 }, { {1370,600}, 7 }, { {1150,930}, 3 }, { {120,560}, 9 } }, 6 };
		case Far::Bargain: // a town on two steps
			return { { { 0, 6, 9, 9, 7, 4, 3, 4, 7, 11, 13, 13, 11, 8, 6, 4, 3 } },
				{ { {640,420}, 13 }, { {1000,440}, 11 }, { {300,420}, 10 }, { {640,690}, 6 }, { {980,720}, 6 }, { {250,700}, 6 }, { {140,150}, 14 }, { {640,140}, 20 }, { {1050,130}, 20 }, { {1350,180}, 14 }, { {1370,640}, 7 }, { {640,945}, 2 }, { {120,560}, 9 } }, 6 };
		case Far::Maze: // almost flat, or nobody would get lost
			return { { { 0, 6, 9, 9, 8, 7, 5, 4, 3, 3, 4, 5, 7, 9, 9, 8, 6, 5, 4, 3 } },
				{ { {420,400}, 8 }, { {180,400}, 9 }, { {420,690}, 5 }, { {690,420}, 8 }, { {1000,420}, 8 }, { {950,700}, 5 }, { {140,150}, 14 }, { {700,140}, 16 }, { {1050,130}, 16 }, { {1350,180}, 13 }, { {1370,700}, 6 }, { {640,945}, 2 } }, 6 };
		case Far::Twins: // terraces down to the sea, and one big step between the two tanks
			return { { { 0, 8, 14, 15, 13, 10, 7, 4, 3, 4, 7, 12, 17, 18, 16, 15 }, { 0, 8, 14, 15, 13, 10, 7, 4, 3, 4, 7, 7, 4, 3, 4, 6 } },
				{ { {400,390}, 16 }, { {650,420}, 14 }, { {400,690}, 7 }, { {600,620}, 9 }, { {930,450}, 15 }, { {1090,420}, 15 }, { {1100,560}, 11 }, { {1130,690}, 7 }, { {830,860}, 4 },
				  { {130,160}, 18 }, { {420,110}, 23 }, { {740,140}, 25 }, { {1090,110}, 25 }, { {1360,190}, 20 }, { {1375,560}, 10 }, { {120,500}, 11 }, { {130,880}, 4 }, { {650,945}, 2 }, { {1100,960}, 2 } }, 6 };
		default: // two hills, and the second one is the better seat
			return { { { 0, 9, 14, 13, 11, 7, 3, 3, 4, 7, 12, 18, 20, 21 } },
				{ { {380,470}, 24 }, { {440,560}, 20 }, { {300,540}, 20 }, { {420,720}, 9 }, { {250,760}, 6 }, { {1000,560}, 32 }, { {950,600}, 27 }, { {1070,610}, 27 }, { {1000,720}, 12 }, { {860,740}, 5 },
				  { {130,160}, 14 }, { {420,130}, 18 }, { {740,140}, 22 }, { {1040,120}, 24 }, { {1340,180}, 20 }, { {1365,560}, 11 }, { {480,930}, 2 }, { {1040,950}, 2 }, { {120,560}, 9 } }, 5 };
		}
	}

	std::vector<Set> FarWaves(int Slot)
	{
		switch (Far(Slot))
		{
		case Far::Carousel: return {
			{ "Two tickets, please", { { Twins, 18, .6f }, { Kid, 14, .6f, 2 } } },
			{ "Candy floss", { { Kid, 34, .35f }, { Mum, 3, 3.5f, 2 } } },
			{ "Balloon seller", { { Balloon, 6, 1.9f }, { Kid, 16, .6f, 1 } } },
			{ "Bumper cars", { { Roller, 14, .9f }, { Rubber, 24, .5f, 2 } } },
			{ "Queue for the big ride", { { Chain, 34, .45f }, { Carrier, 8, 1.6f, 2 } } },
			{ "Closing time at the fair", { { Mum, 7, 2.f }, { Balloon, 7, 1.9f, 1 }, { Twins, 30, .4f, 3 } } } };
		case Far::Stones: return {
			{ "Man overboard", { { Rubber, 20, .6f }, { Surfer, 12, .7f, 2 } } },
			{ "Seagull weather", { { Kite, 9, 1.1f }, { Comber, 4, 2.6f, 2 }, { Rubber, 10, .9f, 1 } } },
			{ "Ropes and hooks", { { Chain, 26, .5f }, { Hitcher, 6, 2.f, 2 } } },
			{ "Shipwreck", { { Carrier, 14, 1.f }, { Pans, 8, 1.8f, 2 } } },
			{ "High seas", { { Kite, 30, .45f }, { Rubber, 26, .5f, 2 } } },
			{ "All the way across", { { Heavy, 20, .9f }, { Chain, 30, .45f, 2 }, { Kite, 20, .6f, 4 } } } };
		case Far::GoldMile: return {
			{ "Window shopping", { { Surfer, 20, .6f }, { Mum, 2, 5.f, 2 } } },
			{ "Pocket money", { { Kid, 40, .3f }, { Comber, 3, 3.f, 3 } } },
			{ "Wallets out", { { Comber, 8, 1.7f }, { Surfer, 20, .6f, 2 } } },
			{ "Personal shoppers", { { Carrier, 16, .9f }, { Leader, 5, 2.6f, 1 } } },
			{ "The big sale", { { Twins, 40, .35f }, { Comber, 6, 2.2f, 2 } } },
			{ "Last shopping day", { { Comber, 8, 1.8f }, { Carrier, 16, 1.f, 1 }, { Surfer, 44, .3f, 3 } } } };
		case Far::Cord: return {
			{ "Night shift", { { Heavy, 12, 1.f }, { Lullaby, 3, 4.f, 2 } } },
			{ "Spare parts", { { Pans, 6, 1.9f }, { Roller, 5, 1.8f, 2 } } },
			{ "Somebody tripped", { { Chain, 24, .55f }, { Builder, 4, 3.f, 2 } } },
			{ "Meter readers", { { Sneak, 22, .6f }, { Leader, 4, 3.f, 1 } } },
			{ "Overtime pay", { { Heavy, 20, .8f }, { Builder, 7, 2.2f, 2 } } },
			{ "Short circuit", { { Sneak, 26, .5f }, { Pans, 12, 1.3f, 1 }, { Lullaby, 6, 2.6f, 2 } } } };
		case Far::Spring: return {
			{ "Early birds", { { Surfer, 18, .5f }, { Carrier, 4, 2.f, 3 } } },
			{ "Attic treasures", { { Pans, 5, 2.f }, { Kid, 20, .5f, 1 } } },
			{ "Hagglers", { { Comber, 6, 2.f }, { Twins, 24, .5f, 2 } } },
			{ "Moving house", { { Carrier, 18, .8f }, { Heavy, 8, 1.6f, 2 } } },
			{ "Everything must go", { { Kid, 50, .25f }, { Mum, 6, 2.4f, 2 } } },
			{ "One last box", { { Pans, 12, 1.4f }, { Carrier, 16, 1.f, 1 }, { Comber, 8, 2.f, 3 } } } };
		case Far::Iceberg: return {
			{ "Polar swimmers", { { Rubber, 20, .6f }, { Surfer, 12, .7f, 2 } } },
			{ "Penguin walk", { { Twins, 26, .45f }, { Mum, 2, 5.f, 2 } } },
			{ "Snow chains", { { Chain, 26, .5f }, { Roller, 6, 1.8f, 2 } } },
			{ "Thermal underwear", { { Heavy, 14, 1.f }, { Leader, 4, 3.f, 1 } } },
			{ "Figure skaters", { { Roller, 20, .7f }, { Sneak, 12, 1.f, 2 } } },
			{ "The ice gets thin", { { Heavy, 20, .9f }, { Roller, 14, 1.1f, 1 }, { Rubber, 36, .4f, 3 } } } };
		case Far::Beacon: return {
			{ "Night swimmers", { { Surfer, 18, .6f }, { Sneak, 8, 1.2f, 2 } } },
			{ "Moths", { { Kite, 8, 1.3f }, { Twins, 16, .7f, 1 } } },
			{ "Lullabies", { { Lullaby, 3, 4.f }, { Heavy, 10, 1.2f, 1 } } },
			{ "Smugglers", { { Sneak, 20, .7f }, { Carrier, 8, 1.6f, 2 } } },
			{ "Lights off, race on", { { Roller, 18, .7f }, { Sneak, 14, .9f, 2 } } },
			{ "The night before the king", { { Lullaby, 6, 2.6f }, { Heavy, 16, 1.f, 1 }, { Sneak, 24, .6f, 3 } } } };
		case Far::Bargain: return {
			{ "First in the queue", { { Roller, 7, 1.3f }, { Surfer, 14, .7f, 2 } } },
			{ "Two for one", { { Twins, 30, .4f } } },
			{ "Full baskets", { { Carrier, 12, 1.1f }, { Mum, 3, 3.6f, 2 } } },
			{ "Coupon club", { { Leader, 6, 2.2f }, { Kid, 36, .35f, 1 } } },
			{ "Flat screens", { { Pans, 9, 1.6f }, { Heavy, 12, 1.2f, 2 } } },
			{ "Elbows out", { { Roller, 20, .7f }, { Carrier, 18, .9f, 1 }, { Mum, 6, 2.6f, 3 } } } };
		case Far::Maze: return {
			{ "Second left", { { Surfer, 20, .6f }, { Leader, 2, 5.f, 2 } } },
			{ "Hide and seek", { { Sneak, 12, .9f }, { Kid, 16, .6f, 2 } } },
			{ "Crows", { { Kite, 10, 1.1f }, { Comber, 3, 3.f, 2 } } },
			{ "Still lost", { { Chain, 30, .45f }, { Hitcher, 5, 2.4f, 2 } } },
			{ "Pop goes the corn", { { Kid, 44, .28f }, { Balloon, 5, 2.4f, 2 } } },
			{ "Everybody found the exit", { { Sneak, 24, .6f }, { Heavy, 14, 1.1f, 1 }, { Kite, 16, .8f, 3 } } } };
		case Far::Twins: return {
			{ "Left or right", { { Surfer, 18, .6f }, { Kid, 16, .5f, 2 } } },
			{ "Bitter lemons", { { Heavy, 8, 1.5f }, { Roller, 5, 1.8f, 2 } } },
			{ "Double booking", { { Twins, 28, .45f }, { Leader, 3, 4.f, 2 } } },
			{ "Second opinion", { { Carrier, 14, 1.f }, { Sneak, 10, 1.2f, 2 } } },
			{ "A straw for everybody", { { Kid, 46, .28f }, { Mum, 5, 2.8f, 2 } } },
			{ "Both at once", { { Roller, 18, .8f }, { Heavy, 14, 1.1f, 1 }, { Twins, 30, .45f, 3 } } } };
		default: return {
			{ "Hiking club", { { Carrier, 8, 1.4f }, { Surfer, 14, .7f, 2 } } },
			{ "Paragliders", { { Kite, 9, 1.2f }, { Carrier, 7, 1.5f, 2 } } },
			{ "Cheese and grapes", { { Melon, 5, 2.4f }, { Kid, 16, .6f, 2 } } },
			{ "Mountain bikes", { { Roller, 18, .7f }, { Leader, 5, 2.6f, 1 } } },
			{ "Hot-air morning", { { Balloon, 7, 2.f }, { Kite, 10, 1.2f, 2 }, { Heavy, 10, 1.2f, 1 } } },
			{ "Grape harvest", { { Melon, 9, 1.7f }, { Carrier, 14, 1.1f, 1 }, { Kite, 26, .5f, 3 } } } };
		}
	}

	void FarBosses(int Slot, int (&Out)[3])
	{
		static constexpr int All[FarMaps][3] = { { Captain, Brenda, Baggage }, { Shark, Captain, Giant }, { Van, Baggage, Thermidor }, { Giant, Klaus, Gouda }, { Captain, Gouda, Klaus }, { Brenda, Van, Baggage }, { Shark, Klaus, Giant }, { Captain, Klaus, Gouda }, { Van, Brenda, Thermidor }, { Brenda, Giant, Klaus }, { Van, Shark, Thermidor } };
		const int I = std::clamp(Slot, 0, FarMaps-1);
		for (int N = 0; N < 3; ++N) Out[N] = All[I][N];
	}

	Job FarJob(int Slot, int Which)
	{
		static const Job All[FarMaps][JobsEach] = {
			{ { "One for each horse", Task::Few, 6, 1 }, { "Dizzy drivers", Task::Ram, 200, 1 }, { "Hold on tight", Task::Dry, 0, 1 }, { "Another round", Task::Wave, 45, 1 } },
			{ { "Dry feet", Task::Dry, 0, 1 }, { "Five rocks will do", Task::Few, 5, 1 }, { "Rock glue", Task::Merge, 3, 1 }, { "Bridge toll", Task::Ram, 200, 1 } },
			{ { "Full wallet", Task::Rich, 4000, 1 }, { "Window shopper", Task::Kinds, 3, 1 }, { "Not one got home", Task::Dry, 0, 1 }, { "Millionaire", Task::Rich, 8000, 2 } },
			{ { "Short cables", Task::Few, 5, 1 }, { "Low power", Task::Small, 0, 1 }, { "No hands", Task::Hands, 0, 1 }, { "Fully charged", Task::Merge, 4, 2 } },
			{ { "Best seats", Task::Few, 4, 1 }, { "Room service", Task::Crates, 24, 1 }, { "View from the top", Task::Dry, 0, 2 }, { "Cellar key", Task::Topple, 3, 1 } },
			{ { "Spick and span", Task::Crates, 20, 1 }, { "Minimalist", Task::Few, 5, 1 }, { "Haggle hard", Task::Rich, 4000, 1 }, { "Not a speck", Task::Dry, 0, 2 } },
			{ { "Thin ice", Task::Few, 5, 1 }, { "Cool driver", Task::Ram, 200, 1 }, { "Frozen together", Task::Merge, 3, 1 }, { "Still floating", Task::Wave, 45, 1 } },
			{ { "Night shift", Task::Hands, 0, 1 }, { "In the spotlight", Task::Few, 5, 1 }, { "Lights out", Task::Dry, 0, 2 }, { "Keeper's helper", Task::Crates, 24, 1 } },
			{ { "Penny pincher", Task::Rich, 4000, 1 }, { "Brand loyalty", Task::Kinds, 3, 1 }, { "Small change", Task::Small, 0, 1 }, { "Sold out", Task::Wave, 45, 1 } },
			{ { "No map needed", Task::Dry, 0, 2 }, { "Short cut", Task::Few, 5, 1 }, { "Popcorn", Task::Merge, 4, 1 }, { "Mowing", Task::Ram, 250, 1 } },
			{ { "Not a drop", Task::Dry, 0, 2 }, { "Split in two", Task::Few, 6, 1 }, { "Lemon squeezer", Task::Ram, 200, 1 }, { "Twice as sour", Task::Merge, 4, 1 } }
		};
		return All[size_t(std::clamp(Slot, 0, FarMaps-1))][size_t(std::clamp(Which, 0, JobsEach-1))];
	}
}
