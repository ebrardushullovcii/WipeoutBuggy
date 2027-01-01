// What every island of Tower Defense looks like, in tables. Change a colour, a sun or a landmark here and nothing else has to follow.
#include "TideLooks.h"
#include "TideIslands.h"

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
	const FMood Milk{ 6.3f, { 1, .9f, .76f }, 1.8f, { 1, .92f, .9f }, { .36f, .3f, .24f }, { .62f, .9f, .94f }, { .26f, .68f, .88f }, { .04f, .3f, .74f }, .45f, .5f, .003f, { .6f, .86f, .92f }, .2f, 6800, .03f, 1, 0, 8 };

	FTheme RubberRing()
	{
		FTheme T = Lagoon();
		T.RockA = 0x8a7a68; T.RockB = 0xe6d3b0;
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
		return T;
	}
	FTheme CactusCrossing() { FTheme T = Desert(); T.RockA = 0xa04a30; T.RockB = 0xf0a468; return T; }
	FTheme FlipFlop()
	{
		FTheme T = Coast(); T.Mood = PinkMorning;
		T.LawnA = 0x62b848; T.LawnB = 0xb4e26a; T.Shade = 0x3a9a5c; T.TrailA = 0x8d8a9c; T.TrailB = 0xb4b0bf; T.MudA = 0xe8c84a; T.MudB = 0xf4ead0; T.RockA = 0x8a7f86; T.RockB = 0xdccfc4;
		T.Trees = { { TEXT("Maps/Airport/Plants/Blossom_##_LOD0"), 3, .8f, 1.15f, 10 }, { TEXT("Maps/Airport/Plants/Poplar_##_LOD0"), 3, .7f, 1.f, 10 } };
		T.Bushes = { { TEXT("Maps/Airport/Plants/Azalea_##_LOD0"), 3, .9f, 1.5f, 8 } };
		T.Dune = { { TEXT("Maps/Airport/Plants/Meadow_##_LOD0"), 3, 1.f, 1.6f, 4 } };
		T.Cover = { { TEXT("Maps/Airport/Plants/Meadow_##_LOD0"), 3, .7f, 1.3f, 4 } };
		T.Flowers = { { TEXT("Maps/Airport/Plants/Tulip_##_LOD0"), 6, 1.2f, 1.9f, 3 } };
		return T;
	}
	FTheme TwinPiers() { FTheme T = Coast(); T.Mood = SeaMorning; T.LawnA = 0x5aa34a; T.LawnB = 0xb2d066; T.Shade = 0x2f8060; T.RockA = 0x7c7468; T.RockB = 0xd0c0a0; return T; }
	FTheme LowTide() { FTheme T = Dusk(); T.RockA = 0x6a4a58; T.RockB = 0xd09a88; return T; }
	FTheme SlipperySlope() { FTheme T = Snow(); T.RockA = 0x5f6f8a; T.RockB = 0xb4c6de; return T; }
	FTheme Sandcastle()
	{
		FTheme T = Lagoon(); T.Mood = Milk;
		T.LawnA = 0xf2c48c; T.LawnB = 0xffe6b8; T.Shade = 0xe8a878; T.TrailA = 0xd98a62; T.TrailB = 0xf2b486; T.MudA = 0xa8583c; T.MudB = 0xd08a60; T.RockA = 0xd98f5c; T.RockB = 0xffd9a0;
		T.Cover = { { TEXT("Plants/Dune_##_LOD0"), 14, 1.f, 1.6f, 6 }, { TEXT("Plants/Oats_##_LOD0"), 4, 1.f, 1.6f, 6 } }; T.Blades = 700; T.LawnAlpha = 1;
		return T;
	}
	FTheme RushHour()
	{
		FTheme T = Coast(); T.Mood = Fall;
		T.LawnA = 0xa8963a; T.LawnB = 0xe6bc4c; T.Shade = 0xb8682c; T.TrailA = 0xb08a62; T.TrailB = 0xd8ba8c; T.MudA = 0x5e4430; T.MudB = 0x8e6a48; T.SandA = 0xdccfae; T.SandB = 0xeee2c4; T.RockA = 0x6e6a66; T.RockB = 0xb8ae9e;
		T.Trees = { { TEXT("Maps/Dam/Plants/MapleRed_##_LOD0"), 3, .7f, 1.f, 10 }, { TEXT("Maps/Dam/Plants/MapleGold_##_LOD0"), 3, .7f, 1.f, 10 }, { TEXT("Maps/Dam/Plants/Birch_##_LOD0"), 3, .7f, 1.f, 10 }, { TEXT("Maps/Dam/Plants/Fir_##_LOD0"), 2, .6f, .9f, 10 } };
		T.Bushes = { { TEXT("Maps/Dam/Plants/Bush_##_LOD0"), 3, .9f, 1.5f, 6 }, { TEXT("Maps/Dam/Plants/Fern_##_LOD0"), 3, 1.2f, 2.f, 4 } };
		T.Dune = { { TEXT("Maps/Dam/Plants/Reed_##_LOD0"), 3, .9f, 1.5f, 6 } };
		T.Cover = { { TEXT("Maps/Dam/Plants/Tuft_##_LOD0"), 3, .8f, 1.4f, 4 }, { TEXT("Maps/Dam/Plants/Fern_##_LOD0"), 3, .7f, 1.1f, 4 } };
		T.Flowers = {}; T.Groves = 34;
		return T;
	}
	FTheme ShortCut()
	{
		FTheme T = Coast(); T.Mood = MoonNight;
		T.LawnA = 0xe9b93e; T.LawnB = 0xffe48c; T.Shade = 0xd2922e; T.SandA = 0xf4d67a; T.SandB = 0xffeeb0; T.WetA = 0xd8b458; T.WetB = 0xe6c470; T.DeepC = 0x8a7a5a; T.TrailA = 0xc98a3a; T.TrailB = 0xe8b25a; T.MudA = 0x96602a; T.MudB = 0xc08a40; T.RockA = 0xd8962c; T.RockB = 0xffd870;
		T.Trees = {}; T.Bushes = {}; T.Dune = {}; T.Cover = {}; T.Flowers = {}; T.Groves = T.Blades = T.Drifts = 0;
		T.Rocks = { { MOON("Popcorn_1_shingle"), 1, 4.f, 9.f, 10 }, { MOON("Cheese_crumbs_1_shingle"), 1, 3.f, 7.f, 10 } };
		T.Stacks = { { MOON("Cheese_peak_1"), 1, .3f, .5f, 0 }, { MOON("Cheese_peak_2"), 1, .3f, .5f, 0 } };
		T.Homes = {}; T.Finds = {};
		return T;
	}
	FTheme FourWinds() { FTheme T = Canyon(); T.Mood = Storm; T.RockA = 0x8a3a2c; T.RockB = 0xe88a58; return T; }

	const FTheme& Theme(int32 Map)
	{
		static const FTheme All[] = { Coast(), RubberRing(), LazyRiver(), CactusCrossing(), FlipFlop(), TwinPiers(), LowTide(), SlipperySlope(), Sandcastle(), RushHour(), ShortCut(), FourWinds() };
		static_assert(UE_ARRAY_COUNT(All) == Tide::Maps);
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
