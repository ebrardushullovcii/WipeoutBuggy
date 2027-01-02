// What every island of Tower Defense looks like, in tables. Change a colour, a sun or a landmark here and nothing else has to follow.
#include "TideLooks.h"
#include "TideFarIslands.h"
#include "TideIslands.h"
#include "TideMaker.h"

namespace TideGround
{
	const TCHAR* const RedGround = TEXT("Maps/Redwater/Materials/MI_Ground_Sand");
	const FMood Noon{ 6.f, { 1, .86f, .68f }, 1.7f, { 1, .88f, .72f }, { .3f, .27f, .16f }, { .25f, .53f, .95f }, { .14f, .35f, .805f }, { .03f, .17f, .66f }, .5f, .55f, .004f, { .26f, .53f, .93f }, .2f, 6850, .04f, .94f, 0, 0 };
	const FMood Red{ 6.6f, { 1, .76f, .5f }, 1.75f, { .86f, .9f, 1 }, { .42f, .2f, .1f }, { 1, .64f, .38f }, { .41f, .67f, .64f }, { .02f, .21f, .46f }, .45f, .5f, .0032f, { .95f, .62f, .4f }, .2f, 6600, 0, 1, 0, 0 };
	const FMood Winter{ 4.9f, { 1, .86f, .68f }, 1.6f, { 1, .85f, .7f }, { .55f, .55f, .58f }, { .74f, .84f, .93f }, { .24f, .52f, .9f }, { .04f, .2f, .66f }, .5f, .55f, .0016f, { .6f, .74f, .92f }, 0, 6500, 0, 1, 0, 0 };
	const FMood Evening{ 6.2f, { 1, .56f, .36f }, 1.7f, { .74f, .7f, 1 }, { .36f, .2f, .26f }, { 1, .5f, .36f }, { .62f, .38f, .62f }, { .08f, .1f, .42f }, .4f, .5f, .0036f, { .86f, .46f, .5f }, .3f, 6500, .02f, 1, -27, 28 };

#define RED(Name) TEXT("Maps/Redwater/Meshes/" Name)
#define SKI(Name) TEXT("Maps/Ski/Meshes/" Name)
	/** Looks that islands share, before each gets its own. */
	FTheme Coast()
	{
		FTheme T{ TEXT("Materials/MI_Ground_Grass"), 0x53a938, 0xc5dc44, 0x23855a, 0xf1ddae, 0xfbecc6, 0xd8c39a, 0xe2cfa8, 0xc9c3a0, 0xde8a47, 0xffca79, 0x75412f, 0xbf7941, .4f, 1, 1, 1, Noon };
		T.Trees = { { TEXT("Plants/Palm_##_LOD0"), 5, .85f, 1.2f, 12 } };
		T.Bushes = { { TEXT("Plants/Myrtle_##_LOD0"), 4, 1.f, 1.9f, 12 }, { TEXT("Plants/Heliconia_##_LOD0"), 6, 1.1f, 1.9f, 10 } };
		T.Dune = { { TEXT("Plants/Agave_##_LOD0"), 6, 1.f, 1.8f, 10 } };
		T.Cover = { { TEXT("Plants/Dune_##_LOD0"), 14, 1.f, 1.6f, 6 }, { TEXT("Plants/Dune_##_LOD0"), 14, 1.f, 1.6f, 6 }, { TEXT("Plants/Oats_##_LOD0"), 4, 1.f, 1.6f, 6 } };
		T.Flowers = { { TEXT("Plants/Poppy_##_LOD0"), 7, 1.f, 1.7f, 6 } };
		T.Rocks = { { TEXT("Map/Tuff_##"), 8, .6f, 3.4f, 25 } };
		T.Stacks = { { TEXT("Map/Tuff_##"), 8, 3.f, 8.f, 0 } };
		T.Homes = { { { TEXT("Map/Sunbreak_Light") }, .62f, 10, 4.5f, 0 }, { { TEXT("Map/Town_house_0") }, .8f, -604, 7, 0 }, { { TEXT("Map/Town_house_1") }, .8f, -604, 7, 0 }, { { TEXT("Map/Wind_pump") }, .8f, 10, 4, 20 }, { { TEXT("Map/Town_house_2") }, .8f, -604, 7, 0 } };
		T.Finds = { { { TEXT("Map/Parasol_1") }, 1.6f, 4, 3.6f, EWhere::Sand }, { { TEXT("Map/Parasol_2") }, 1.6f, 4, 3.6f, EWhere::Sand }, { { RED("Deck_chairs") }, 1.2f, 6, 3.6f, EWhere::Sand }, { { RED("Lifeguard_chair") }, 1.f, 2, 4, EWhere::Sand, true },
			{ { RED("Sandcastle") }, .42f, 1, 4.5f, EWhere::Sand, true }, { { RED("Rowing_boat_#") }, 1.5f, 3, 4, EWhere::Sand }, { { RED("Rubber_duck") }, .75f, 2, 6, EWhere::Water }, { { RED("Regatta_boat_3") }, 1.3f, 2, 6, EWhere::Water }, { { RED("Drum_buoy_#") }, 1.2f, 4, 4, EWhere::Water } };
		return T;
	}
	FTheme Lagoon()
	{
		FTheme T = Coast();
		T.LawnA = 0x3fa35a; T.LawnB = 0xa8dc6a; T.Shade = 0x1d7f72; T.SandA = 0xf7e6c8; T.SandB = 0xfff4dc; T.WetA = 0xe0cfae; T.WetB = 0xeadbbd; T.TrailA = 0xe8a868; T.TrailB = 0xffdc9c; T.MudA = 0x8a5a3a; T.MudB = 0xc98a55;
		T.Trees.Add({ TEXT("Plants/Citrus_##_LOD0"), 3, .7f, .95f, 12 }); T.Groves = 26;
		T.Homes = { { { TEXT("Map/Town_house_2") }, .8f, -604, 7, 0 }, { { RED("Drum_beach_hut_0") }, 1.9f, 10, 4, 0 }, { { RED("Drum_beach_hut_1") }, 1.9f, 10, 4, 0 }, { { TEXT("Map/Sunbreak_Light") }, .62f, 10, 4.5f, 0 }, { { RED("Drum_beach_hut_2") }, 1.9f, 10, 4, 0 } };
		return T;
	}
	FTheme Desert()
	{
		FTheme T{ RedGround, 0xc98a55, 0xe9b26a, 0xb87446, 0xf6d894, 0xfff0b8, 0xd9b070, 0xe6c080, 0xc09a68, 0xe39a66, 0xf6c48c, 0xa85c3c, 0xc47a50, .5f, 1, 1, 0, Red };
		T.Trees = { { TEXT("Maps/Redwater/Plants/Joshua_##_LOD0"), 2, 1.f, 1.35f, 20 }, { TEXT("Plants/Saguaro_##_LOD0"), 3, 1.f, 1.5f, 10 } };
		T.Bushes = { { TEXT("Maps/Redwater/Plants/Paddle_##_LOD0"), 3, .7f, 1.1f, 5 }, { TEXT("Maps/Redwater/Plants/Barrel_##_LOD0"), 3, .8f, 1.3f, 5 }, { TEXT("Maps/Redwater/Plants/Ocotillo_##_LOD0"), 2, .7f, 1.f, 5 } };
		T.Dune = { { TEXT("Plants/Agave_##_LOD0"), 6, 1.f, 1.8f, 10 } };
		T.Cover = { { TEXT("Maps/Redwater/Plants/Goldgrass_##_LOD0"), 3, .35f, .6f, 2 } };
		T.Flowers = { { TEXT("Maps/Redwater/Plants/Marigold_##_LOD0"), 3, .4f, .65f, 0 } };
		T.Rocks = { { RED("Red_rock_boulders_0"), 1, .4f, 1.3f, 30 } };
		T.Stacks = { { RED("Red_rock_balanced_#"), 3, 1.f, 2.4f, 0 } };
		T.Homes = { { { RED("Mining_house_0") }, .72f, -672, 7, 0 }, { { RED("Mining_house_1") }, .72f, -672, 7, 0 }, { { TEXT("Map/Wind_pump") }, .8f, 10, 4, 20 }, { { RED("Red_rock_balanced_2") }, 1.f, 30, 5, 0 }, { { RED("Mining_house_2") }, .72f, -672, 7, 0 } };
		T.Finds = { { { RED("Whale_skeleton") }, .42f, 1, 9, EWhere::Sand }, { { RED("Deck_chairs") }, 1.2f, 4, 3.6f, EWhere::Sand }, { { RED("Bathtub") }, 1.6f, 2, 4, EWhere::Sand }, { { RED("Rain_barrels") }, 1.3f, 4, 3, EWhere::Rim }, { { RED("Red_rock_balanced_0") }, .6f, 3, 4, EWhere::Rim },
			{ { TEXT("Map/Parasol_1") }, 1.6f, 4, 3.6f, EWhere::Sand }, { { RED("Rowing_boat_#") }, 1.5f, 3, 4, EWhere::Sand }, { { RED("Sign_no_diving") }, 1.f, 1, 3.5f, EWhere::Sand, true }, { { RED("Drum_buoy_#") }, 1.2f, 4, 4, EWhere::Water } };
		T.Groves = 15; T.Blades = 900; T.Drifts = 18;
		T.Road = TEXT("Materials/MI_Ground_Dirt"); // Redwater blows pale sand over its hard ground, and from up here that looks like stripes on the road
		return T;
	}
	FTheme Canyon()
	{
		FTheme T = Desert(); T.Road = nullptr;
		T.Ground = TEXT("Materials/MI_Ground_Dirt"); // red earth all over, without Redwater's stripes of blown sand
		T.LawnA = 0xd58058; T.LawnB = 0xeeb084; T.Shade = 0xbc664a; T.TrailA = 0xf4d79c; T.TrailB = 0xfff0c0; T.MudA = 0x8a4634; T.MudB = 0xb06a48;
		T.SandA = 0xf3dcb0; T.SandB = 0xfcebc8; T.WetA = 0xd8b98c; T.WetB = 0xe4c79c;
		T.Stacks = { { RED("Red_butte_#"), 3, .16f, .26f, 0 } };
		return T;
	}
	FTheme Snow()
	{
		FTheme T{ TEXT("Maps/Ski/Materials/MI_Ground_Grass"), 0xdfeaf7, 0xf6f9fd, 0xbdd2ee, 0xc4dcf0, 0xdcecf8, 0xa9cbe6, 0xb6d4ea, 0x7fa8c8, 0xc3d6ee, 0xd4e3f5, 0x8fb0dc, 0xa4c0e6, .55f, 0, 0, 1, Winter };
		T.Trees = { { TEXT("Maps/Ski/Plants/Snowfir_##_LOD0"), 3, .75f, 1.1f, 0 } };
		T.Bushes = { { TEXT("Maps/Ski/Plants/Youngfir_##_LOD0"), 3, 1.f, 1.7f, 0 }, { SKI("Snow_heap_#"), 3, .5f, 1.f, 5 } };
		T.Dune = { { SKI("Snow_heap_#"), 3, .5f, .9f, 5 } };
		T.Cover = { { TEXT("Maps/Ski/Plants/Youngfir_##_LOD0"), 3, .35f, .6f, 0 } };
		T.Flowers = {};
		T.Rocks = { { SKI("Snow_heap_#"), 3, .8f, 2.2f, 0 } };
		T.Stacks = { { TEXT("Map/Tuff_##"), 8, 3.f, 8.f, 0 } };
		T.Homes = { { { SKI("Chalet_0"), SKI("Chalet_0_windows") }, .72f, 10, 7, 180 }, { { SKI("Chalet_1"), SKI("Chalet_1_windows") }, .72f, 10, 7, 180 }, { { SKI("Church"), SKI("Church_windows") }, .5f, 10, 6, 180 }, { { SKI("Chalet_2"), SKI("Chalet_2_windows") }, .66f, 10, 7, 180 }, { { SKI("Frozen_bar") }, 1.2f, 10, 5, 180 } };
		T.Finds = { { { SKI("Sledge") }, 1.5f, 4, 3, EWhere::Rim }, { { SKI("Skis_in_the_snow") }, 1.2f, 5, 2.5f, EWhere::Rim }, { { SKI("Surfer_in_the_snow") }, 1.4f, 2, 3, EWhere::Rim }, { { SKI("Snowballs") }, 1.f, 4, 3, EWhere::Rim }, { { SKI("Avalanche_fence") }, 1.f, 4, 4, EWhere::Rim, true },
			{ { SKI("Sign_slope") }, .8f, 1, 4, EWhere::Rim, true }, { { SKI("Sign_school") }, .8f, 1, 4, EWhere::Rim, true }, { { SKI("Hockey_goal") }, 1.4f, 2, 3, EWhere::Sand }, { { TEXT("Map/Parasol_1") }, 1.6f, 2, 3.6f, EWhere::Sand }, { { RED("Rubber_duck") }, .75f, 1, 6, EWhere::Water } };
		T.Groves = 20; T.Blades = 70; T.Drifts = 0;
		return T;
	}
	FTheme Dusk()
	{
		FTheme T = Coast();
		T.Mood = Evening;
		T.Finds.Add({ { RED("Fishing_boat_Hope") }, .8f, 1, 9, EWhere::Water });
		return T;
	}

#define CORN(Name) TEXT("Maps/Corn/Meshes/" Name)
#define AIR(Name) TEXT("Maps/Airport/Meshes/" Name)
#define DAM(Name) TEXT("Maps/Dam/Meshes/" Name)
#define MOON(Name) TEXT("Maps/Moon/Meshes/" Name)
#define SHIP(Name) TEXT("Maps/Ship/Meshes/" Name)
	// The same fields as FMood: sun, its colour, sky light, its colour, light from the ground, sky at the horizon, in the middle, at the top, where the middle is, how fast it changes, haze, its colour, exposure, warmth, tint, colourfulness, how high and from where the sun comes (0 is the level's own).
	const FMood Harvest{ 6.4f, { 1, .74f, .44f }, 1.8f, { .98f, .88f, .84f }, { .4f, .32f, .14f }, { 1, .74f, .46f }, { .5f, .62f, .82f }, { .08f, .2f, .6f }, .42f, .5f, .0026f, { .95f, .72f, .5f }, .2f, 6700, 0, 1.03f, 0, 14 };
	const FMood PinkMorning{ 6.2f, { 1, .82f, .68f }, 1.75f, { 1, .88f, .95f }, { .26f, .3f, .18f }, { 1, .62f, .5f }, { .78f, .5f, .76f }, { .1f, .27f, .8f }, .42f, .55f, .0024f, { .9f, .66f, .74f }, .2f, 6600, .02f, 1.02f, 0, -22 };
	const FMood SeaMorning{ 5.8f, { 1, .9f, .76f }, 1.75f, { .84f, .94f, 1 }, { .26f, .3f, .28f }, { .74f, .88f, .92f }, { .3f, .62f, .84f }, { .05f, .24f, .62f }, .45f, .5f, .0044f, { .66f, .82f, .9f }, .22f, 6700, .02f, .98f, 0, -34 };
	const FMood Fall{ 6.f, { 1, .8f, .54f }, 1.75f, { .86f, .93f, 1 }, { .34f, .27f, .12f }, { .78f, .84f, .88f }, { .36f, .6f, .84f }, { .07f, .32f, .78f }, .45f, .5f, .0034f, { .68f, .74f, .82f }, .2f, 6700, .02f, 1, 0, 20 };
	const FMood MoonNight{ 5.4f, { .96f, .94f, 1 }, 1.35f, { .62f, .64f, 1 }, { .4f, .3f, .16f }, { .1f, .09f, .32f }, { .03f, .03f, .14f }, { .005f, .006f, .04f }, .4f, .5f, .0012f, { .12f, .11f, .34f }, .2f, 6600, 0, 1, 0, -10 };
	const FMood Storm{ 5.6f, { 1, .62f, .4f }, 1.7f, { .74f, .74f, .98f }, { .4f, .2f, .12f }, { 1, .5f, .3f }, { .56f, .36f, .5f }, { .1f, .1f, .34f }, .42f, .5f, .0044f, { .88f, .5f, .42f }, .24f, 6500, 0, 1.02f, 0, 30 };
	const FMood Gala{ 5.2f, { 1, .6f, .44f }, 1.8f, { .78f, .66f, 1 }, { .34f, .2f, .34f }, { 1, .46f, .46f }, { .5f, .28f, .62f }, { .07f, .06f, .34f }, .42f, .5f, .003f, { .74f, .4f, .62f }, .3f, 6500, .02f, 1.04f, 0, 36 };
	const FMood Milk{ 6.3f, { 1, .9f, .76f }, 1.8f, { 1, .92f, .9f }, { .36f, .3f, .24f }, { .62f, .9f, .94f }, { .26f, .68f, .88f }, { .04f, .3f, .74f }, .45f, .5f, .003f, { .6f, .86f, .92f }, .2f, 6800, .03f, 1, 0, 8 };

	// ---- small scenes for open lawns. Everything is half as big again as on the big maps, or nobody sees it from up there.
	/** The same flower over and over, in a ring or a full bed. */
	static FNook Bed(const TCHAR* Flower, float Wide, int32 Many, float Size, const TArray<FPiece>& Middle, int32 Most = 3)
	{
		FNook N{ Wide + .5f, Middle, Most };
		for (int32 I = 0; I < Many; ++I) N.Pieces.Add({ { Flower }, Wide * FMath::Cos(2.f * PI * I / Many), Wide * FMath::Sin(2.f * PI * I / Many), Size, I * 137.f, 4 });
		return N;
	}
	static FNook Sunbath() { return { 4.2f, { { { SHIP("Drum_Parasol_a") }, 0, .9f, 1.5f }, { { SHIP("Drum_Lounger_a") }, -1.9f, -.6f, 1.7f, 80 }, { { SHIP("Drum_Lounger_a") }, 2.f, -.5f, 1.7f, 98 } }, 2 }; }
	static FNook PinkBath() { return { 4.2f, { { { SHIP("Drum_Parasol_c") }, 0, .9f, 1.5f }, { { SHIP("Drum_Lounger_b") }, -1.9f, -.6f, 1.7f, 80 }, { { SHIP("Drum_Lounger_b") }, 2.f, -.5f, 1.7f, 98 } }, 2 }; }
	static FNook Towel() { return { 3.6f, { { { MOON("Beach_towel_and_parasol") }, 0, 0, 1.5f, 20 } }, 2 }; }
	static FNook DeckChairs() { return { 3.8f, { { { RED("Deck_chairs") }, 0, 0, 1.5f, 200 } }, 2 }; }
	static FNook Sandpit() { return { 4.4f, { { { RED("Sandcastle") }, 0, .6f, .45f, 180, 30 }, { { RED("Drum_bucket_0") }, -3.2f, -1.4f, 1.3f }, { { RED("Drum_bucket_1") }, 2.9f, -2.f, 1.1f, 40 } }, 2 }; }
	static FNook Buffet() { return { 4.4f, { { { SHIP("Drum_Buffet") }, 0, -.4f, 1.5f, 90 }, { { SHIP("Drum_Parasol_b") }, 0, 2.2f, 1.5f }, { { SHIP("Drum_Strawberry") }, 3.6f, 0, .8f } }, 2 }; }
	static FNook FlowerBoat() { return { 4.2f, { { { RED("Rowing_boat_1") }, 0, 0, 1.6f, 30 }, { { TEXT("Plants/Poppy_01_LOD0") }, -1.2f, -.5f, 1.6f, 0, -40 }, { { TEXT("Plants/Poppy_03_LOD0") }, 0, 0, 1.8f, 80, -40 }, { { TEXT("Plants/Poppy_04_LOD0") }, 1.3f, .6f, 1.6f, 190, -40 } }, 2 }; }
	static FNook Cows() { return { 5.2f, { { { CORN("Cow") }, -1.8f, -.8f, 1.2f, 200 }, { { CORN("Cow") }, 2.4f, 1.2f, 1.1f, 330 }, { { CORN("Drum_hay_bale") }, .4f, 2.8f, 1.7f, 20 }, { { CORN("Drum_milk_can") }, -3.6f, 1.6f, 1.5f } }, 3 }; }
	static FNook Pie() { return { 4.6f, { { { CORN("Cherry_pie") }, 0, 0, .33f, 0, -5 }, { { CORN("Drum_milk_can") }, 4.f, 1.4f, 1.3f } }, 1 }; }
	static FNook GreenPie() { return { 4.6f, { { { CORN("Pumpkin_pie") }, 0, 0, .33f, 0, -5 }, { { CORN("Drum_hay_bale") }, -3.8f, 2.2f, 1.4f, 30 } }, 1 }; }
	static FNook Bales() { return { 3.8f, { { { CORN("Drum_hay_bale") }, -1.7f, 0, 1.6f, 10 }, { { CORN("Drum_hay_bale") }, 1.7f, .3f, 1.6f, -8 }, { { CORN("Drum_hay_bale") }, 0, .1f, 1.6f, 4, -106 }, { { CORN("Drum_grumpy_bale") }, 1.2f, -2.3f, 1.2f, 200 } }, 2 }; }
	static FNook Camp() { return { 4.2f, { { { TEXT("Props/Flame_Orange") }, 0, 0, 2.2f }, { { RED("Drum_bucket_1") }, 2.1f, -1.9f, 1.1f }, { { MOON("Deck_chair_parasol") }, -2.7f, .7f, 1.5f, 240 }, { { MOON("Deck_chair_parasol") }, 2.6f, 1.3f, 1.5f, 130 }, { { RED("Rain_barrels") }, -.4f, 3.f, .9f } }, 2 }; }
	static FNook Bath() { return { 3.6f, { { { RED("Bathtub") }, 0, 0, 1.6f, 15 }, { { DAM("Drum_lost_duck") }, .2f, .1f, .8f, 200, -60 }, { { RED("Drum_bucket_2") }, 2.9f, -1.3f, 1.1f } }, 1 }; }
	static FNook LivingRoom() { return { 4.6f, { { { DAM("Drum_lost_armchair") }, -2.1f, 1.f, 1.6f, 0 }, { { DAM("Drum_lost_tv") }, 2.3f, .4f, 1.5f, 200 }, { { DAM("Drum_lost_umbrella") }, -2.6f, 2.2f, 1.3f }, { { DAM("Drum_lost_phone") }, .2f, -2.1f, 1.3f, 40 } }, 1 }; }
	static FNook Concert() { return { 4.f, { { { DAM("Drum_lost_piano") }, -1.2f, .6f, 1.7f, 270 }, { { DAM("Drum_lost_gramophone") }, 2.4f, 0, 1.6f, 250 } }, 1 }; }
	static FNook Bathroom() { return { 3.8f, { { { DAM("Drum_lost_toilet") }, -1.7f, .5f, 1.6f, 180 }, { { RED("Bathtub") }, 1.5f, .9f, 1.2f, 70 }, { { DAM("Drum_lost_duck") }, 1.5f, .9f, .6f, 250, -60 }, { { DAM("Drum_lost_boot") }, -.3f, -2.1f, 1.4f, 300 } }, 1 }; }
	static FNook Kitchen() { return { 3.6f, { { { DAM("Drum_lost_fridge") }, -1.5f, .5f, 1.6f, 230 }, { { DAM("Drum_lost_suitcase") }, 1.9f, .6f, 1.6f, 60 }, { { DAM("Drum_lost_clock") }, 1.f, 2.4f, 1.3f, 200 } }, 1 }; }
	static FNook Chest() { return { 3.4f, { { { DAM("Drum_lost_chest") }, 0, 0, 1.9f, 205 }, { { DAM("Drum_lost_glasses") }, -2.3f, -1.3f, 1.f, 30 } }, 2 }; }
	static FNook Bags() { return { 3.8f, { { { AIR("Bags_0_float") }, -1.6f, 0, 1.5f, 30 }, { { AIR("Bags_2_float") }, 2.f, .9f, 1.2f, 200 }, { { AIR("Cone_float") }, .6f, -2.6f, 1.3f } }, 3 }; }
	static FNook Waiting() { return { 4.8f, { { { AIR("Seat_row_float") }, 0, 1.2f, 1.4f, 90 }, { { AIR("Trolley_float") }, -2.8f, -1.6f, 1.6f, 30 }, { { AIR("Trolley_float") }, 2.4f, -1.9f, 1.6f, 100 } }, 2 }; }
	static FNook Kiosk() { return { 5.f, { { { AIR("Water_kiosk_float") }, 0, .6f, .8f, 180 }, { { AIR("Cone_float") }, -3.6f, -2.5f, 1.3f }, { { AIR("Cone_float") }, 3.6f, -2.5f, 1.3f } }, 1 }; }
	static FNook Boats() { return { 4.8f, { { { RED("Rowing_boat_0") }, -1.7f, 0, 1.5f, 75 }, { { RED("Rowing_boat_2") }, 1.9f, .4f, 1.5f, 102 }, { { RED("Rain_barrels") }, 4.f, 2.4f, 1.f } }, 2 }; }
	static FNook Hut(const TCHAR* Which) { return { 4.4f, { { { Which }, -1.3f, 1.2f, 1.5f, 0 }, { { RED("Deck_chairs") }, 2.4f, -1.4f, 1.f, 200 } }, 1 }; }
	static FNook SnowFight() { return { 4.8f, { { { SKI("Hockey_goal") }, -2.8f, .6f, 1.5f, 330 }, { { SKI("Snowballs") }, 2.4f, 0, 1.2f }, { { SKI("Soup_dog") }, .2f, -2.5f, 1.3f, 250 } }, 2 }; }
	static FNook Sledges() { return { 4.2f, { { { SKI("Sledge") }, -1.8f, .4f, 1.5f, 40 }, { { SKI("Sledge") }, 1.9f, -.6f, 1.5f, 120 }, { { TEXT("Maps/Ski/Plants/Youngfir_01_LOD0") }, .2f, 2.6f, 1.6f } }, 2 }; }
	static FNook SnowBar() { return { 5.4f, { { { SKI("Frozen_bar") }, 0, .8f, 1.2f, 180 }, { { SKI("Skis_in_the_snow") }, 3.9f, -1.8f, .9f } }, 1 }; }
	static FNook Woods() { return { 3.6f, { { { TEXT("Maps/Ski/Plants/Youngfir_00_LOD0") }, -1.5f, .8f, 1.9f }, { { TEXT("Maps/Ski/Plants/Youngfir_01_LOD0") }, 1.6f, 1.1f, 1.6f }, { { TEXT("Maps/Ski/Plants/Youngfir_02_LOD0") }, .2f, -1.2f, 1.3f }, { { SKI("Snow_heap_1") }, .2f, .2f, .7f } }, 3 }; }
	static FNook Castles() { return { 5.f, { { { RED("Sandcastle") }, 0, .5f, .55f, 180, 30 }, { { RED("Drum_bucket_2") }, -3.8f, -1.6f, 1.6f }, { { TEXT("Map/Ochre_star_0") }, 3.2f, -2.4f, 5.f, 20 }, { { TEXT("Map/Ochre_star_1") }, -2.2f, -3.2f, 4.f, 80 } }, 2 }; }
	static FNook Buckets() { return { 3.6f, { { { RED("Drum_bucket_0") }, -1.5f, .4f, 2.2f }, { { RED("Drum_bucket_1") }, 1.9f, .9f, 1.7f, 50 }, { { TEXT("Map/Ochre_star_1") }, .6f, -2.1f, 5.f, 30 } }, 2 }; }
	static FNook RoadWorks() { return { 4.2f, { { { DAM("Drum_sign_slow_down") }, 0, .8f, .9f, 90 }, { { DAM("Drum_lost_cone") }, -2.6f, -1.3f, 1.6f }, { { DAM("Drum_lost_cone") }, 0, -2.2f, 1.6f }, { { DAM("Drum_lost_cone") }, 2.6f, -1.2f, 1.6f } }, 2 }; }
	static FNook Cheese() { return { 4.2f, { { { MOON("Cheese_crumbs_1_shingle") }, .6f, .6f, 2.4f }, { { MOON("Mouse_with_a_shovel_star") }, -2.4f, -.6f, 1.6f, 120 }, { { MOON("Mouse_with_a_shovel_star") }, 2.8f, -1.6f, 1.6f, 230 } }, 2 }; }
	static FNook Landed() { return { 4.2f, { { { MOON("Stiff_flag") }, -1.8f, 1.f, 1.3f, 190 }, { { MOON("Deck_chair_parasol") }, 1.6f, 0, 1.9f, 190 }, { { MOON("Popcorn_1_shingle") }, -.6f, -2.f, 1.2f } }, 2 }; }
	static FNook MoonBeach() { return { 4.4f, { { { MOON("Beach_towel_and_parasol") }, 0, 0, 1.6f, 15 }, { { MOON("Popcorn_1_shingle") }, 3.4f, -1.6f, 1.4f } }, 2 }; }
	static FNook Feast() { return { 4.8f, { { { SHIP("Drum_Champagne") }, -2.4f, .4f, 1.3f }, { { SHIP("Drum_Buffet") }, 2.f, .8f, 1.3f, 70 }, { { SHIP("Drum_Strawberry") }, .1f, -2.5f, .9f } }, 2 }; }
	static FNook Drums() { return { 3.6f, { { { TEXT("Props/CongaDrum") }, -1.4f, .4f, 4.5f }, { { TEXT("Props/CongaDrum") }, 1.5f, .6f, 5.4f, 60 }, { { TEXT("Props/CongaDrum") }, .2f, -1.6f, 3.6f, 200 } }, 2 }; }
	static FNook PoolParty() { return { 4.4f, { { { SHIP("Drum_Blown_palm") }, -1.9f, 1.f, 1.3f }, { { TEXT("Props/PoolDuckling") }, 1.9f, .2f, 1.3f, 200 }, { { SHIP("Drum_Lounger_b") }, 0, -2.4f, 1.6f, 10 } }, 2 }; }
	static FNook Bikes() { return { 3.8f, { { { DAM("Drum_lost_bicycle") }, -1.3f, .6f, 1.8f, 20 }, { { DAM("Drum_lost_bicycle") }, 1.6f, -.4f, 1.8f, 40 }, { { MOON("Parking_meter_stake") }, .2f, 1.8f, 1.4f, 180 } }, 2 }; }

	FTheme SunscreenBay() { FTheme T = Coast(); T.Hamlet = { { { RED("Drum_beach_hut_0") }, 1.7f, 10, 3, 0 }, { { TEXT("Map/Town_house_2") }, .5f, -604, 4.5f, 0 }, { { RED("Drum_beach_hut_2") }, 1.7f, 10, 3, 0 }, { { RED("Drum_beach_hut_1") }, 2.f, 10, 3.4f, 0 }, { { TEXT("Map/Town_house_1") }, .5f, -604, 4.5f, 0 } }; T.Drawn = { { EDraw::Sun, { 1060, 255 }, 22, 0xf2d23c, .6f } }; T.Movers = { { RED("Fishing_boat_Hope"), 1, 3.2f, 1.3f, 180 }, { SHIP("Duck_boat"), 2, 1.8f, 1.5f, 0 }, { RED("Regatta_boat_1"), 2, 2.4f, 1.6f, 180 } }; T.Scenes = { Sunbath(), Towel(), DeckChairs(), Sandpit(), Buffet(), FlowerBoat(), Bed(TEXT("Plants/Poppy_02_LOD0"), 2.6f, 12, 1.5f, { { { RED("Bathtub") }, 0, 0, 1.2f, 10 } }, 1) }; T.Stone = EStone::Boulder; T.RockA = 0x8a4a34; T.RockB = 0xe0a070; return T; }
	FTheme RubberRing()
	{
		FTheme T = Lagoon();
		T.RockA = 0x6f8a9c; T.RockB = 0xe4ecea;
		T.Marks = { { { RED("Rubber_duck") }, { 1530, 250 }, 200, 4.2f, 60, 14, EWhere::Water }, { { SHIP("Water_slide") }, { 1190, 40 }, 60, .62f, 120, 9, EWhere::Water }, { { SHIP("Duck_boat") }, { 1480, 560 }, 120, 1.3f, 20, 6, EWhere::Water }, { { SHIP("Duck_boat") }, { -60, 300 }, 40, 1.3f, 20, 6, EWhere::Water }, { { SHIP("Duck_boat") }, { 1390, 1010 }, 250, 1.3f, 20, 6, EWhere::Water },
			{ { SHIP("Drum_Strawberry") }, { 850, 560 }, 0, 1.6f, 20, 3 }, { { MOON("Popcorn_bucket") }, { 560, 60 }, 0, .55f, 60, 7 } };
		T.Finds.Add({ { SHIP("Drum_Parasol_a") }, 1.f, 6, 3.4f, EWhere::Sand }); T.Finds.Add({ { SHIP("Drum_Lounger_a") }, 1.2f, 9, 2.4f, EWhere::Sand }); T.Finds.Add({ { SHIP("Flower_box") }, .8f, 6, 2.4f, EWhere::Rim, true }); T.Finds.Add({ { SHIP("Drum_Parasol_b") }, 1.f, 5, 4, EWhere::Meadow });
		T.Hamlet = { { { RED("Drum_beach_hut_0") }, 1.7f, 10, 3, 0 }, { { TEXT("Map/Town_house_2") }, .5f, -604, 4.5f, 0 }, { { RED("Drum_beach_hut_2") }, 1.7f, 10, 3, 0 }, { { RED("Drum_beach_hut_1") }, 2.f, 10, 3.4f, 0 }, { { TEXT("Map/Town_house_1") }, .5f, -604, 4.5f, 0 } }; T.Movers = { { SHIP("Duck_boat"), 5, 1.8f, 1.6f, 0 }, { RED("Rubber_duck"), 2, .9f, .9f, 90 } }; T.Scenes = { PinkBath(), PoolParty(), Sunbath(), Feast(), Buffet(), Bath(), Towel() }; T.Stone = EStone::Boulder; 
		return T;
	}
	FTheme LazyRiver()
	{
		FTheme T = Coast(); T.Mood = Harvest;
		T.LawnA = 0x7db23a; T.LawnB = 0xe4d85a; T.Shade = 0x4f9440; T.TrailA = 0xd69a5c; T.TrailB = 0xf4cf8e; T.MudA = 0x7a4a2c; T.MudB = 0xb07a44; T.RockA = 0x8d5f3c; T.RockB = 0xd8a86a;
		T.Trees = { { TEXT("Maps/Corn/Plants/Oak_##_LOD0"), 1, .7f, 1.f, 10 }, { TEXT("Maps/Corn/Plants/Poplar_##_LOD0"), 1, .7f, 1.f, 10 }, { TEXT("Maps/Corn/Plants/Apple_##_LOD0"), 2, .9f, 1.2f, 10 } };
		T.Bushes = { { TEXT("Maps/Corn/Plants/Hedge_##_LOD0"), 2, .7f, 1.1f, 5 }, { TEXT("Plants/Myrtle_##_LOD0"), 4, 1.f, 1.6f, 12 } };
		T.Dune = { { TEXT("Maps/Corn/Plants/Tuft_##_LOD0"), 3, 1.f, 1.8f, 4 } };
		T.Cover = { { TEXT("Maps/Corn/Plants/Tuft_##_LOD0"), 3, .8f, 1.5f, 4 }, { TEXT("Plants/Oats_##_LOD0"), 4, 1.f, 1.6f, 6 } };
		T.Flowers = { { TEXT("Plants/Poppy_##_LOD0"), 7, 1.f, 1.7f, 6 } };
		T.Homes = { { { CORN("Farm_0"), CORN("Farm_0_windows") }, .7f, 10, 7, 0 }, { { CORN("Popcorn_silo") }, .6f, 10, 5, 0 }, { { CORN("Farm_1"), CORN("Farm_1_windows") }, .7f, 10, 7, 0 }, { { CORN("Wind_pump") }, .8f, 10, 4, 20 }, { { CORN("Farm_2"), CORN("Farm_2_windows") }, .7f, 10, 7, 0 } };
		T.Marks = { { { CORN("Scarecrow") }, { 770, 245 }, 180, .36f, 40, 4 }, { { CORN("Popcorn_silo") }, { 1330, 200 }, 0, .55f, 60, 8 }, { { CORN("Wind_pump") }, { 430, 150 }, 20, 1.f, 30, 4 }, { { CORN("Tractor") }, { 480, 765 }, 60, 1.5f, 10, 5 } };
		T.Gates = { { { CORN("Gate_County_Fair") }, 0, .93f, .5f, 60 } };
		T.Fields = { { { TEXT("Maps/Corn/Plants/Corn_LOD0"), 1, .8f, 1.05f, 5 }, { 450, 470 }, { 56, 66 }, 13, 18, 90 }, { { TEXT("Maps/Corn/Plants/Sunflower_##_LOD0"), 3, 1.1f, 1.5f, 5 }, { 760, 700 }, { 62, 46 }, 14, 20, 0, true }, { { TEXT("Maps/Corn/Plants/Corn_LOD0"), 1, .8f, 1.05f, 5 }, { 160, 420 }, { 46, 84 }, 13, 18, 90 }, { { TEXT("Maps/Corn/Plants/Pumpkin_##_LOD0"), 3, 1.2f, 1.9f, 4 }, { 1060, 760 }, { 70, 60 }, 22, 26, 20 }, { { TEXT("Maps/Corn/Plants/Apple_##_LOD0"), 2, .8f, 1.f, 10 }, { 770, 390 }, { 54, 60 }, 44, 46, 0 }, { { TEXT("Maps/Corn/Plants/Sunflower_##_LOD0"), 3, 1.1f, 1.5f, 5 }, { 1340, 500 }, { 34, 90 }, 14, 20, 90, true } };
		T.Finds = { { { CORN("Cow") }, 1.15f, 9, 4, EWhere::Meadow }, { { CORN("Drum_hay_bale") }, 1.9f, 12, 3, EWhere::Meadow }, { { CORN("Drum_milk_can") }, 1.5f, 6, 2, EWhere::Rim }, { { CORN("Drum_weathervane") }, 1.2f, 2, 3, EWhere::Rim }, { { RED("Rowing_boat_#") }, 1.5f, 5, 4, EWhere::Sand }, { { RED("Rubber_duck") }, .75f, 2, 6, EWhere::Water } };
		T.Hamlet = { { { CORN("Farm_1"), CORN("Farm_1_windows") }, .42f, 10, 4.5f, 20 }, { { CORN("Popcorn_silo") }, .36f, 10, 3.5f, 0 }, { { CORN("Farm_0"), CORN("Farm_0_windows") }, .42f, 10, 4.5f, -20 } }; T.Drawn = { { EDraw::Spiral, { 350, 860 }, 19, 0xb88e2c, .75f }, { EDraw::Ring, { 1065, 790 }, 28, 0xc8a23a, .6f } }; T.Movers = { { CORN("UFO"), 1, 2.2f, .55f, 0, 11, { 1440, 1000 }, { 60, 46 }, .8f }, { RED("Fishing_boat_Hope"), 1, 3.2f, 1.3f, 180 }, { RED("Regatta_boat_3"), 2, 2, 1.6f, 180 } }; T.Scenes = { Cows(), Bales(), Pie(), GreenPie(), Bath(), Bed(TEXT("Maps/Corn/Plants/Pumpkin_01_LOD0"), 2.4f, 7, 1.6f, { { { CORN("Drum_mailbox") }, 0, 0, 1.6f, 200 } }, 2) }; T.Stone = EStone::Boulder; T.StoneTop = 0x86a84a; 
		return T;
	}
	FTheme CactusCrossing() { FTheme T = Desert(); T.Ground = TEXT("Materials/MI_Ground_Dirt"); T.Road = nullptr; T.LawnA = 0xdfae6c; T.LawnB = 0xf4d79e; T.Shade = 0xcf9558; T.TrailA = 0xb8603c; T.TrailB = 0xd88a58; T.MudA = 0x7e3c2a; T.MudB = 0xa4583a; T.RockA = 0x8c4650; T.RockB = 0xf0b89c; T.Marks = { { { RED("Red_butte_1") }, { -80, 60 }, 20, .42f, 300, 20, EWhere::Water }, { { RED("Red_butte_0") }, { 700, -60 }, 70, .34f, 250, 20, EWhere::Water }, { { RED("Red_butte_1") }, { 1560, 150 }, 130, .5f, 300, 22, EWhere::Water }, { { RED("Red_butte_2") }, { 1600, 760 }, 0, .2f, 200, 12, EWhere::Water },
			{ { RED("The_Drip") }, { 1345, 330 }, 200, .5f, 30, 5 }, { { RED("Red_rock_balanced_1") }, { 545, 375 }, 0, .9f, 40, 4 }, { { RED("Red_rock_balanced_0") }, { 830, 395 }, 40, .8f, 40, 4 }, { { RED("Bathtub") }, { 1010, 690 }, 30, 1.7f, 5, 4 }, { { RED("Mining_house_1_tall") }, { 488, 789 }, 122, .5f, 4, 8 } };
		T.Gates = { { { RED("Water_mine_portal") }, 0, .235f, .62f, 150 } };
		T.Hamlet = { { { RED("Mining_house_1") }, .46f, -672, 4.5f, 0 }, { { RED("Rain_barrels") }, 2.2f, 5, 3, 0 }, { { RED("Mining_house_2") }, .46f, -672, 4.5f, 0 } }; T.Drawn = { { EDraw::Sun, { 560, 610 }, 26, 0xc06a3c, .7f }, { EDraw::Spiral, { 1140, 690 }, 15, 0xc06a3c, .7f } }; T.Rubble = .5f; T.Chunk = 1.15f; T.Movers = { { RED("Fishing_boat_Hope"), 1, 3.2f, 1.3f, 180 }, { RED("Regatta_boat_1"), 2, 2.4f, 1.6f, 180 } }; T.Scenes = { Camp(), Bath(), DeckChairs(), Concert(), Towel(), Bed(TEXT("Maps/Redwater/Plants/Barrel_01_LOD0"), 2.2f, 6, 1.1f, { { { RED("Red_rock_balanced_2") }, 0, 0, .5f } }, 2) }; T.Stone = EStone::Slab; 
		T.Ship = { { { RED("Sand_ferry"), RED("Sand_ferry_trim") }, 0, 0, 1.8f, 0 } }; return T; }
	FTheme FlipFlop()
	{
		FTheme T = Coast(); T.Mood = PinkMorning;
		T.LawnA = 0x62b848; T.LawnB = 0xb4e26a; T.Shade = 0x3a9a5c; T.TrailA = 0x8d8a9c; T.TrailB = 0xb4b0bf; T.MudA = 0xe8c84a; T.MudB = 0xf4ead0; T.RockA = 0x8a7f86; T.RockB = 0xdccfc4;
		T.Trees = { { TEXT("Maps/Airport/Plants/Blossom_##_LOD0"), 3, .8f, 1.15f, 10 }, { TEXT("Maps/Airport/Plants/Poplar_##_LOD0"), 3, .7f, 1.f, 10 } };
		T.Bushes = { { TEXT("Maps/Airport/Plants/Azalea_##_LOD0"), 3, .9f, 1.5f, 8 } };
		T.Dune = { { TEXT("Maps/Airport/Plants/Meadow_##_LOD0"), 3, 1.f, 1.6f, 4 } };
		T.Cover = { { TEXT("Maps/Airport/Plants/Meadow_##_LOD0"), 3, .7f, 1.3f, 4 } };
		T.Flowers = { { TEXT("Maps/Airport/Plants/Tulip_##_LOD0"), 6, 1.2f, 1.9f, 3 } };
		T.Homes = { { { AIR("Hangar_0_float") }, .42f, 10, 9, 180 }, { { AIR("Fuel_tanks_float") }, .42f, 10, 9, 0 }, { { AIR("Hangar_1_float") }, .42f, 10, 9, 180 }, { { AIR("Radar_float") }, .5f, 10, 5, 150 }, { { AIR("Water_kiosk_float") }, 1.1f, 10, 5, 180 } };
		T.Marks = { { { AIR("Control_tower"), AIR("Tower_foot_float"), AIR("Tower_top_float") }, { 740, 265 }, 0, .55f, 220, 6 }, { { AIR("Whole_plane_0_float") }, { 740, 60 }, 75, .62f, 60, 12, EWhere::Water }, { { AIR("Whole_plane_1_float") }, { 1560, 420 }, 20, .62f, 120, 14, EWhere::Water }, { { AIR("Whole_plane_2_float") }, { -90, 470 }, 200, .62f, 120, 14, EWhere::Water }, { { AIR("Test_engine") }, { 1100, 480 }, 0, .6f, 20, 5 }, { { AIR("Baggage_train_float") }, { 410, 435 }, 110, 1.1f, 5, 6 }, { { AIR("Baggage_train_float") }, { 1317, 240 }, 286, .9f, 5, 6 }, { { AIR("Baggage_train_float") }, { 570, 838 }, 293, .9f, 5, 6 } };
		T.Finds = { { { AIR("Windsock_float") }, .7f, 5, 4, EWhere::Rim }, { { AIR("Trolley_float") }, 1.6f, 9, 2.4f, EWhere::Meadow }, { { AIR("Bags_#_float") }, 1.f, 8, 2.4f, EWhere::Sand }, { { AIR("Cone_float") }, 1.5f, 14, 1.6f, EWhere::Rim }, { { SHIP("Drum_Lounger_b") }, 1.2f, 7, 2.4f, EWhere::Sand }, { { AIR("Seat_row_float") }, 1.1f, 4, 3, EWhere::Sand, true }, { { RED("Drum_buoy_#") }, 1.2f, 4, 4, EWhere::Water } };
		T.Stakes = AIR("Runway_lamp_float"); T.StakeSize = 2.2f;
		T.Hamlet = { { { AIR("Water_kiosk_float") }, .8f, 10, 4, 180 }, { { AIR("Bags_0_float") }, 2.6f, 5, 3, 30 }, { { AIR("Trolley_float") }, 2.6f, 5, 3, 60 } }; T.Drawn = { { EDraw::Landing, { 1090, 905 }, 17, 0xf4f1e6, .85f }, { EDraw::Landing, { 440, 895 }, 17, 0xf4f1e6, .85f } }; T.Movers = { { AIR("Whole_plane_3_float"), 1, 26, .42f, 180, 62, { 740, 560 }, { 860, 720 }, .5f }, { AIR("Whole_plane_0_float"), 1, 22, .42f, 180, 84, { 740, 500 }, { -930, 800 }, .5f }, { SHIP("Duck_boat"), 2, 1.8f, 1.5f, 0 } }; T.Scenes = { Bags(), Waiting(), Kiosk(), Sunbath(), PinkBath(), Bed(TEXT("Maps/Airport/Plants/Tulip_01_LOD0"), 2.6f, 13, 1.9f, { { { AIR("Trolley_float") }, 0, 0, 1.7f, 40 } }, 2), Towel() }; T.Stone = EStone::Boulder; T.StoneTop = 0x7cbf58; 
		return T;
	}
	FTheme TwinPiers() { FTheme T = Coast(); T.Mood = SeaMorning; T.LawnA = 0x5aa34a; T.LawnB = 0xb2d066; T.Shade = 0x2f8060; T.RockA = 0x4a5260; T.RockB = 0xb4b8ae; T.Homes = { { { TEXT("Map/Sunbreak_Light") }, .8f, 10, 5, 0 }, { { TEXT("Map/Town_house_0") }, .8f, -604, 7, 0 }, { { TEXT("Map/Town_house_1") }, .8f, -604, 7, 0 }, { { TEXT("Map/Town_house_2") }, .8f, -604, 7, 0 }, { { TEXT("Map/Town_house_0") }, .8f, -604, 7, 0 } };
		T.Marks = { { { RED("Submarine_Optimist") }, { 40, 545 }, 70, .7f, 250, 12, EWhere::Water }, { { RED("Fishing_boat_Hope") }, { 430, 560 }, 100, 1.1f, 70, 7, EWhere::Water }, { { RED("Fishing_boat_Hope") }, { 330, 1010 }, 60, 1.f, 70, 7, EWhere::Water }, { { RED("Express_ferry") }, { 1500, 900 }, 160, .9f, 150, 12, EWhere::Water }, { { RED("Regatta_stand") }, { 720, 545 }, 180, .8f, 200, 6 }, { { SHIP("Lifeboat_on_cranes") }, { 1345, 640 }, 90, .8f, 10, 5 } };
		T.Gates = { { { RED("Harbour_gate") }, 0, .13f, 1.15f, 140 }, { { RED("Harbour_gate") }, 1, .13f, 1.15f, 140 }, { { RED("Harbour_lock") }, 0, .97f, .5f, 200 } };
		T.Finds.Add({ { RED("Harbour_flag") }, 1.f, 8, 2, EWhere::Rim }); T.Finds.Add({ { RED("Regatta_boat_5") }, 1.3f, 7, 5, EWhere::Water }); T.Finds.Add({ { RED("Drum_beach_hut_#") }, 1.4f, 6, 3.4f, EWhere::Sand, true }); T.Finds.Add({ { RED("Rain_barrels") }, 1.1f, 5, 3, EWhere::Meadow });
		T.Hamlet = { { { RED("Drum_beach_hut_0") }, 1.7f, 10, 3, 0 }, { { TEXT("Map/Town_house_2") }, .5f, -604, 4.5f, 0 }, { { RED("Drum_beach_hut_2") }, 1.7f, 10, 3, 0 }, { { RED("Drum_beach_hut_1") }, 2.f, 10, 3.4f, 0 }, { { TEXT("Map/Town_house_1") }, .5f, -604, 4.5f, 0 } }; T.Drawn = { { EDraw::Compass, { 948, 535 }, 20, 0xf2e8c8, .7f } }; T.Movers = { { RED("Fishing_boat_Hope"), 3, 3.2f, 1.3f, 180 }, { RED("Regatta_boat_1"), 3, 2.6f, 1.6f, 180 }, { RED("Regatta_boat_5"), 2, 2.2f, 1.6f, 180 } }; T.Flocks = 3; T.Scenes = { Boats(), Hut(RED("Drum_beach_hut_0")), Hut(RED("Drum_beach_hut_1")), Hut(RED("Drum_beach_hut_2")), Chest(), FlowerBoat(), DeckChairs(), Sunbath() }; T.Stone = EStone::Column; 
		return T; }
	FTheme LowTide() { FTheme T = Dusk(); T.Starts = .42f; T.RockA = 0x6a4a58; T.RockB = 0xd09a88; T.Marks = { { { SHIP("Wreck_2") }, { 90, 545 }, 250, .2f, 700, 12, EWhere::Water }, { { RED("Whale_skeleton") }, { 760, 1075 }, 80, .6f, 0, 14, EWhere::Water }, { { DAM("Stranded_barge") }, { 1520, 560 }, 30, .6f, 120, 14, EWhere::Water }, { { RED("Lifeguard_chair") }, { 900, 545 }, 180, 1.3f, 10, 3 } };
		T.Finds.Add({ { DAM("Drum_lost_piano") }, 1.5f, 1, 4, EWhere::Sand, true }); T.Finds.Add({ { DAM("Drum_lost_chest") }, 1.5f, 3, 3, EWhere::Sand, true }); T.Finds.Add({ { DAM("Drum_lost_boot") }, 1.6f, 3, 2.4f, EWhere::Sand }); T.Finds.Add({ { DAM("Drum_lost_bicycle") }, 1.4f, 2, 3, EWhere::Sand }); T.Finds.Add({ { DAM("Drum_lost_clock") }, 1.5f, 1, 3, EWhere::Sand, true }); T.Finds.Add({ { DAM("Drum_lost_tv") }, 1.4f, 2, 3, EWhere::Sand, true });
		T.Hamlet = { { { RED("Drum_beach_hut_0") }, 1.7f, 10, 3, 0 }, { { TEXT("Map/Town_house_2") }, .5f, -604, 4.5f, 0 }, { { RED("Drum_beach_hut_2") }, 1.7f, 10, 3, 0 }, { { RED("Drum_beach_hut_1") }, 2.f, 10, 3.4f, 0 }, { { TEXT("Map/Town_house_1") }, .5f, -604, 4.5f, 0 } }; T.Movers = { { RED("Fishing_boat_Hope"), 1, 3.2f, 1.3f, 180 }, { RED("Regatta_boat_3"), 2, 2, 1.6f, 180 } }; T.Flocks = 3; T.Scenes = { LivingRoom(), Concert(), Bathroom(), Kitchen(), Chest(), Boats(), Camp(), Bikes() }; T.Stone = EStone::Boulder; T.StoneTop = 0x6d7a44; 
		return T; }
	FTheme SlipperySlope() { FTheme T = Snow(); T.RockA = 0x46566e; T.RockB = 0x9db0ca; T.Marks = { { { SKI("Snowman_body"), SKI("Snowman_head_float"), SKI("Snowman_things") }, { 595, 315 }, 180, .3f, 40, 6 }, { { SKI("Hotel_front"), SKI("Hotel_front_lamps") }, { 930, 75 }, 180, .5f, 100, 14 }, { { SKI("Gondola_pylon") }, { 1160, 470 }, 30, .5f, 60, 4 }, { { SKI("Gondola_pylon") }, { 1090, 640 }, 30, .5f, 60, 4 }, { { SKI("Judges_tower"), SKI("Judges_tower_lamps") }, { 1345, 720 }, 200, .5f, 200, 5 }, { { SKI("Snow_gun") }, { 440, 615 }, 200, .32f, 10, 5 }, { { MOON("Ski_jumper") }, { 180, 480 }, 0, .8f, 10, 4 } };
		T.Gates = { { { SKI("Race_start_gate"), SKI("Race_start_lamps") }, 0, .70f, .7f, 60 } };
		T.Finds.Add({ { SKI("Slope_flag_001") }, 1.4f, 14, 1.4f, EWhere::Rim }); T.Groves = 34;
		T.Hamlet = { { { SKI("Chalet_1"), SKI("Chalet_1_windows") }, .44f, 10, 4.5f, 160 }, { { SKI("Chalet_0"), SKI("Chalet_0_windows") }, .44f, 10, 4.5f, 200 } }; T.Drawn = { { EDraw::Ring, { 494, 600 }, 17, 0x3f74c8, .8f }, { EDraw::Target, { 494, 600 }, 10, 0xd6404a, .75f }, { EDraw::Ring, { 974, 275 }, 17, 0x3f74c8, .8f }, { EDraw::Target, { 974, 275 }, 10, 0xd6404a, .75f } }; T.Movers = { { RED("Fishing_boat_Hope"), 1, 3.2f, 1.3f, 180 } }; T.Scenes = { SnowFight(), Sledges(), SnowBar(), Woods(), DeckChairs() }; T.Stone = EStone::Boulder; T.StoneTop = 0xf2f6fc; 
		T.Ship = { { { TEXT("Floe/0") }, 0, 4, 21.f, 0, 110 }, { { TEXT("Floe/1") }, 14, -24, 8.f, 0, 20 }, { { TEXT("Floe/2") }, -17, -20, 6.f, 0, 40 }, { { SKI("Frozen_bar") }, -8, -2, 1.3f, 90, -300 }, { { SKI("Snowballs") }, 8, -6, 1.3f, 0, -300 }, { { SKI("Skis_in_the_snow") }, 9, 4, 1.4f, 0, -300 } }; return T; }
	FTheme Sandcastle()
	{
		FTheme T = Lagoon(); T.Mood = Milk;
		T.LawnA = 0xf2c48c; T.LawnB = 0xffe6b8; T.Shade = 0xe8a878; T.TrailA = 0xd98a62; T.TrailB = 0xf2b486; T.MudA = 0xa8583c; T.MudB = 0xd08a60; T.RockA = 0xd98f5c; T.RockB = 0xffd9a0;
		T.Cover = { { TEXT("Plants/Dune_##_LOD0"), 14, 1.f, 1.6f, 6 }, { TEXT("Plants/Oats_##_LOD0"), 4, 1.f, 1.6f, 6 } }; T.Blades = 700; T.LawnAlpha = 1;
		T.Homes = { { { RED("Drum_beach_hut_0") }, 1.9f, 10, 4, 0 }, { { RED("Sandcastle") }, 1.1f, 40, 7, 180 }, { { RED("Drum_beach_hut_1") }, 1.9f, 10, 4, 0 }, { { RED("Sandcastle") }, .95f, 40, 6, 200 }, { { RED("Drum_beach_hut_2") }, 1.9f, 10, 4, 0 } };
		T.Marks = { { { RED("Sandcastle") }, { 965, 560 }, 180, .95f, 60, 6 }, { { RED("Sandcastle") }, { 700, 466 }, 180, .55f, 30, 4 }, { { RED("Sandcastle") }, { 1520, 700 }, 150, 2.1f, 90, 18, EWhere::Water }, { { RED("Drum_bucket_0") }, { 160, 190 }, 0, 5.f, 30, 4 }, { { RED("Drum_bucket_2") }, { 535, 310 }, 0, 3.5f, 30, 3 }, { { RED("Drum_bucket_1") }, { 1370, 830 }, 0, 4.f, 30, 4 }, { { RED("Rubber_duck") }, { 590, 645 }, 40, 1.1f, 20, 3, EWhere::Water }, { { RED("Rubber_duck") }, { 1030, 462 }, 200, 1.1f, 20, 3, EWhere::Water } };
		T.Finds.Add({ { RED("Sandcastle") }, .4f, 7, 4, EWhere::Sand, true }); T.Finds.Add({ { RED("Drum_bucket_#") }, 2.f, 10, 2.4f, EWhere::Meadow }); T.Finds.Add({ { RED("Sandcastle") }, .3f, 6, 3.4f, EWhere::Meadow, true });
		T.Hamlet = { { { RED("Sandcastle") }, .5f, 40, 4, 190 }, { { RED("Drum_bucket_1") }, 3.4f, 20, 3, 0 }, { { RED("Drum_beach_hut_1") }, 1.6f, 10, 3, 0 } }; T.Drawn = { { EDraw::Heart, { 142, 585 }, 15, 0xc8783c, .7f }, { EDraw::Waves, { 1286, 850 }, 18, 0xc8783c, .55f }, { EDraw::Waves, { 690, 850 }, 22, 0xc8783c, .5f }, { EDraw::Star, { 200, 860 }, 14, 0xc8783c, .7f } }; T.Movers = { { RED("Rubber_duck"), 3, .9f, .9f, 90 }, { RED("Regatta_boat_1"), 3, 2.4f, 1.6f, 180 } }; T.Scenes = { Castles(), Buckets(), Sunbath(), Sandpit(), Towel(), PinkBath() }; T.Stone = EStone::Slab; 
		return T;
	}
	FTheme RushHour()
	{
		FTheme T = Coast(); T.Mood = Fall;
		T.LawnA = 0xc49c40; T.LawnB = 0xf2bc58; T.Shade = 0xc8703a; T.TrailA = 0xb08a62; T.TrailB = 0xd8ba8c; T.MudA = 0x5e4430; T.MudB = 0x8e6a48; T.SandA = 0xdccfae; T.SandB = 0xeee2c4; T.RockA = 0x857f7a; T.RockB = 0xd6ccba;
		T.Trees = { { TEXT("Maps/Dam/Plants/MapleRed_##_LOD0"), 3, .7f, 1.f, 10 }, { TEXT("Maps/Dam/Plants/MapleGold_##_LOD0"), 3, .7f, 1.f, 10 }, { TEXT("Maps/Dam/Plants/Birch_##_LOD0"), 3, .7f, 1.f, 10 }, { TEXT("Maps/Dam/Plants/Fir_##_LOD0"), 2, .6f, .9f, 10 } };
		T.Bushes = { { TEXT("Maps/Dam/Plants/Bush_##_LOD0"), 3, .9f, 1.5f, 6 }, { TEXT("Maps/Dam/Plants/Fern_##_LOD0"), 3, 1.2f, 2.f, 4 } };
		T.Dune = { { TEXT("Maps/Dam/Plants/Reed_##_LOD0"), 3, .9f, 1.5f, 6 } };
		T.Cover = { { TEXT("Maps/Dam/Plants/Tuft_##_LOD0"), 3, .8f, 1.4f, 4 }, { TEXT("Maps/Dam/Plants/Fern_##_LOD0"), 3, .7f, 1.1f, 4 } };
		T.Flowers = {}; T.Groves = 34;
		T.Homes = { { { DAM("Boat_House") }, .75f, 20, 7, 180 }, { { TEXT("Map/Town_house_1") }, .8f, -604, 7, 0 }, { { DAM("Gift_Shop") }, .85f, 10, 6, 180 }, { { CORN("Farm_1"), CORN("Farm_1_windows") }, .7f, 10, 7, 0 }, { { TEXT("Map/Town_house_2") }, .8f, -604, 7, 0 } };
		T.Marks = { { { TEXT("Props/Bus_Double") }, { 1010, 440 }, 100, 1.3f, 10, 7 }, { { TEXT("Props/Bus") }, { 330, 690 }, 70, 1.3f, 10, 7 }, { { DAM("Town_fountain"), DAM("Town_fountain_fish"), DAM("Town_fountain_steps") }, { 710, 705 }, 180, .55f, 0, 6 }, { { DAM("Giant_plug_painted") }, { 1330, 640 }, 200, .7f, 10, 6 }, { { DAM("Ferry_wreck_2_painted") }, { 860, 1045 }, 80, .5f, 150, 14, EWhere::Water }, { { DAM("Drowned_house_03_walls") }, { 1500, 860 }, 200, .9f, 250, 10, EWhere::Water }, { { DAM("Drowned_house_06_walls") }, { -30, 560 }, 160, .9f, 250, 10, EWhere::Water }, { { DAM("Drum_sign_shortcut") }, { 560, 330 }, 90, .8f, 10, 3 }, { { DAM("Sluice_gate_1_steel"), DAM("Sluice_gate_1_ribs"), DAM("Sluice_gate_1_beacons") }, { 720, 120 }, 45, .5f, 350, 15 } };
		T.Gates = { { { CORN("Gate_County_Fair") }, 1, .1f, .55f, 60 }, { { CORN("Gate_County_Fair") }, 0, .12f, .55f, 60 } };
		T.Finds = { { { DAM("Drum_lost_fridge") }, 1.4f, 2, 3, EWhere::Sand, true }, { { DAM("Drum_lost_duck") }, 1.6f, 3, 3, EWhere::Water }, { { DAM("Drum_sign_slow_down") }, .75f, 3, 4, EWhere::Rim, true, 0, 90 }, { { DAM("Drum_sign_dam_ahead") }, .75f, 2, 4, EWhere::Rim, true, 0, 90 }, { { DAM("Drum_lost_cone") }, 1.6f, 10, 1.6f, EWhere::Rim }, { { RED("Rowing_boat_#") }, 1.5f, 5, 4, EWhere::Sand }, { { DAM("Drum_lost_umbrella") }, 1.4f, 3, 3, EWhere::Sand } };
		T.Hamlet = { { { CORN("Farm_2"), CORN("Farm_2_windows") }, .42f, 10, 4.5f, 10 }, { { TEXT("Map/Town_house_0") }, .5f, -604, 4.5f, 0 }, { { DAM("Gift_Shop") }, .55f, 10, 4, 170 } }; T.Drawn = { { EDraw::Stripes, { 1270, 700 }, 16, 0xe9dcae, .55f } }; T.Movers = { { RED("Regatta_boat_1"), 2, 2.4f, 1.6f, 180 }, { RED("Regatta_boat_3"), 2, 2, 1.6f, 180 }, { RED("Fishing_boat_Hope"), 1, 3.2f, 1.3f, 180 }, { SHIP("Duck_boat"), 2, 1.8f, 1.5f, 0 } }; T.Scenes = { RoadWorks(), Bikes(), Kitchen(), Towel(), LivingRoom(), Bed(TEXT("Maps/Dam/Plants/Fern_01_LOD0"), 2.4f, 9, 1.8f, { { { DAM("Drum_lost_duck") }, 0, 0, 1.5f, 220 } }, 2) }; T.Stone = EStone::Slab; T.StoneTop = 0xb88838; 
		T.Ship = { { { RED("Express_ferry"), RED("Express_ferry_trim") }, 0, 0, 1.8f, 0 } }; return T;
	}
	FTheme ShortCut()
	{
		FTheme T = Coast(); T.Mood = MoonNight;
		T.LawnA = 0xe9b93e; T.LawnB = 0xffe48c; T.Shade = 0xd2922e; T.SandA = 0xf4d67a; T.SandB = 0xffeeb0; T.WetA = 0xd8b458; T.WetB = 0xe6c470; T.DeepC = 0x8a7a5a; T.TrailA = 0xc98a3a; T.TrailB = 0xe8b25a; T.MudA = 0x96602a; T.MudB = 0xc08a40; T.RockA = 0xd8962c; T.RockB = 0xffd870;
		T.Trees = {}; T.Bushes = {}; T.Dune = {}; T.Cover = {}; T.Flowers = {}; T.Groves = T.Blades = T.Drifts = 0;
		T.Rocks = { { MOON("Popcorn_1_shingle"), 1, 1.2f, 3.4f, 10 }, { MOON("Cheese_crumbs_1_shingle"), 1, 1.5f, 3.4f, 10 }, { MOON("Cheese_crumbs_2_shingle"), 1, 1.5f, 3.4f, 10 } };
		T.Stacks = { { MOON("Cheese_peak_1"), 1, .3f, .5f, 0 }, { MOON("Cheese_peak_2"), 1, .3f, .5f, 0 } };
		T.Homes = {}; T.Finds = {};
		T.Marks = { { { MOON("Swan_rocket") }, { 1260, 560 }, 0, .7f, 20, 8 }, { { MOON("Cheese_peak_1") }, { 620, 60 }, 0, .36f, 200, 12 }, { { MOON("Cheese_peak_3") }, { 1120, 130 }, 40, .3f, 200, 10, EWhere::Water }, { { MOON("Cheese_grater") }, { 830, 140 }, 180, .34f, 300, 7 }, { { MOON("Cheese_knife") }, { 420, 250 }, 30, .3f, 500, 4 }, { { MOON("Milk_carton") }, { 1480, 420 }, 200, .36f, 300, 10, EWhere::Water }, { { MOON("Popcorn_bucket") }, { 960, 840 }, 180, .42f, 20, 6 }, { { MOON("Ski_jumper") }, { 165, 385 }, 200, .8f, 10, 4 }, { { MOON("Deck_chair_parasol") }, { 780, 500 }, 180, 1.4f, 5, 4 }, { { MOON("Cheese_peak_2") }, { 120, 960 }, 0, .3f, 250, 10, EWhere::Water }, { { MOON("Parking_meter_stake") }, { 1230, 800 }, 180, 1.8f, 10, 2 }, { { MOON("Moon_car") }, { 1004, 271 }, 42, 1.1f, 4, 6 }, { { MOON("Moon_car") }, { 796, 689 }, 166, 1.1f, 4, 6 } };
		T.Finds = { { { MOON("Cheese_crumbs_2_shingle") }, 2.6f, 12, 4, EWhere::Meadow }, { { MOON("Popcorn_2_shingle") }, 3.6f, 22, 4, EWhere::Sand }, { { MOON("Popcorn_1_shingle") }, 2.8f, 9, 6, EWhere::Meadow }, { { MOON("Mouse_with_a_shovel_star") }, 2.f, 5, 2.4f, EWhere::Meadow }, { { MOON("Beach_towel_and_parasol") }, 1.2f, 6, 4, EWhere::Sand }, { { MOON("Stiff_flag") }, 1.2f, 4, 3, EWhere::Rim, true } };
		T.Movers = { { MOON("Swan_rocket"), 1, 12, .5f, 90, 55, { 740, 560 }, { 860, 720 }, .5f } }; T.Flocks = 0; T.Scenes = { Cheese(), Landed(), MoonBeach() }; 
		T.Ship = { { { TEXT("Maps/Moon/Meshes/Swan_rocket") }, 0, 0, 1.2f, 0 } }; return T;
	}
	FTheme FourWinds() { FTheme T = Canyon(); T.Starts = .25f; T.Mood = Storm; T.RockA = 0x6a3040; T.RockB = 0xd89078; T.Homes = { { { TEXT("Map/Wind_pump") }, 1.3f, 10, 5, 20 }, { { RED("Mining_house_0") }, .72f, -672, 7, 0 }, { { TEXT("Map/Wind_pump") }, 1.3f, 10, 5, 60 }, { { RED("Mining_house_2") }, .72f, -672, 7, 0 }, { { TEXT("Map/Wind_pump") }, 1.3f, 10, 5, -20 } };
		T.Marks = { { { TEXT("Map/Wind_pump") }, { 180, 180 }, 30, 1.2f, 10, 5 }, { { TEXT("Map/Wind_pump") }, { 1300, 660 }, -30, 1.1f, 10, 5 }, { { TEXT("Map/Wind_pump") }, { 600, 860 }, 10, 1.f, 10, 5 }, { { RED("Red_butte_1") }, { 1560, 60 }, 0, .5f, 300, 22, EWhere::Water }, { { RED("Red_butte_0") }, { -120, 560 }, 90, .36f, 250, 20, EWhere::Water }, { { RED("Red_butte_2") }, { 760, -70 }, 40, .24f, 250, 20, EWhere::Water }, { { RED("Red_rock_balanced_2") }, { 875, 360 }, 0, 1.f, 30, 4 } };
		T.Gates = { { { RED("Water_mine_portal") }, 1, .4f, .6f, 150 } };
		T.Finds.Add({ { AIR("Windsock_float") }, .8f, 8, 4, EWhere::Rim });
		T.Hamlet = { { { RED("Mining_house_1") }, .46f, -672, 4.5f, 0 }, { { RED("Rain_barrels") }, 2.2f, 5, 3, 0 } }; T.Drawn = { { EDraw::Compass, { 363, 885 }, 17, 0xf8d79c, .7f }, { EDraw::Compass, { 1286, 455 }, 15, 0xf8d79c, .7f }, { EDraw::Compass, { 857, 300 }, 15, 0xf8d79c, .7f } }; T.Rubble = .7f; T.Chunk = 1.2f; T.LawnA = 0xd8916c; T.LawnB = 0xf0c09a; T.Shade = 0xc47e62; T.Movers = { { RED("Fishing_boat_Hope"), 1, 3.2f, 1.3f, 180 }, { RED("Regatta_boat_1"), 3, 3.4f, 1.6f, 180 } }; T.Scenes = { Camp(), Bath(), Towel(), Chest(), Bikes(), Bed(TEXT("Maps/Redwater/Plants/Marigold_01_LOD0"), 2.4f, 10, .8f, { { { RED("Red_rock_balanced_0") }, 0, 0, .55f } }, 2) }; T.Stone = EStone::Column; 
		T.Ship = { { { RED("Sand_ferry"), RED("Sand_ferry_trim") }, 0, 0, 1.3f, 0 } }; return T; }

	FTheme KingsStage()
	{
		FTheme T = Coast(); T.Starts = .8f; T.Mood = Gala; // his party starts when the sun goes down
		T.LawnA = 0x9a8cc4; T.LawnB = 0xd6bce0; T.Shade = 0x7c74b0; T.TrailA = 0x94404e; T.TrailB = 0xb8606a; T.MudA = 0xc89a5a; T.MudB = 0xe8c68a; T.SandA = 0xe8b898; T.SandB = 0xf8d4b4; T.RockA = 0x35307c; T.RockB = 0xa9a0f4;
		T.Trees = { { TEXT("Plants/Palm_##_LOD0"), 5, .9f, 1.25f, 12 }, { TEXT("Maps/Airport/Plants/Blossom_##_LOD0"), 3, .8f, 1.1f, 10 } };
		T.Bushes = { { TEXT("Maps/Airport/Plants/Azalea_##_LOD0"), 3, .9f, 1.5f, 8 }, { TEXT("Plants/Heliconia_##_LOD0"), 6, 1.1f, 1.9f, 10 } };
		T.Flowers = { { TEXT("Maps/Airport/Plants/Tulip_##_LOD0"), 6, 1.3f, 2.f, 3 } };
		T.Homes = {}; T.Stage = { 466, 640 };
		// His throne stands on the stage, and the road goes right past the front row.
		T.Marks = { { { MOON("Goldfish_throne") }, { 466, 636 }, 90, .36f, -275, 15 },
			{ { TEXT("Props/SpeakerTower_A") }, { 340, 628 }, -15, 1.9f, 20, 6 }, { { TEXT("Props/SpeakerTower_B") }, { 592, 638 }, 15, 1.9f, 20, 6 },
			{ { TEXT("Props/GoldCrown") }, { 940, 665 }, 180, 2.4f, 10, 6 }, { { TEXT("Props/GoldCrown") }, { 700, 200 }, 180, 2.4f, 10, 6 },
			{ { TEXT("Props/Fin_KingsBoard") }, { 1290, 330 }, 200, 1.5f, -150, 6 }, { { TEXT("Props/Fin_KingsBoard") }, { 165, 375 }, 160, 1.5f, -150, 6 },
			{ { TEXT("Props/Fin_King3") }, { 1555, 470 }, 210, 1.25f, 120, 14, EWhere::Water }, { { TEXT("Props/Fin_King3") }, { -70, 470 }, 150, 1.25f, 120, 14, EWhere::Water } };
		T.Gates = { { { CORN("Gate_County_Fair") }, 0, .2f, .55f, 60 }, { { CORN("Gate_County_Fair") }, 1, .2f, .55f, 60 }, { { CORN("Gate_County_Fair") }, 2, .07f, .55f, 60 } };
		// Fires along the road and flags on every edge
		T.Stakes = TEXT("Props/Flame_Orange"); T.StakeSize = 2.1f;
		T.Finds = { { { TEXT("Props/Flame_Orange") }, 2.4f, 26, 3, EWhere::Rim }, { { RED("Harbour_flag") }, 1.5f, 14, 3, EWhere::Rim, true }, { { TEXT("Props/CongaDrum") }, 5.f, 8, 3, EWhere::Meadow }, { { TEXT("Props/JammedGold") }, 1.1f, 5, 5, EWhere::Meadow, true }, { { TEXT("Props/Flame_Orange") }, 3.f, 12, 4, EWhere::Sand }, { { RED("Deck_chairs") }, 1.2f, 8, 3.6f, EWhere::Sand }, { { RED("Regatta_boat_5") }, 1.3f, 9, 5, EWhere::Water } };
		T.Drawn = { { EDraw::Crown, { 1143, 871 }, 18, 0xffce4a, .8f }, { EDraw::Crown, { 300, 840 }, 18, 0xffce4a, .8f }, { EDraw::Star, { 922, 442 }, 15, 0xffce4a, .7f } }; T.Rubble = .42f; T.Chunk = 1.5f; T.Movers = { { SHIP("Duck_boat"), 3, 1.8f, 1.5f, 0 }, { RED("Regatta_boat_1"), 3, 2.4f, 1.6f, 180 } }; T.Scenes = { Feast(), Drums(), PinkBath(), Concert(), Buffet(), Bed(TEXT("Maps/Airport/Plants/Tulip_03_LOD0"), 2.6f, 13, 2.f, { { { TEXT("Props/GoldCrown") }, 0, 0, 1.1f, 180 } }, 2) }; T.Stone = EStone::Crystal; 
		return T;
	}

	FTheme Roundabout()
	{
		FTheme T = Lagoon();
		T.LawnA = 0x67a95f; T.LawnB = 0xa4cc80; T.Shade = 0x4c9468; T.Drifts = 9; T.Blades = 1500;
		T.RockA = 0x7f8a86; T.RockB = 0xece8d8;
		T.Marks = {
			{ { DAM("Drum_lost_cone") }, { 725, 545 }, 15, 13.f, 150, 7, EWhere::Water },
			{ { TEXT("Map/Sunbreak_Light") }, { 1225, 295 }, 0, .62f, 10, 5 },
			{ { DAM("Drum_sign_shortcut") }, { 1240, 465 }, 90, .8f, 10, 3 },
			{ { RED("Regatta_boat_3") }, { 1510, 310 }, 200, 1.3f, 20, 6, EWhere::Water },
			{ { RED("Fishing_boat_Hope") }, { 1480, 810 }, 140, 1.f, 70, 7, EWhere::Water },
			{ { SHIP("Duck_boat") }, { 30, 860 }, 40, 1.3f, 20, 6, EWhere::Water }
		};
		T.Finds.Add({ { DAM("Drum_lost_cone") }, 1.6f, 10, 1.6f, EWhere::Rim });
		T.Hamlet = { { { RED("Drum_beach_hut_0") }, 1.7f, 10, 3, 0 }, { { TEXT("Map/Town_house_2") }, .5f, -604, 4.5f, 0 }, { { RED("Drum_beach_hut_2") }, 1.7f, 10, 3, 0 }, { { RED("Drum_beach_hut_1") }, 2.f, 10, 3.4f, 0 }, { { TEXT("Map/Town_house_1") }, .5f, -604, 4.5f, 0 } }; T.Drawn = { { EDraw::Stripes, { 725, 545 }, 62, 0x4f9a55, .5f, 0 }, { EDraw::Ring, { 725, 545 }, 30, 0xf3ead2, .8f } }; T.Movers = { { RED("Regatta_boat_3"), 2, 2, 1.6f, 180 }, { RED("Regatta_boat_5"), 2, 2.2f, 1.6f, 180 }, { RED("Fishing_boat_Hope"), 1, 3.2f, 1.3f, 180 }, { SHIP("Duck_boat"), 2, 1.8f, 1.5f, 0 } }; T.Scenes = { RoadWorks(), Bed(TEXT("Maps/Airport/Plants/Tulip_00_LOD0"), 2.8f, 14, 1.9f, { { { RED("Bathtub") }, 0, 0, 1.3f, 20 } }, 2), Bed(TEXT("Plants/Poppy_05_LOD0"), 2.4f, 12, 1.6f, { { { SHIP("Drum_Blown_palm") }, 0, 0, 1.2f } }, 2), Bikes(), Sunbath(), Towel(), FlowerBoat() }; T.Stone = EStone::Boulder; 
		return T;
	}

	FTheme ShiftingSands()
	{
		FTheme T = Desert();
		T.RockA = 0xa85a36; T.RockB = 0xf2b074;
		T.Marks = {
			{ { RED("The_Drip") }, { 485, 675 }, 180, .5f, 30, 5 },
			{ { TEXT("Map/Wind_pump") }, { 1030, 415 }, 30, 1.1f, 10, 5 },
			{ { RED("Red_butte_1") }, { -80, 160 }, 25, .44f, 300, 20, EWhere::Water },
			{ { RED("Red_butte_0") }, { 755, -70 }, 60, .36f, 250, 20, EWhere::Water },
			{ { RED("Red_butte_2") }, { 1550, 210 }, 110, .32f, 220, 18, EWhere::Water },
			{ { DAM("Stranded_barge") }, { 1520, 810 }, 30, .6f, 120, 14, EWhere::Water },
			{ { RED("Whale_skeleton") }, { 210, 1030 }, 70, .6f, 0, 14, EWhere::Water }
		};
		T.Finds.Add({ { AIR("Windsock_float") }, .75f, 6, 4, EWhere::Rim });
		return T;
	}

	FTheme TwinTanks()
	{
		FTheme T = Snow(); T.Mood = SeaMorning;
		T.RockA = 0x5c6e88; T.RockB = 0xb8cade;
		T.Marks = {
			{ { DAM("Sluice_gate_1_steel"), DAM("Sluice_gate_1_ribs"), DAM("Sluice_gate_1_beacons") }, { 950, 545 }, 90, .42f, 220, 8 },
			{ { RED("Fishing_boat_Hope") }, { 1235, 545 }, 180, .95f, 60, 7, EWhere::Water },
			{ { RED("Express_ferry") }, { 1530, 545 }, 180, .9f, 150, 12, EWhere::Water },
			{ { SHIP("Lifeboat_on_cranes") }, { 1420, 220 }, 90, .75f, 10, 5 },
			{ { SHIP("Lifeboat_on_cranes") }, { 1420, 870 }, 90, .75f, 10, 5 },
			{ { RED("Submarine_Optimist") }, { -55, 545 }, 75, .7f, 250, 12, EWhere::Water }
		};
		T.Gates = { { { RED("Harbour_gate") }, 0, .14f, 1.1f, 140 }, { { RED("Harbour_gate") }, 1, .14f, 1.1f, 140 } };
		T.Finds.Add({ { RED("Harbour_flag") }, 1.f, 8, 2, EWhere::Rim });
		return T;
	}

	/** One of the scenes above by its name, for themes in other files. */
	FNook Ready(const char* Name)
	{
#define SCENE(Which) if (!FCStringAnsi::Strcmp(Name, #Which)) return Which();
		SCENE(Sunbath) SCENE(PinkBath) SCENE(Towel) SCENE(DeckChairs) SCENE(Sandpit) SCENE(Buffet) SCENE(FlowerBoat) SCENE(Cows) SCENE(Pie) SCENE(GreenPie)
		SCENE(Bales) SCENE(Camp) SCENE(Bath) SCENE(LivingRoom) SCENE(Concert) SCENE(Bathroom) SCENE(Kitchen) SCENE(Chest) SCENE(Bags) SCENE(Waiting)
		SCENE(Kiosk) SCENE(Boats) SCENE(SnowFight) SCENE(Sledges) SCENE(SnowBar) SCENE(Woods) SCENE(Castles) SCENE(Buckets) SCENE(RoadWorks) SCENE(Cheese)
		SCENE(Landed) SCENE(MoonBeach) SCENE(Feast) SCENE(Drums) SCENE(PoolParty) SCENE(Bikes)
#undef SCENE
		return Towel();
	}
	FTheme FarTheme(int Slot); // TideFarLooks.cpp
	const FTheme& Theme(int32 Map)
	{
		// What the driver sees on the horizon. Summer clouds are white, evening ones long and pink, winter ones grey.
		const auto Far = [](FTheme T, TArray<FFar> Beyond) { T.Beyond = MoveTemp(Beyond); return T; };
		// The sea of each island: how high its waves are, how clear it is, and how brightly it shines back.
		const auto Sea = [](FTheme T, float Waves, float Clear, float Glow) { T.Waves = Waves; T.Clear = Clear; T.Glow = Glow; return T; };
		static const FTheme All[] = {
			Far(Sea(SunscreenBay(), 1.5f, 1.3f, 1.7f), {
				{ { TEXT("Maps/Ship/Meshes/Cloud_0") }, 5, 330, 1500, 150 }, { { TEXT("Maps/Ship/Meshes/Cloud_1") }, 5, 420, 1500, 230 }, { { TEXT("Maps/Ship/Meshes/Cloud_2") }, 5, 300, 1500, 330 }, { { TEXT("Stone/#") }, 5, 110, 800 } }),
			Far(Sea(RubberRing(), 1.2f, 1.8f, 2.8f), {
				{ { TEXT("Maps/Ship/Meshes/Cloud_0") }, 5, 330, 1500, 150 }, { { TEXT("Maps/Ship/Meshes/Cloud_1") }, 5, 420, 1500, 230 }, { { TEXT("Maps/Ship/Meshes/Cloud_2") }, 5, 300, 1500, 330 }, { { TEXT("Stone/#") }, 3, 80, 800 }, { { RED("Rubber_duck") }, 3, 70, 900 } }),
			Far(Sea(LazyRiver(), 1.1f, 1.2f, 1.3f), {
				{ { TEXT("Maps/Ship/Meshes/Cloud_0") }, 5, 330, 1500, 150 }, { { TEXT("Maps/Ship/Meshes/Cloud_1") }, 5, 420, 1500, 230 }, { { TEXT("Maps/Ship/Meshes/Cloud_2") }, 5, 300, 1500, 330 }, { { TEXT("Stone/#") }, 6, 150, 900 } }),
			Far(Sea(CactusCrossing(), 1.5f, 1.f, 0.8f), {
				{ { RED("Evening_cloud_0") }, 4, 420, 1500, 120 }, { { RED("Evening_cloud_1") }, 4, 520, 1500, 190 }, { { RED("Evening_cloud_2") }, 4, 420, 1500, 290 }, { { RED("Red_butte_0") }, 3, 120, 900 }, { { RED("Red_butte_1") }, 3, 130, 1100 }, { { RED("Rock_arch_42") }, 2, 140, 750 } }),
			Far(Sea(FlipFlop(), 1.3f, 1.5f, 2.1f), {
				{ { TEXT("Maps/Ship/Meshes/Cloud_0") }, 5, 330, 1500, 150 }, { { TEXT("Maps/Ship/Meshes/Cloud_1") }, 5, 420, 1500, 230 }, { { TEXT("Maps/Ship/Meshes/Cloud_2") }, 5, 300, 1500, 330 }, { { TEXT("Stone/#") }, 4, 110, 800 } }),
			Far(Sea(TwinPiers(), 2.4f, 0.8f, 0.7f), {
				{ { SKI("Winter_cloud_0") }, 6, 420, 1500, 170 }, { { SKI("Winter_cloud_1") }, 6, 520, 1500, 260 }, { { TEXT("Stone/#") }, 8, 90, 700 } }),
			Far(Sea(LowTide(), 1.f, 1.4f, 1.1f), {
				{ { RED("Evening_cloud_0") }, 4, 420, 1500, 120 }, { { RED("Evening_cloud_1") }, 4, 520, 1500, 190 }, { { RED("Evening_cloud_2") }, 4, 420, 1500, 290 }, { { TEXT("Stone/#") }, 5, 120, 800 } }),
			Far(Sea(SlipperySlope(), 0.8f, 1.6f, 2.4f), {
				{ { SKI("Winter_cloud_0") }, 6, 420, 1500, 170 }, { { SKI("Winter_cloud_1") }, 6, 520, 1500, 260 }, { { SKI("Mountains_2") }, 3, 900, 1700 } }),
			Far(Sea(Sandcastle(), 1.1f, 2.2f, 3.4f), {
				{ { TEXT("Maps/Ship/Meshes/Cloud_0") }, 5, 330, 1500, 150 }, { { TEXT("Maps/Ship/Meshes/Cloud_1") }, 5, 420, 1500, 230 }, { { TEXT("Maps/Ship/Meshes/Cloud_2") }, 5, 300, 1500, 330 }, { { TEXT("Stone/#") }, 3, 90, 800 }, { { RED("Sandcastle") }, 3, 90, 800 } }),
			Far(Sea(RushHour(), 1.8f, 0.8f, 0.9f), {
				{ { TEXT("Maps/Ship/Meshes/Cloud_0") }, 5, 330, 1500, 150 }, { { TEXT("Maps/Ship/Meshes/Cloud_1") }, 5, 420, 1500, 230 }, { { TEXT("Maps/Ship/Meshes/Cloud_2") }, 5, 300, 1500, 330 }, { { TEXT("Stone/#") }, 7, 130, 900 } }),
			Far(Sea(ShortCut(), 0.8f, 1.f, 0.45f), {
				{ { TEXT("Maps/Moon/Meshes/Cheese_peak_1") }, 3, 140, 900 }, { { TEXT("Maps/Moon/Meshes/Cheese_peak_2") }, 3, 180, 1000 }, { { TEXT("Maps/Moon/Meshes/Cheese_peak_3") }, 3, 110, 800 }, { { TEXT("Maps/Moon/Meshes/Earth") }, 1, 330, 1700, 260 }, { { TEXT("Maps/Moon/Meshes/Stars") }, 1, 4200, 1, -900 } }),
			Far(Sea(FourWinds(), 2.8f, 0.7f, 0.7f), {
				{ { RED("Evening_cloud_0") }, 4, 420, 1500, 120 }, { { RED("Evening_cloud_1") }, 4, 520, 1500, 190 }, { { RED("Evening_cloud_2") }, 4, 420, 1500, 290 }, { { RED("Red_butte_0") }, 4, 140, 850 }, { { RED("Rock_arch_46") }, 3, 150, 800 } }),
			Far(Sea(Roundabout(), 1.4f, 1.3f, 1.5f), {
				{ { TEXT("Maps/Ship/Meshes/Cloud_0") }, 5, 330, 1500, 150 }, { { TEXT("Maps/Ship/Meshes/Cloud_1") }, 5, 420, 1500, 230 }, { { TEXT("Maps/Ship/Meshes/Cloud_2") }, 5, 300, 1500, 330 }, { { TEXT("Stone/#") }, 6, 120, 800 } }),
			Far(Sea(ShiftingSands(), 1.5f, 1.f, 0.8f), {
				{ { RED("Evening_cloud_0") }, 4, 420, 1500, 120 }, { { RED("Evening_cloud_1") }, 4, 520, 1500, 190 }, { { RED("Evening_cloud_2") }, 4, 420, 1500, 290 }, { { RED("Red_butte_0") }, 3, 120, 900 }, { { RED("Red_butte_1") }, 3, 130, 1100 } }),
			Far(Sea(TwinTanks(), 1.9f, 1.1f, 1.2f), {
				{ { SKI("Winter_cloud_0") }, 6, 420, 1500, 170 }, { { SKI("Winter_cloud_1") }, 6, 520, 1500, 260 }, { { SKI("Mountains_2") }, 3, 900, 1700 }, { { TEXT("Stone/#") }, 6, 95, 750 } }),
#define TIDE_FAR_LOOK(Slot) FarTheme(Slot)
			FAR_ISLANDS(TIDE_FAR_LOOK) // with everything in TideFarLooks.cpp
#undef TIDE_FAR_LOOK
			Far(Sea(KingsStage(), 1.3f, 1.f, 0.6f), {
				{ { RED("Evening_cloud_0") }, 4, 420, 1500, 120 }, { { RED("Evening_cloud_1") }, 4, 520, 1500, 190 }, { { RED("Evening_cloud_2") }, 4, 420, 1500, 290 }, { { TEXT("Stone/#") }, 8, 120, 800 } }),
		};
		static_assert(UE_ARRAY_COUNT(All) == Tide::Maps);
		if (Map == Tide::Homemade)
		{
			// An island a player drew borrows another one's looks, without what only stands right over there.
			static FTheme Own; static int32 Of = -1;
			if (const int32 From = Tide::DressOf(Tide::Installed().Look); From != Of) { Of = From; Own = All[From]; Own.Marks.Reset(); Own.Gates.Reset(); Own.Fields.Reset(); Own.Drawn.Reset(); Own.Stage = FVector2D::ZeroVector; }
			return Own;
		}
		return All[FMath::Clamp(Map, 0, Tide::Maps - 1)];
	}
}
#undef RED
#undef SKI
#undef CORN
#undef AIR
#undef DAM
#undef MOON
#undef SHIP
